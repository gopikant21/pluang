"""
Custom exceptions for the HR Buddy application.
"""

class HRBuddyError(Exception):
    """Base exception for HR Buddy application"""
    pass

class IntentClassificationError(HRBuddyError):
    """Raised when intent classification fails"""
    
    def __init__(self, message: str, user_input: str = None):
        super().__init__(message)
        self.user_input = user_input

class ParameterExtractionError(HRBuddyError):
    """Raised when parameter extraction fails"""
    
    def __init__(self, message: str, intent: str = None):
        super().__init__(message)
        self.intent = intent

class LLMConnectionError(HRBuddyError):
    """Raised when LLM connection fails"""
    pass

class InvalidIntentError(HRBuddyError):
    """Raised when an invalid intent is detected"""
    
    def __init__(self, intent: str):
        super().__init__(f"Invalid intent: {intent}")
        self.intent = intent