"""
Agent interfaces following SOLID principles.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple

class IIntentClassifier(ABC):
    """
    Interface for intent classification.
    Follows Interface Segregation Principle - focused on single responsibility.
    """
    
    @abstractmethod
    def classify_intent(self, message: str) -> Tuple[str, float]:
        """
        Classify user intent from message.
        
        Args:
            message: User's input message
            
        Returns:
            Tuple of (intent, confidence_score)
            
        Raises:
            IntentClassificationError: When classification fails
        """
        pass

class IParameterExtractor(ABC):
    """
    Interface for parameter extraction from user messages.
    """
    
    @abstractmethod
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
        pass