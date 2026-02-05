"""
Enhanced message classifier for HR Assistant.
Classifies messages as INFORMATION_QUERY or ACTION_REQUEST and extracts intents.
"""

from typing import Tuple, List, Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI

from app.agents.interfaces.agent_interfaces import IIntentClassifier
from app.core.config import settings
from app.exceptions.custom_exceptions import IntentClassificationError, LLMConnectionError
from app.utils.helpers import ResponseParser, logger
from app.models.conversation_state import MessageType

class EnhancedHRClassifier(IIntentClassifier):
    """
    Enhanced classifier that first determines message type (INFO vs ACTION)
    then extracts specific intent.
    """
    
    def __init__(self):
        """Initialize the Gemini LLM with optimal settings"""
        try:
            self.llm = ChatGoogleGenerativeAI(
                model="gemma-3-12b",
                google_api_key=settings.google_api_key,
                temperature=0.1,
                max_output_tokens=150,
            )
        except Exception as e:
            raise LLMConnectionError(f"Failed to initialize Gemini: {str(e)}")
        
        # Define information query intents
        self.information_intents = {
            "hr_policy_query": "Questions about HR policies, procedures, guidelines",
            "leave_policy_query": "Questions about leave policies, eligibility, rules",
            "benefits_info_query": "Questions about employee benefits, insurance, perks",
            "payroll_info_query": "Questions about salary, payroll, compensation",
            "company_info_query": "Questions about company culture, values, departments",
            "holiday_info_query": "Questions about company holidays, calendar",
            "working_hours_query": "Questions about working hours, schedules, flexibility"
        }
        
        # Define action request intents
        self.action_intents = {
            "apply_leave": "Request to apply for leave/time off",
            "cancel_leave": "Request to cancel existing leave",
            "check_leave_balance": "Request to check remaining leave balance",
            "update_personal_details": "Request to update personal information",
            "raise_hr_ticket": "Request to raise an HR support ticket",
            "schedule_meeting": "Request to schedule meeting with HR",
            "request_document": "Request for HR documents or certificates"
        }
        
        self._build_prompts()
    
    def classify_intent(self, message: str) -> Tuple[str, float]:
        """
        Classify message type and intent in a two-step process.
        
        Returns:
            Tuple of (intent, confidence_score)
        """
        if not message or not message.strip():
            raise IntentClassificationError("Empty message provided", message)
        
        try:
            # Step 1: Classify message type (INFO vs ACTION)
            message_type = self._classify_message_type(message)
            logger.info(f"Message classified as {message_type}")
            
            # Step 2: Extract specific intent based on message type
            if message_type == MessageType.INFORMATION_QUERY:
                intent, confidence = self._classify_information_intent(message)
            else:
                intent, confidence = self._classify_action_intent(message)
            
            logger.info(f"Classified as {message_type}: {intent} (confidence: {confidence:.2f})")
            return intent, confidence
            
        except Exception as e:
            if isinstance(e, IntentClassificationError):
                raise
            raise IntentClassificationError(
                f"Intent classification failed: {str(e)}", 
                message
            )
    
    def _classify_message_type(self, message: str) -> MessageType:
        """Classify whether message is information query or action request using GenAI"""
        return self._llm_classify_message_type(message)
    
    def _llm_classify_message_type(self, message: str) -> MessageType:
        """Use LLM to classify message type when pattern matching is inconclusive"""
        
        prompt = f"""Analyze this user message and classify it as either:
1. INFORMATION_QUERY - user is asking for information, needs explanation, or wants to know about something
2. ACTION_REQUEST - user wants to perform an action, make a request, or do something

Message: "{message}"

Respond with only: INFORMATION_QUERY or ACTION_REQUEST"""
        
        try:
            response = self.llm.invoke(prompt)
            result = response.content.strip().upper()
            
            if "INFORMATION_QUERY" in result:
                return MessageType.INFORMATION_QUERY
            elif "ACTION_REQUEST" in result:
                return MessageType.ACTION_REQUEST
            else:
                # Default to information query for unclear cases
                return MessageType.INFORMATION_QUERY
                
        except Exception as e:
            logger.warning(f"LLM message type classification failed, defaulting to INFORMATION_QUERY: {e}")
            return MessageType.INFORMATION_QUERY
    
    def _classify_information_intent(self, message: str) -> Tuple[str, float]:
        """Classify information query intents"""
        
        intents_list = "\n".join([
            f"- {intent}: {desc}" 
            for intent, desc in self.information_intents.items()
        ])
        
        prompt = f"""You are classifying information queries for an HR chatbot. 
        
Choose the MOST APPROPRIATE intent from these options:

{intents_list}

User message: "{message}"

Respond in EXACT format:
Intent: <intent_name>
Confidence: <0.0-1.0>"""
        
        response = self.llm.invoke(prompt)
        return ResponseParser.parse_intent_response(response.content.strip())
    
    def _classify_action_intent(self, message: str) -> Tuple[str, float]:
        """Classify action request intents"""
        
        intents_list = "\n".join([
            f"- {intent}: {desc}" 
            for intent, desc in self.action_intents.items()
        ])
        
        prompt = f"""You are classifying action requests for an HR chatbot.
        
Choose the MOST APPROPRIATE intent from these options:

{intents_list}

User message: "{message}"

Respond in EXACT format:
Intent: <intent_name>
Confidence: <0.0-1.0>"""
        
        response = self.llm.invoke(prompt)
        return ResponseParser.parse_intent_response(response.content.strip())
    
    def _build_prompts(self):
        """Build classification prompts (placeholder for future enhancements)"""
        pass
    
    def get_message_type(self, intent: str) -> MessageType:
        """Get message type for a given intent"""
        if intent in self.information_intents:
            return MessageType.INFORMATION_QUERY
        elif intent in self.action_intents:
            return MessageType.ACTION_REQUEST
        else:
            return MessageType.INFORMATION_QUERY  # Default