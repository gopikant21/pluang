from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class ChatMessage(BaseModel):
    message: str
    user_id: Optional[str] = "anonymous"

class AgentResponse(BaseModel):
    intent: str
    confidence: float
    parameters: Dict[str, Any]
    response_text: Optional[str] = None
    requires_action: bool = False
    
class LeaveRequest(BaseModel):
    from_date: str
    to_date: str
    leave_type: str  # casual, sick, vacation
    duration: str    # full_day, half_day
    reason: Optional[str] = None

class LeaveBalance(BaseModel):
    casual_leave: int
    sick_leave: int
    vacation_leave: int
    total_used: int