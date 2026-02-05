"""
HR API routes with proper error handling and logging.
Clean separation of concerns and dependency injection.
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
import json

from app.models.schemas import ChatMessage, AgentResponse, LeaveBalance
from app.models.database import SessionLocal, ConversationLog, IntentLog
from app.workflows.enhanced_hr_agent import EnhancedHRAgent
from app.agents.factory import AgentFactory
from app.exceptions.custom_exceptions import HRBuddyError
from app.utils.helpers import logger

router = APIRouter(prefix="/api/v1", tags=["HR Chat"])

# Dependency to get database session
def get_db():
    """Database dependency with proper cleanup"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Dependency to get enhanced HR agent (singleton pattern)
_enhanced_hr_agent_instance = None

def get_enhanced_hr_agent() -> EnhancedHRAgent:
    """Get enhanced HR agent instance (singleton)"""
    global _enhanced_hr_agent_instance
    if _enhanced_hr_agent_instance is None:
        _enhanced_hr_agent_instance = AgentFactory.create_enhanced_hr_agent()
    return _enhanced_hr_agent_instance

@router.post("/chat", response_model=AgentResponse)
async def chat_with_hr_agent(
    message: ChatMessage, 
    db: Session = Depends(get_db),
    hr_agent: EnhancedHRAgent = Depends(get_enhanced_hr_agent)
) -> AgentResponse:
    """
    Enhanced chat endpoint for HR interactions.
    Handles message classification, RAG for info queries, and action execution.
    """
    
    if not message.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        logger.info(f"Processing chat message from user: {message.user_id}")
        
        # Process message through enhanced agent workflow
        response = hr_agent.process_message(
            message.message, 
            user_id=message.user_id or "anonymous"
        )
        
        # Determine success status
        success_status = "success" if response.intent != "error" and response.confidence > 0.3 else "failed"
        
        # Log conversation for audit trail
        conversation_log = ConversationLog(
            user_message=message.message,
            agent_response=response.response_text or "",
            intent=response.intent,
            confidence=response.confidence,
            parameters=json.dumps(response.parameters)
        )
        db.add(conversation_log)
        
        # Log intent for analytics
        intent_log = IntentLog(
            intent=response.intent,
            confidence=response.confidence,
            parameters=json.dumps(response.parameters),
            success=success_status
        )
        db.add(intent_log)
        db.commit()
        
        logger.info(f"Successfully processed message: {response.intent} ({response.confidence:.2f})")
        return response
        
    except HRBuddyError as e:
        logger.error(f"HR Buddy error: {str(e)}")
        raise HTTPException(status_code=422, detail=f"Processing error: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error processing message: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error occurred")

@router.post("/reset-conversation")
async def reset_conversation(
    user_id: str = "anonymous",
    session_id: str = "default",
    hr_agent: EnhancedHRAgent = Depends(get_enhanced_hr_agent)
):
    """Reset conversation state for a user"""
    try:
        hr_agent.reset_conversation(user_id, session_id)
        return {"message": "Conversation reset successfully"}
    except Exception as e:
        logger.error(f"Failed to reset conversation: {e}")
        raise HTTPException(status_code=500, detail="Failed to reset conversation")

@router.get("/conversation-status")
async def get_conversation_status(
    user_id: str = "anonymous",
    session_id: str = "default", 
    hr_agent: EnhancedHRAgent = Depends(get_enhanced_hr_agent)
):
    """Get current conversation status"""
    try:
        status = hr_agent.get_conversation_status(user_id, session_id)
        return status
    except Exception as e:
        logger.error(f"Failed to get conversation status: {e}")
        raise HTTPException(status_code=500, detail="Failed to get conversation status")

@router.get("/leave-balance", response_model=LeaveBalance)
async def get_leave_balance(user_id: str = "anonymous"):
    """
    Get user's leave balance.
    In production, this would integrate with HR system APIs.
    """
    try:
        logger.info(f"Fetching leave balance for user: {user_id}")
        
        # Mock data for demo (would be from HR system)
        balance = LeaveBalance(
            casual_leave=10,
            sick_leave=5, 
            vacation_leave=15,
            total_used=8
        )
        
        return balance
        
    except Exception as e:
        logger.error(f"Error fetching leave balance: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch leave balance")

@router.post("/apply-leave")
async def apply_leave(
    leave_data: dict, 
    db: Session = Depends(get_db)
):
    """
    Apply for leave - integrates with HR systems.
    This endpoint would typically call external HR APIs.
    """
    
    required_fields = ["from_date", "to_date", "leave_type", "duration"]
    missing_fields = [field for field in required_fields if field not in leave_data]
    
    if missing_fields:
        raise HTTPException(
            status_code=400, 
            detail=f"Missing required fields: {', '.join(missing_fields)}"
        )
    
    try:
        logger.info(f"Processing leave application: {leave_data}")
        
        # In production, this would call HR system APIs
        # For demo, we just log the action
        intent_log = IntentLog(
            intent="apply_leave",
            confidence=1.0,
            parameters=json.dumps(leave_data),
            success="success"
        )
        db.add(intent_log)
        db.commit()
        
        return {
            "status": "success",
            "message": f"Leave application submitted successfully for {leave_data.get('from_date')}",
            "leave_id": f"LV{db.query(IntentLog).count() + 1000}",
            "approval_status": "pending"
        }
        
    except Exception as e:
        logger.error(f"Error applying for leave: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to process leave application")

@router.delete("/cancel-leave/{leave_id}")
async def cancel_leave(
    leave_id: str,
    db: Session = Depends(get_db)
):
    """Cancel an existing leave request"""
    
    try:
        logger.info(f"Cancelling leave: {leave_id}")
        
        # Log the cancellation
        intent_log = IntentLog(
            intent="cancel_leave",
            confidence=1.0,
            parameters=json.dumps({"leave_id": leave_id}),
            success="success"
        )
        db.add(intent_log)
        db.commit()
        
        return {
            "status": "success", 
            "message": f"Leave {leave_id} has been cancelled successfully"
        }
        
    except Exception as e:
        logger.error(f"Error cancelling leave: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to cancel leave")

@router.get("/holidays")
async def get_company_holidays():
    """Get company holidays list"""
    try:
        # In production, this would come from HR system
        holidays = {
            "holidays": [
                {"date": "2026-01-01", "name": "New Year's Day", "type": "public"},
                {"date": "2026-07-04", "name": "Independence Day", "type": "public"},
                {"date": "2026-11-28", "name": "Thanksgiving", "type": "public"},
                {"date": "2026-12-25", "name": "Christmas Day", "type": "public"}
            ],
            "total_count": 4
        }
        
        return holidays
        
    except Exception as e:
        logger.error(f"Error fetching holidays: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch company holidays")

@router.get("/analytics/intents")
async def get_intent_analytics(
    db: Session = Depends(get_db),
    limit: int = 100
):
    """Get intent classification analytics for admin users"""
    
    try:
        # Get recent intent logs
        logs = db.query(IntentLog).order_by(IntentLog.timestamp.desc()).limit(limit).all()
        
        # Aggregate statistics
        intent_stats = {}
        for log in logs:
            intent = log.intent
            if intent not in intent_stats:
                intent_stats[intent] = {"count": 0, "avg_confidence": 0, "success_rate": 0}
            intent_stats[intent]["count"] += 1
        
        return {
            "total_requests": len(logs),
            "intent_distribution": intent_stats,
            "recent_logs": [
                {
                    "intent": log.intent,
                    "confidence": log.confidence,
                    "success": log.success,
                    "timestamp": log.timestamp.isoformat()
                } for log in logs[:10]
            ]
        }
        
    except Exception as e:
        logger.error(f"Error fetching analytics: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch analytics")

@router.get("/health")
async def health_check():
    """Health check endpoint with detailed status"""
    try:
        # In production, check database connectivity, external APIs, etc.
        return {
            "status": "healthy",
            "service": "HR Buddy Backend",
            "version": "1.0.0",
            "timestamp": "2026-02-05T00:00:00Z"
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Service unhealthy")