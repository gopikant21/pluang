"""
Enhanced HR Agent workflow following the exact specifications.
Implements the 7-step workflow for information queries and action requests.
"""

from typing import Dict, Any, Optional, TYPE_CHECKING
import sys
import os

# Add the app directory to Python path to ensure proper imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if TYPE_CHECKING:
    from app.models.schemas import AgentResponse

from app.models.conversation_state import (
    ConversationStateManager, 
    MessageType, 
    ConversationStatus,
    INTENT_PARAMETERS
)
from app.utils.helpers import logger

class EnhancedHRAgent:
    """
    Enhanced HR Assistant that follows the exact 7-step workflow:
    1. Classify the message (INFORMATION_QUERY vs ACTION_REQUEST)
    2. Handle information queries with RAG
    3. Handle action requests with intent identification
    4. Parameter awareness (slot identification)
    5. Context-aware questioning (slot filling)
    6. Action execution
    7. Final user message
    """
    
    def __init__(self):
        """Initialize the enhanced HR agent with lazy imports"""
        self.state_manager = ConversationStateManager()
        
        # Lazy import to avoid circular dependencies
        self._classifier = None
        self._parameter_extractor = None
        self._rag_system = None
        self._action_executor = None
    
    @property
    def classifier(self):
        """Lazy load classifier to avoid circular imports"""
        if self._classifier is None:
            from app.agents.classifiers.enhanced_hr_classifier import EnhancedHRClassifier
            self._classifier = EnhancedHRClassifier()
        return self._classifier
    
    @property
    def parameter_extractor(self):
        """Lazy load parameter extractor to avoid circular imports"""
        if self._parameter_extractor is None:
            from app.agents.extractors.enhanced_parameter_extractor import EnhancedParameterExtractor
            self._parameter_extractor = EnhancedParameterExtractor()
        return self._parameter_extractor
    
    @property
    def rag_system(self):
        """Lazy load RAG system to avoid circular imports"""
        if self._rag_system is None:
            from app.agents.rag_system import HRDocumentRAG
            self._rag_system = HRDocumentRAG()
        return self._rag_system
    
    @property
    def action_executor(self):
        """Lazy load action executor to avoid circular imports"""
        if self._action_executor is None:
            from app.agents.action_executor import HRActionExecutor
            self._action_executor = HRActionExecutor()
        return self._action_executor
    
    def process_message(self, message: str, user_id: str = "anonymous", 
                       session_id: str = "default") -> 'AgentResponse':
        """
        Process user message through the 7-step workflow.
        
        Args:
            message: User's input message
            user_id: User identifier
            session_id: Session identifier
            
        Returns:
            AgentResponse with appropriate response
        """
        try:
            # Import AgentResponse here to avoid circular import
            from app.models.schemas import AgentResponse
            
            # Get or create conversation state
            conversation_state = self.state_manager.get_state(user_id, session_id)
            conversation_state.last_message = message
            
            # STEP 1: Classify the message
            intent, confidence = self.classifier.classify_intent(message)
            message_type = self.classifier.get_message_type(intent)
            
            logger.info(f"Step 1 - Classified: {message_type} -> {intent} (confidence: {confidence:.2f})")
            
            # STEP 2: If INFORMATION_QUERY - use RAG
            if message_type == MessageType.INFORMATION_QUERY:
                return self._handle_information_query(message, intent, confidence, AgentResponse)
            
            # STEP 3: If ACTION_REQUEST - identify intent
            elif message_type == MessageType.ACTION_REQUEST:
                return self._handle_action_request(
                    message, intent, confidence, conversation_state, user_id, AgentResponse
                )
            
            else:
                return self._create_error_response("Unable to classify message type", AgentResponse)
                
        except Exception as e:
            logger.error(f"Enhanced HR Agent processing failed: {e}")
            from app.models.schemas import AgentResponse
            return self._create_error_response(
                "Sorry, I encountered an unexpected error. Please try again.", AgentResponse
            )
    
    def _handle_information_query(self, message: str, intent: str, confidence: float, AgentResponse) -> 'AgentResponse':
        """Handle information queries using RAG system"""
        try:
            # Use RAG to get answer from HR documents
            response_text = self.rag_system.answer_query(message)
            
            return AgentResponse(
                intent=intent,
                confidence=confidence,
                parameters={},
                response_text=response_text,
                requires_action=False
            )
            
        except Exception as e:
            logger.error(f"Information query handling failed: {e}")
            return AgentResponse(
                intent=intent,
                confidence=confidence,
                parameters={},
                response_text="Sorry, I could not find this information in the available HR documents.",
                requires_action=False
            )
    
    def _handle_action_request(self, message: str, intent: str, confidence: float,
                             conversation_state, user_id: str, AgentResponse) -> 'AgentResponse':
        """Handle action requests through the workflow steps"""
        
        # STEP 4: Parameter awareness - get required parameters for this intent
        required_params = INTENT_PARAMETERS.get(intent, {}).get("required", [])
        
        # Update conversation state with new intent if different
        if conversation_state.intent != intent:
            conversation_state.set_intent(intent, required_params)
            conversation_state.message_type = MessageType.ACTION_REQUEST
        
        # Extract parameters from current message
        try:
            new_parameters = self.parameter_extractor.extract_parameters(
                message, intent, conversation_state.collected_parameters
            )
            
            # Update conversation state with new parameters
            conversation_state.update_parameters(new_parameters)
            
        except Exception as e:
            logger.error(f"Parameter extraction failed: {e}")
            new_parameters = {}
        
        # Update state manager
        self.state_manager.update_state(conversation_state)
        
        # STEP 5: Context-aware questioning (slot filling)
        if conversation_state.missing_parameters:
            return self._ask_for_missing_parameters(
                intent, conversation_state.missing_parameters, 
                conversation_state.collected_parameters, confidence, AgentResponse
            )
        
        # STEP 6: Action execution (all parameters collected)
        if conversation_state.status == ConversationStatus.READY_FOR_ACTION:
            return self._execute_action(
                intent, conversation_state.collected_parameters, 
                user_id, confidence, conversation_state, AgentResponse
            )
        
        # Fallback
        return self._create_error_response("Unable to process your request at this time.", AgentResponse)
    
    def _ask_for_missing_parameters(self, intent: str, missing_params: list, 
                                   collected_params: Dict[str, Any], 
                                   confidence: float, AgentResponse) -> 'AgentResponse':
        """STEP 5: Ask for missing parameters in a conversational way"""
        
        # Generate natural questions for missing parameters
        questions = []
        
        for param in missing_params[:2]:  # Ask for max 2 params at once for better UX
            question = self._generate_parameter_question(intent, param, collected_params)
            if question:
                questions.append(question)
        
        if not questions:
            # Fallback generic question
            param_names = [p.replace('_', ' ') for p in missing_params[:2]]
            if len(param_names) == 1:
                response_text = f"I need to know the {param_names[0]} to process your request."
            else:
                response_text = f"I need a few more details: {' and '.join(param_names)}."
        else:
            response_text = " ".join(questions)
        
        return AgentResponse(
            intent=intent,
            confidence=confidence,
            parameters=collected_params,
            response_text=response_text,
            requires_action=False
        )
    
    def _generate_parameter_question(self, intent: str, param: str, 
                                   collected_params: Dict[str, Any]) -> str:
        """Generate natural questions for specific parameters"""
        
        # Intent-specific parameter questions
        if intent == "apply_leave":
            if param == "leave_type":
                return "What type of leave would you like to apply for? (casual, sick, vacation, etc.)"
            elif param == "start_date":
                return "When would you like your leave to start?"
            elif param == "end_date":
                return "When will your leave end?"
            elif param == "reason":
                return "Could you please provide a reason for your leave?"
        
        elif intent == "cancel_leave":
            if param == "leave_request_id":
                return "Please provide your leave request ID or reference number."
        
        elif intent == "update_personal_details":
            if param == "field_to_update":
                return "Which information would you like to update? (phone number, email, address, etc.)"
            elif param == "new_value":
                field = collected_params.get("field_to_update", "information")
                return f"What's the new {field}?"
        
        elif intent == "raise_hr_ticket":
            if param == "issue_type":
                return "What type of issue would you like to report? (payroll, benefits, policy question, etc.)"
            elif param == "description":
                return "Please describe your issue in detail."
        
        # Generic fallback
        param_friendly = param.replace('_', ' ')
        return f"Please provide the {param_friendly}."
    
    def _execute_action(self, intent: str, parameters: Dict[str, Any], 
                       user_id: str, confidence: float,
                       conversation_state, AgentResponse) -> 'AgentResponse':
        """STEP 6: Execute the action with collected parameters"""
        
        try:
            # Execute the action
            execution_result = self.action_executor.execute_action(intent, parameters, user_id)
            
            if execution_result["success"]:
                # STEP 7: Final user message (success)
                response_text = execution_result["message"]
                
                # Reset conversation state for new conversation
                conversation_state.status = ConversationStatus.COMPLETED
                conversation_state.reset()
                self.state_manager.update_state(conversation_state)
                
                return AgentResponse(
                    intent=intent,
                    confidence=confidence,
                    parameters=parameters,
                    response_text=response_text,
                    requires_action=True
                )
            else:
                # Action failed
                error_message = execution_result.get("message", "Action execution failed.")
                return AgentResponse(
                    intent=intent,
                    confidence=confidence,
                    parameters=parameters,
                    response_text=error_message,
                    requires_action=False
                )
                
        except Exception as e:
            logger.error(f"Action execution failed: {e}")
            return AgentResponse(
                intent=intent,
                confidence=confidence,
                parameters=parameters,
                response_text="I encountered an error while processing your request. Please try again.",
                requires_action=False
            )
    
    def _create_error_response(self, error_message: str, AgentResponse) -> 'AgentResponse':
        """Create a standardized error response"""
        return AgentResponse(
            intent="error",
            confidence=0.0,
            parameters={},
            response_text=error_message,
            requires_action=False
        )
    
    def reset_conversation(self, user_id: str, session_id: str = "default"):
        """Reset conversation state for a user"""
        self.state_manager.clear_state(user_id, session_id)
    
    def get_conversation_status(self, user_id: str, session_id: str = "default") -> Dict[str, Any]:
        """Get current conversation status"""
        state = self.state_manager.get_state(user_id, session_id)
        return {
            "message_type": state.message_type,
            "intent": state.intent,
            "status": state.status,
            "collected_parameters": state.collected_parameters,
            "missing_parameters": state.missing_parameters
        }