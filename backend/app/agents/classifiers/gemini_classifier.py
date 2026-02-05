"""
Gemini-powered intent classifier.
Clean implementation without fallback methods.
"""

from typing import Tuple
from langchain_google_genai import ChatGoogleGenerativeAI

from app.agents.interfaces.agent_interfaces import IIntentClassifier
from app.core.config import settings
from app.exceptions.custom_exceptions import IntentClassificationError, LLMConnectionError
from app.utils.helpers import ResponseParser, logger

class GeminiIntentClassifier(IIntentClassifier):
    """
    Production-grade intent classifier using Google Gemini.
    Follows Single Responsibility Principle - only handles intent classification.
    """
    
    def __init__(self):
        """Initialize the Gemini LLM with optimal settings for classification"""
        try:
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-2.5-flash-lite",
                google_api_key=settings.google_api_key,
                temperature=0.1,  # Low temperature for consistent results
                max_output_tokens=100,  # Limit output for efficiency
            )
        except Exception as e:
            raise LLMConnectionError(f"Failed to initialize Gemini: {str(e)}")
        
        self.supported_intents = {
            "apply_leave": "User wants to request/apply for time off or leave from work",
            "cancel_leave": "User wants to cancel or withdraw an existing leave request", 
            "check_leave_balance": "User wants to check remaining leave balance or available leave days",
            "view_holidays": "User wants to see company holidays or holiday calendar",
            "hr_faq": "User has general HR questions about policies, procedures, or information",
            "payroll_info": "User has questions about salary, pay, payroll, or compensation",
            "benefits_info": "User wants information about employee benefits, insurance, or perks"
        }
        
        self._classification_prompt = self._build_classification_prompt()
    
    def classify_intent(self, message: str) -> Tuple[str, float]:
        """
        Classify user intent using Gemini AI.
        
        Args:
            message: User's input message
            
        Returns:
            Tuple of (intent, confidence_score)
            
        Raises:
            IntentClassificationError: When classification fails
        """
        if not message or not message.strip():
            raise IntentClassificationError("Empty message provided", message)
        
        try:
            # Format the prompt with user message
            full_prompt = self._classification_prompt.format(user_message=message.strip())
            
            logger.info(f"Classifying intent for message: {message[:50]}...")
            
            # Get response from Gemini
            response = self.llm.invoke(full_prompt)
            result_text = response.content.strip()
            
            # Parse the structured response
            intent, confidence = ResponseParser.parse_intent_response(result_text)
            
            # Validate intent is supported
            if intent not in self.supported_intents:
                raise IntentClassificationError(
                    f"Unsupported intent detected: {intent}", 
                    message
                )
            
            logger.info(f"Classified intent: {intent} (confidence: {confidence:.2f})")
            return intent, confidence
            
        except Exception as e:
            if isinstance(e, IntentClassificationError):
                raise
            raise IntentClassificationError(
                f"Intent classification failed: {str(e)}", 
                message
            )
    
    def _build_classification_prompt(self) -> str:
        """Build the classification prompt template"""
        intents_list = "\n".join([
            f"- {intent}: {desc}" 
            for intent, desc in self.supported_intents.items()
        ])
        
        return f"""You are an expert HR intent classifier. Analyze the user message and classify it into one of these intents:

{intents_list}

Instructions:
1. Choose the MOST APPROPRIATE intent from the list above
2. Provide a confidence score between 0.0 and 1.0
3. Consider context, synonyms, and natural language variations
4. Be precise and consistent in your classifications

User message: "{{user_message}}"

Respond in this EXACT format (no additional text):
Intent: <intent_name>
Confidence: <0.0-1.0>

Examples:
User: "I want to take leave tomorrow"
Intent: apply_leave
Confidence: 0.9"""