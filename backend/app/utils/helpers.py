"""
Utility functions for the HR Buddy application.
"""

import logging
from typing import Dict, Any
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ResponseParser:
    """Utility class for parsing LLM responses"""
    
    @staticmethod
    def parse_intent_response(response: str) -> tuple[str, float]:
        """
        Parse structured intent classification response.
        
        Args:
            response: Raw LLM response
            
        Returns:
            Tuple of (intent, confidence)
            
        Raises:
            ValueError: If response format is invalid
        """
        lines = response.strip().split('\n')
        intent = None
        confidence = None
        
        for line in lines:
            line = line.strip()
            if line.startswith("Intent:"):
                intent = line.split("Intent:")[1].strip()
            elif line.startswith("Confidence:"):
                try:
                    confidence_str = line.split("Confidence:")[1].strip()
                    confidence = float(confidence_str)
                    confidence = max(0.0, min(1.0, confidence))  # Clamp 0-1
                except (ValueError, IndexError):
                    raise ValueError(f"Invalid confidence format: {line}")
        
        if intent is None or confidence is None:
            raise ValueError(f"Missing intent or confidence in response: {response}")
            
        return intent, confidence

class DateExtractor:
    """Utility for extracting dates from natural language"""
    
    @staticmethod
    def extract_relative_dates(message: str) -> Dict[str, str]:
        """Extract relative date references like 'tomorrow', 'next week'"""
        from datetime import datetime, timedelta
        
        message_lower = message.lower()
        dates = {}
        
        if "tomorrow" in message_lower:
            tomorrow = datetime.now() + timedelta(days=1)
            dates["from_date"] = tomorrow.strftime("%Y-%m-%d")
            dates["to_date"] = tomorrow.strftime("%Y-%m-%d")
        elif "next week" in message_lower:
            next_monday = datetime.now() + timedelta(days=7-datetime.now().weekday())
            next_friday = next_monday + timedelta(days=4)
            dates["from_date"] = next_monday.strftime("%Y-%m-%d")
            dates["to_date"] = next_friday.strftime("%Y-%m-%d")
        
        return dates

class TextProcessor:
    """Utility for text processing operations"""
    
    @staticmethod
    def clean_message(message: str) -> str:
        """Clean and normalize user message"""
        # Remove extra whitespaces
        cleaned = re.sub(r'\s+', ' ', message.strip())
        return cleaned
    
    @staticmethod
    def extract_keywords(message: str, keywords: list) -> list:
        """Extract matching keywords from message"""
        message_lower = message.lower()
        found_keywords = []
        
        for keyword in keywords:
            if keyword.lower() in message_lower:
                found_keywords.append(keyword)
                
        return found_keywords