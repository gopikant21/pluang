"""
Conversation state management for HR Assistant.
Maintains context across multiple turns of conversation.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel
from datetime import datetime, timedelta
from enum import Enum

class MessageType(str, Enum):
    INFORMATION_QUERY = "INFORMATION_QUERY"
    ACTION_REQUEST = "ACTION_REQUEST"

class ConversationStatus(str, Enum):
    NEW = "new"
    COLLECTING_PARAMETERS = "collecting_parameters"
    READY_FOR_ACTION = "ready_for_action"
    COMPLETED = "completed"

class ConversationState(BaseModel):
    """Represents the state of an ongoing conversation"""
    user_id: str
    session_id: str
    message_type: Optional[MessageType] = None
    intent: Optional[str] = None
    status: ConversationStatus = ConversationStatus.NEW
    collected_parameters: Dict[str, Any] = {}
    required_parameters: List[str] = []
    missing_parameters: List[str] = []
    last_message: str = ""
    created_at: datetime = None
    updated_at: datetime = None
    
    def __init__(self, **data):
        super().__init__(**data)
        if not self.created_at:
            self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def update_parameters(self, new_params: Dict[str, Any]):
        """Update collected parameters and recalculate missing ones"""
        self.collected_parameters.update(new_params)
        self.missing_parameters = [
            param for param in self.required_parameters 
            if param not in self.collected_parameters or not self.collected_parameters[param]
        ]
        self.updated_at = datetime.utcnow()
        
        # Update status based on completeness
        if not self.missing_parameters:
            self.status = ConversationStatus.READY_FOR_ACTION
        else:
            self.status = ConversationStatus.COLLECTING_PARAMETERS
    
    def set_intent(self, intent: str, required_params: List[str]):
        """Set the intent and required parameters"""
        self.intent = intent
        self.required_parameters = required_params
        self.missing_parameters = required_params.copy()
        self.updated_at = datetime.utcnow()
    
    def is_expired(self, timeout_minutes: int = 30) -> bool:
        """Check if conversation has expired"""
        if not self.updated_at:
            return True
        return datetime.utcnow() - self.updated_at > timedelta(minutes=timeout_minutes)
    
    def reset(self):
        """Reset conversation state for new conversation"""
        self.message_type = None
        self.intent = None
        self.status = ConversationStatus.NEW
        self.collected_parameters = {}
        self.required_parameters = []
        self.missing_parameters = []
        self.updated_at = datetime.utcnow()

class ConversationStateManager:
    """Manages conversation states for multiple users"""
    
    def __init__(self):
        # In-memory storage (in production, use Redis or database)
        self._states: Dict[str, ConversationState] = {}
    
    def get_state(self, user_id: str, session_id: str = "default") -> ConversationState:
        """Get or create conversation state for user"""
        key = f"{user_id}:{session_id}"
        
        if key not in self._states or self._states[key].is_expired():
            self._states[key] = ConversationState(
                user_id=user_id,
                session_id=session_id
            )
        
        return self._states[key]
    
    def update_state(self, state: ConversationState):
        """Update conversation state"""
        key = f"{state.user_id}:{state.session_id}"
        self._states[key] = state
    
    def clear_state(self, user_id: str, session_id: str = "default"):
        """Clear conversation state"""
        key = f"{user_id}:{session_id}"
        if key in self._states:
            self._states[key].reset()
    
    def cleanup_expired(self, timeout_minutes: int = 30):
        """Remove expired conversation states"""
        expired_keys = [
            key for key, state in self._states.items() 
            if state.is_expired(timeout_minutes)
        ]
        for key in expired_keys:
            del self._states[key]

# Intent parameter definitions
INTENT_PARAMETERS = {
    "apply_leave": {
        "required": ["leave_type", "start_date", "end_date", "reason"],
        "optional": ["duration"]
    },
    "cancel_leave": {
        "required": ["leave_request_id"],
        "optional": []
    },
    "check_leave_balance": {
        "required": [],
        "optional": ["leave_type"]
    },
    "update_personal_details": {
        "required": ["field_to_update", "new_value"],
        "optional": []
    },
    "raise_hr_ticket": {
        "required": ["issue_type", "description"],
        "optional": ["priority"]
    }
}

# Message classification is handled by GenAI - no keyword patterns needed