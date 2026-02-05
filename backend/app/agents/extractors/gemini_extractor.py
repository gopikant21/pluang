"""
Gemini-powered parameter extractor.
Handles structured data extraction from natural language.
"""

from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI

from app.agents.interfaces.agent_interfaces import IParameterExtractor
from app.core.config import settings
from app.exceptions.custom_exceptions import ParameterExtractionError, LLMConnectionError
from app.utils.helpers import DateExtractor, TextProcessor, logger

class GeminiParameterExtractor(IParameterExtractor):
    """
    Production-grade parameter extractor using Google Gemini.
    Follows Single Responsibility Principle - only handles parameter extraction.
    """
    
    def __init__(self):
        """Initialize the Gemini LLM for parameter extraction"""
        try:
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-2.5-flash-lite",
                google_api_key=settings.google_api_key,
                temperature=0.0,  # Deterministic for parameter extraction
                max_output_tokens=200,
            )
        except Exception as e:
            raise LLMConnectionError(f"Failed to initialize Gemini: {str(e)}")
        
        self.date_extractor = DateExtractor()
        self.text_processor = TextProcessor()
    
    def extract_parameters(self, message: str, intent: str) -> Dict[str, Any]:
        """
        Extract structured parameters from user message based on intent.
        
        Args:
            message: User's input message
            intent: Detected intent
            
        Returns:
            Dictionary of extracted parameters
            
        Raises:
            ParameterExtractionError: When parameter extraction fails
        """
        if not message or not message.strip():
            raise ParameterExtractionError("Empty message provided", intent)
        
        try:
            # Clean the message
            cleaned_message = self.text_processor.clean_message(message)
            
            logger.info(f"Extracting parameters for intent: {intent}")
            
            # Route to appropriate extraction method
            if intent == "apply_leave":
                return self._extract_leave_parameters(cleaned_message)
            elif intent == "cancel_leave":
                return self._extract_cancel_parameters(cleaned_message)
            elif intent == "check_leave_balance":
                return self._extract_balance_parameters(cleaned_message)
            elif intent in ["view_holidays", "hr_faq", "payroll_info", "benefits_info"]:
                return self._extract_basic_parameters(cleaned_message, intent)
            else:
                return {}
                
        except Exception as e:
            if isinstance(e, ParameterExtractionError):
                raise
            raise ParameterExtractionError(
                f"Parameter extraction failed: {str(e)}", 
                intent
            )
    
    def _extract_leave_parameters(self, message: str) -> Dict[str, Any]:
        """Extract leave application parameters using AI"""
        
        prompt = f"""Extract leave application parameters from the user message:

User message: "{message}"

Extract these parameters if mentioned:
- leave_type: casual, sick, vacation, or personal
- duration: full_day, half_day, or multiple_days
- from_date: start date (YYYY-MM-DD format if specific date given)
- to_date: end date (YYYY-MM-DD format if specific date given)
- reason: reason for leave (if provided)

For relative dates like "tomorrow", "next week", convert to actual dates.
Today's date: {self._get_today_date()}

Respond in this EXACT JSON format:
{{
    "leave_type": "<type or null>",
    "duration": "<duration or null>", 
    "from_date": "<date or null>",
    "to_date": "<date or null>",
    "reason": "<reason or null>"
}}"""

        try:
            response = self.llm.invoke(prompt)
            import json
            
            # Clean the response to extract JSON
            result_text = response.content.strip()
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0]
            
            params = json.loads(result_text)
            
            # Fallback to rule-based date extraction if AI didn't extract dates
            if not params.get("from_date") or not params.get("to_date"):
                date_params = self.date_extractor.extract_relative_dates(message)
                params.update(date_params)
            
            # Remove null values
            return {k: v for k, v in params.items() if v is not None}
            
        except json.JSONDecodeError as e:
            raise ParameterExtractionError(f"Invalid JSON response: {str(e)}")
        except Exception as e:
            # Fallback to basic extraction
            return self._basic_leave_extraction(message)
    
    def _extract_cancel_parameters(self, message: str) -> Dict[str, Any]:
        """Extract leave cancellation parameters"""
        params = {"action": "cancel"}
        
        # Extract any leave ID or date mentioned
        import re
        leave_id_match = re.search(r'(LV\d+|leave\s+id\s*[:\-]?\s*(\w+))', message, re.IGNORECASE)
        if leave_id_match:
            params["leave_id"] = leave_id_match.group(1)
        
        return params
    
    def _extract_balance_parameters(self, message: str) -> Dict[str, Any]:
        """Extract leave balance check parameters"""
        leave_types = ["casual", "sick", "vacation", "personal"]
        found_types = self.text_processor.extract_keywords(message, leave_types)
        
        if found_types:
            return {"leave_type": found_types[0]}
        return {"leave_type": "all"}
    
    def _extract_basic_parameters(self, message: str, intent: str) -> Dict[str, Any]:
        """Extract basic parameters for simple intents"""
        return {
            "query": message,
            "intent_type": intent
        }
    
    def _basic_leave_extraction(self, message: str) -> Dict[str, Any]:
        """Basic rule-based leave parameter extraction as fallback"""
        params = {}
        message_lower = message.lower()
        
        # Extract leave type
        if any(word in message_lower for word in ["casual", "personal"]):
            params["leave_type"] = "casual"
        elif "sick" in message_lower:
            params["leave_type"] = "sick"
        elif any(word in message_lower for word in ["vacation", "annual"]):
            params["leave_type"] = "vacation"
        
        # Extract duration
        if "half" in message_lower:
            params["duration"] = "half_day"
        else:
            params["duration"] = "full_day"
        
        # Extract dates using utility
        date_params = self.date_extractor.extract_relative_dates(message)
        params.update(date_params)
        
        return params
    
    def _get_today_date(self) -> str:
        """Get today's date in YYYY-MM-DD format"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d")