from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings

class IIntentClassifier(ABC):
    """Interface for intent classification - follows Interface Segregation Principle"""
    
    @abstractmethod
    def classify_intent(self, message: str) -> Tuple[str, float]:
        pass

class IParameterExtractor(ABC):
    """Interface for parameter extraction"""
    
    @abstractmethod
    def extract_parameters(self, message: str, intent: str) -> Dict[str, Any]:
        pass

class GeminiIntentClassifier(IIntentClassifier):
    """Concrete implementation using Google Gemini - follows Single Responsibility Principle"""
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash-lite",
            google_api_key=settings.google_api_key,
            temperature=0.1  # Low temperature for consistent classification
        )
        self.supported_intents = {
            "apply_leave": "User wants to request/apply for time off or leave from work",
            "cancel_leave": "User wants to cancel or withdraw an existing leave request", 
            "check_leave_balance": "User wants to check remaining leave balance or available leave days",
            "view_holidays": "User wants to see company holidays or holiday calendar",
            "hr_faq": "User has general HR questions about policies, procedures, or information",
            "payroll_info": "User has questions about salary, pay, payroll, or compensation",
            "benefits_info": "User wants information about employee benefits, insurance, or perks"
        }
    
    def classify_intent(self, message: str) -> Tuple[str, float]:
        """Classify user intent using GenAI with structured prompting"""
        
        # Create intent classification prompt
        intents_list = "\n".join([f"- {intent}: {desc}" for intent, desc in self.supported_intents.items()])
        
        prompt = f"""
You are an HR intent classifier. Analyze the user message and classify it into one of these intents:

{intents_list}

User message: "{message}"

Instructions:
1. Choose the MOST APPROPRIATE intent from the list above
2. Provide a confidence score between 0.0 and 1.0
3. If the message doesn't clearly fit any intent, use "hr_faq" with lower confidence

Respond in this EXACT format:
Intent: <intent_name>
Confidence: <0.0-1.0>

Examples:
User: "I want to take leave tomorrow"
Intent: apply_leave
Confidence: 0.9

User: "What's my leave balance?"
Intent: check_leave_balance  
Confidence: 0.95

User: "When is Christmas holiday?"
Intent: view_holidays
Confidence: 0.8
"""

        try:
            # Get response from Gemini
            response = self.llm.invoke(prompt)
            result_text = response.content.strip()
            
            # Parse the structured response
            intent, confidence = self._parse_classification_response(result_text)
            
            # Validate intent is supported
            if intent not in self.supported_intents:
                return "hr_faq", 0.3
                
            return intent, confidence
            
        except Exception as e:
            print(f"Error in intent classification: {e}")
            # Fallback to simple keyword matching if GenAI fails
            return self._fallback_classification(message)
    
    def _parse_classification_response(self, response: str) -> Tuple[str, float]:
        """Parse the structured response from Gemini"""
        lines = response.strip().split('\n')
        intent = "hr_faq"
        confidence = 0.3
        
        for line in lines:
            if line.startswith("Intent:"):
                intent = line.split("Intent:")[1].strip()
            elif line.startswith("Confidence:"):
                try:
                    confidence = float(line.split("Confidence:")[1].strip())
                    confidence = max(0.0, min(1.0, confidence))  # Clamp between 0-1
                except (ValueError, IndexError):
                    confidence = 0.5
        
        return intent, confidence
    
    def _fallback_classification(self, message: str) -> Tuple[str, float]:
        """Fallback keyword-based classification if GenAI fails"""
        message_lower = message.lower()
        
        # Simple keyword mapping for fallback
        keyword_mapping = {
            "apply_leave": ["leave", "apply", "take leave", "request leave", "time off"],
            "cancel_leave": ["cancel", "withdraw", "cancel leave"],
            "check_leave_balance": ["balance", "remaining", "available", "how many"],
            "view_holidays": ["holiday", "holidays", "calendar"],
            "payroll_info": ["salary", "pay", "payroll", "payment", "wage"],
            "benefits_info": ["benefits", "insurance", "medical", "health"]
        }
        
        for intent, keywords in keyword_mapping.items():
            for keyword in keywords:
                if keyword in message_lower:
                    confidence = 0.6 if len(keyword) > 4 else 0.4
                    return intent, confidence
        
        return "hr_faq", 0.3

class GeminiParameterExtractor(IParameterExtractor):
    """Extract structured parameters from user message"""
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash-lite",
            google_api_key=settings.google_api_key
        )
    
    def extract_parameters(self, message: str, intent: str) -> Dict[str, Any]:
        """Extract parameters based on intent"""
        if intent == "apply_leave":
            return self._extract_leave_parameters(message)
        elif intent == "cancel_leave":
            return self._extract_cancel_parameters(message)
        elif intent == "check_leave_balance":
            return {"leave_type": "all"}
        return {}
    
    def _extract_leave_parameters(self, message: str) -> Dict[str, Any]:
        """Extract leave application parameters"""
        # Simplified extraction for demo
        params = {}
        message_lower = message.lower()
        
        # Extract leave type
        if "casual" in message_lower:
            params["leave_type"] = "casual"
        elif "sick" in message_lower:
            params["leave_type"] = "sick"
        elif "vacation" in message_lower:
            params["leave_type"] = "vacation"
        else:
            params["leave_type"] = "casual"  # default
        
        # Extract duration
        if "half" in message_lower:
            params["duration"] = "half_day"
        else:
            params["duration"] = "full_day"
        
        # Extract dates (simplified for demo)
        if "tomorrow" in message_lower:
            from datetime import datetime, timedelta
            tomorrow = datetime.now() + timedelta(days=1)
            params["from_date"] = tomorrow.strftime("%Y-%m-%d")
            params["to_date"] = tomorrow.strftime("%Y-%m-%d")
        
        return params
    
    def _extract_cancel_parameters(self, message: str) -> Dict[str, Any]:
        """Extract leave cancellation parameters"""
        return {"action": "cancel"}  # Simplified for demo