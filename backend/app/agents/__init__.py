"""
Agent module initialization.
Provides clean imports for the agents package.
"""

from app.agents.factory import AgentFactory
from app.agents.interfaces.agent_interfaces import IIntentClassifier, IParameterExtractor
from app.agents.classifiers.enhanced_hr_classifier import EnhancedHRClassifier
from app.agents.extractors.enhanced_parameter_extractor import EnhancedParameterExtractor
from app.workflows.enhanced_hr_agent import EnhancedHRAgent

__all__ = [
    "AgentFactory",
    "IIntentClassifier", 
    "IParameterExtractor",
    "EnhancedHRClassifier",
    "EnhancedParameterExtractor",
    "EnhancedHRAgent"
]