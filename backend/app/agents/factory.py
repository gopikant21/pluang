"""
Agent factory for creating agent instances.
Follows Factory Pattern and Dependency Injection.
"""

from app.agents.interfaces.agent_interfaces import IIntentClassifier, IParameterExtractor
from app.agents.classifiers.enhanced_hr_classifier import EnhancedHRClassifier
from app.agents.extractors.enhanced_parameter_extractor import EnhancedParameterExtractor
from app.workflows.enhanced_hr_agent import EnhancedHRAgent

class AgentFactory:
    """
    Factory class for creating agent instances.
    Makes it easy to swap implementations without changing client code.
    """
    
    @staticmethod
    def create_intent_classifier() -> IIntentClassifier:
        """Create an intent classifier instance"""
        return EnhancedHRClassifier()
    
    @staticmethod
    def create_parameter_extractor() -> IParameterExtractor:
        """Create a parameter extractor instance"""
        return EnhancedParameterExtractor()
    
    @staticmethod
    def create_enhanced_hr_agent() -> "EnhancedHRAgent":
        """Create enhanced HR agent with full workflow"""
        return EnhancedHRAgent()
    
    @staticmethod
    def create_enhanced_intent_classifier() -> "EnhancedHRClassifier":
        """Create enhanced intent classifier"""
        return EnhancedHRClassifier()
    
    @staticmethod
    def create_enhanced_parameter_extractor() -> "EnhancedParameterExtractor":
        """Create enhanced parameter extractor"""
        return EnhancedParameterExtractor()