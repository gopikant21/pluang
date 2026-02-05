"""
Agent factory for creating agent instances.
Follows Factory Pattern and Dependency Injection.
"""

from app.agents.interfaces.agent_interfaces import IIntentClassifier, IParameterExtractor
from app.agents.classifiers.gemini_classifier import GeminiIntentClassifier
from app.agents.extractors.gemini_extractor import GeminiParameterExtractor

class AgentFactory:
    """
    Factory class for creating agent instances.
    Makes it easy to swap implementations without changing client code.
    """
    
    @staticmethod
    def create_intent_classifier() -> IIntentClassifier:
        """Create an intent classifier instance"""
        return GeminiIntentClassifier()
    
    @staticmethod
    def create_parameter_extractor() -> IParameterExtractor:
        """Create a parameter extractor instance"""
        return GeminiParameterExtractor()