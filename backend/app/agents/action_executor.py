"""
Function calling system for executing HR actions.
Handles action execution for various HR operations.
"""

from typing import Dict, Any, Optional
from datetime import datetime
import uuid
import json

from app.utils.helpers import logger

class HRActionExecutor:
    """
    Executes HR actions based on intent and parameters.
    Simulates backend integration for HR operations.
    """
    
    def __init__(self):
        """Initialize the action executor"""
        # In production, these would be actual HR system integrations
        self.mock_database = {
            "leave_requests": {},
            "employee_details": {},
            "hr_tickets": {},
            "leave_balances": {}
        }
        
        # Map intents to execution methods
        self.action_handlers = {
            "apply_leave": self.execute_apply_leave,
            "cancel_leave": self.execute_cancel_leave,
            "check_leave_balance": self.execute_check_leave_balance,
            "update_personal_details": self.execute_update_personal_details,
            "raise_hr_ticket": self.execute_raise_hr_ticket,
            "schedule_meeting": self.execute_schedule_meeting,
            "request_document": self.execute_request_document
        }
    
    def execute_action(self, intent: str, parameters: Dict[str, Any], 
                      user_id: str = "anonymous") -> Dict[str, Any]:
        """
        Execute the action for the given intent and parameters.
        
        Args:
            intent: The action intent to execute
            parameters: Collected parameters for the action
            user_id: User identifier
            
        Returns:
            Dictionary with execution result and response message
        """
        try:
            if intent not in self.action_handlers:
                return {
                    "success": False,
                    "error": f"Unknown action intent: {intent}",
                    "message": "Sorry, I don't know how to handle that action."
                }
            
            # Execute the action
            handler = self.action_handlers[intent]
            result = handler(parameters, user_id)
            
            logger.info(f"Executed action {intent} for user {user_id}: {result['success']}")
            return result
            
        except Exception as e:
            logger.error(f"Action execution failed for {intent}: {e}")
            return {
                "success": False,
                "error": str(e),
                "message": "Sorry, I encountered an error while processing your request. Please try again."
            }
    
    def execute_apply_leave(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Execute leave application"""
        try:
            # Generate leave request ID
            request_id = f"LR{datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4())[:6].upper()}"
            
            # Create leave request record
            leave_request = {
                "id": request_id,
                "user_id": user_id,
                "leave_type": params.get("leave_type"),
                "start_date": params.get("start_date"),
                "end_date": params.get("end_date"),
                "reason": params.get("reason"),
                "duration": params.get("duration", "full_day"),
                "status": "pending",
                "applied_on": datetime.now().isoformat(),
                "manager_approval": "pending"
            }
            
            # Store in mock database
            self.mock_database["leave_requests"][request_id] = leave_request
            
            # Calculate days requested
            days_requested = self._calculate_leave_days(
                params.get("start_date"), 
                params.get("end_date"), 
                params.get("duration", "full_day")
            )
            
            response_message = f"""Your leave request has been submitted successfully.
            
📋 **Request Details:**
• Request ID: {request_id}
• Leave Type: {params.get("leave_type", "").title()}
• Dates: {params.get("start_date")} to {params.get("end_date")}
• Duration: {days_requested} day(s)
• Status: Pending Manager Approval

Your manager will be notified for approval. You'll receive an update once reviewed."""
            
            return {
                "success": True,
                "data": leave_request,
                "message": response_message
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to submit leave request. Please check your details and try again."
            }
    
    def execute_cancel_leave(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Execute leave cancellation"""
        try:
            request_id = params.get("leave_request_id")
            
            if not request_id:
                return {
                    "success": False,
                    "error": "Missing leave request ID",
                    "message": "Please provide the leave request ID you want to cancel."
                }
            
            # Find leave request (in production, query actual database)
            leave_request = self.mock_database["leave_requests"].get(request_id)
            
            if not leave_request:
                # Try to find by partial ID match
                matching_requests = [
                    req for req_id, req in self.mock_database["leave_requests"].items()
                    if request_id.upper() in req_id.upper() and req["user_id"] == user_id
                ]
                
                if not matching_requests:
                    return {
                        "success": False,
                        "error": "Leave request not found",
                        "message": f"Could not find leave request with ID: {request_id}"
                    }
                
                leave_request = matching_requests[0]
                request_id = leave_request["id"]
            
            # Check if cancellation is allowed
            if leave_request["status"] == "cancelled":
                return {
                    "success": False,
                    "error": "Already cancelled",
                    "message": "This leave request is already cancelled."
                }
            
            # Update status
            leave_request["status"] = "cancelled"
            leave_request["cancelled_on"] = datetime.now().isoformat()
            
            response_message = f"""Your leave request has been cancelled successfully.
            
            📋 **Cancelled Request:**
            • Request ID: {request_id}
            • Leave Type: {leave_request.get("leave_type", "").title()}
            • Dates: {leave_request.get("start_date")} to {leave_request.get("end_date")}
            • Status: Cancelled

            Your manager has been notified of the cancellation."""
            
            return {
                "success": True,
                "data": leave_request,
                "message": response_message
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to cancel leave request. Please try again."
            }
    
    def execute_check_leave_balance(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Execute leave balance check"""
        try:
            # Get user's leave balance (mock data)
            balance = self._get_user_leave_balance(user_id)
            
            leave_type = params.get("leave_type")
            
            if leave_type:
                # Show specific leave type balance
                if leave_type in balance:
                    response_message = f"""**{leave_type.title()} Leave Balance:**
• Available: {balance[leave_type]['available']} days
• Used: {balance[leave_type]['used']} days
• Total: {balance[leave_type]['total']} days"""
                else:
                    response_message = f"Leave type '{leave_type}' not found in your balance."
            else:
                # Show all leave balances
                response_message = """**Your Leave Balance:**

🏖️ **Casual Leave**
• Available: {casual[available]} days
• Used: {casual[used]} days
• Total: {casual[total]} days

🏥 **Sick Leave**
• Available: {sick[available]} days  
• Used: {sick[used]} days
• Total: {sick[total]} days

✈️ **Vacation Leave**
• Available: {vacation[available]} days
• Used: {vacation[used]} days
• Total: {vacation[total]} days""".format(
                    casual=balance["casual"],
                    sick=balance["sick"],
                    vacation=balance["vacation"]
                )
            
            return {
                "success": True,
                "data": balance,
                "message": response_message
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to retrieve leave balance. Please try again."
            }
    
    def execute_update_personal_details(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Execute personal details update"""
        try:
            field = params.get("field_to_update")
            new_value = params.get("new_value")
            
            if not field or not new_value:
                return {
                    "success": False,
                    "error": "Missing field or value",
                    "message": "Please specify which field you want to update and the new value."
                }
            
            # Update user details (mock)
            if user_id not in self.mock_database["employee_details"]:
                self.mock_database["employee_details"][user_id] = {}
            
            self.mock_database["employee_details"][user_id][field] = new_value
            self.mock_database["employee_details"][user_id]["updated_on"] = datetime.now().isoformat()
            
            response_message = f"""Your personal details have been updated successfully.
            
✅ **Updated Information:**
• Field: {field.replace('_', ' ').title()}
• New Value: {new_value}
• Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}

The changes will be reflected in your employee profile within 24 hours."""
            
            return {
                "success": True,
                "data": {
                    "field": field,
                    "new_value": new_value,
                    "updated_on": datetime.now().isoformat()
                },
                "message": response_message
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to update personal details. Please try again."
            }
    
    def execute_raise_hr_ticket(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Execute HR ticket creation"""
        try:
            # Generate ticket ID
            ticket_id = f"HR{datetime.now().strftime('%Y%m%d')}{str(uuid.uuid4())[:6].upper()}"
            
            # Create ticket record
            ticket = {
                "id": ticket_id,
                "user_id": user_id,
                "issue_type": params.get("issue_type"),
                "description": params.get("description"),
                "priority": params.get("priority", "medium"),
                "status": "open",
                "created_on": datetime.now().isoformat(),
                "assigned_to": "HR Team"
            }
            
            # Store in mock database
            self.mock_database["hr_tickets"][ticket_id] = ticket
            
            # Estimate response time based on priority
            response_time = {
                "high": "4-8 hours",
                "medium": "1-2 business days", 
                "low": "3-5 business days"
            }.get(params.get("priority", "medium"), "1-2 business days")
            
            response_message = f"""Your HR support ticket has been created successfully.
            
🎫 **Ticket Details:**
• Ticket ID: {ticket_id}
• Issue Type: {params.get("issue_type", "").replace('_', ' ').title()}
• Priority: {params.get("priority", "medium").title()}
• Status: Open
• Expected Response: {response_time}

Our HR team will review your request and respond within the expected timeframe."""
            
            return {
                "success": True,
                "data": ticket,
                "message": response_message
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": "Failed to create HR ticket. Please try again."
            }
    
    def execute_schedule_meeting(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Execute meeting scheduling"""
        # Placeholder for meeting scheduling
        response_message = """I'll help you schedule a meeting with HR.
        
Please provide:
• Preferred date and time
• Meeting purpose
• Duration needed

Our HR team will contact you within 1 business day to confirm the appointment."""
        
        return {
            "success": True,
            "data": {},
            "message": response_message
        }
    
    def execute_request_document(self, params: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Execute document request"""
        # Placeholder for document requests
        response_message = """Your document request has been noted.
        
The requested documents will be prepared and sent to your registered email address within 3-5 business days.

For urgent document needs, please contact HR directly."""
        
        return {
            "success": True,
            "data": {},
            "message": response_message
        }
    
    def _calculate_leave_days(self, start_date: str, end_date: str, duration: str) -> float:
        """Calculate number of leave days requested"""
        # Simplified calculation (in production, use proper business day calculation)
        try:
            from datetime import datetime
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.strptime(end_date, "%Y-%m-%d")
            days = (end - start).days + 1
            
            if duration == "half_day":
                return days * 0.5
            return days
        except:
            return 1  # Default to 1 day if calculation fails
    
    def _get_user_leave_balance(self, user_id: str) -> Dict[str, Dict[str, int]]:
        """Get user's leave balance (mock data)"""
        # In production, this would query the actual HR system
        return {
            "casual": {"total": 12, "used": 3, "available": 9},
            "sick": {"total": 10, "used": 1, "available": 9},
            "vacation": {"total": 15, "used": 5, "available": 10}
        }