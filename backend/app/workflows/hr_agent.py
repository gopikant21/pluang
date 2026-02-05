"""
HR Agent workflow using LangGraph.
Clean orchestration without fallback dependencies.
"""

from typing import TypedDict, Dict, Any
from langgraph.graph import StateGraph, END

from app.agents.factory import AgentFactory
from app.models.schemas import AgentResponse
from app.exceptions.custom_exceptions import IntentClassificationError, ParameterExtractionError
from app.utils.helpers import logger

class AgentState(TypedDict):
    """State management for the agent workflow"""
    user_message: str
    intent: str
    confidence: float
    parameters: Dict[str, Any]
    response: AgentResponse
    needs_clarification: bool
    error_message: str

class HRAgentWorkflow:
    """
    Main agent workflow using LangGraph.
    Follows Dependency Inversion Principle - depends on abstractions.
    """
    
    def __init__(self):
        """Initialize workflow with agent dependencies"""
        self.intent_classifier = AgentFactory.create_intent_classifier()
        self.parameter_extractor = AgentFactory.create_parameter_extractor()
        self.workflow = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        """Build the agent workflow graph with error handling"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("classify_intent", self._classify_intent)
        workflow.add_node("extract_parameters", self._extract_parameters)
        workflow.add_node("validate_parameters", self._validate_parameters)
        workflow.add_node("generate_response", self._generate_response)
        workflow.add_node("ask_clarification", self._ask_clarification)
        workflow.add_node("handle_error", self._handle_error)
        
        # Add edges
        workflow.set_entry_point("classify_intent")
        
        # Conditional edge from classify_intent
        workflow.add_conditional_edges(
            "classify_intent",
            self._check_classification_success,
            {
                "success": "extract_parameters",
                "error": "handle_error"
            }
        )
        
        # Conditional edge from extract_parameters
        workflow.add_conditional_edges(
            "extract_parameters", 
            self._check_extraction_success,
            {
                "success": "validate_parameters",
                "error": "handle_error"
            }
        )
        
        # Conditional edge from validate_parameters
        workflow.add_conditional_edges(
            "validate_parameters",
            self._should_clarify,
            {
                "clarify": "ask_clarification",
                "proceed": "generate_response"
            }
        )
        
        workflow.add_edge("ask_clarification", END)
        workflow.add_edge("generate_response", END)
        workflow.add_edge("handle_error", END)
        
        return workflow.compile()
    
    def _classify_intent(self, state: AgentState) -> AgentState:
        """Classify user intent with error handling"""
        try:
            intent, confidence = self.intent_classifier.classify_intent(state["user_message"])
            state["intent"] = intent
            state["confidence"] = confidence
            state["error_message"] = ""
            logger.info(f"Intent classified: {intent} (confidence: {confidence:.2f})")
        except IntentClassificationError as e:
            state["error_message"] = str(e)
            logger.error(f"Intent classification failed: {str(e)}")
        except Exception as e:
            state["error_message"] = f"Unexpected error in intent classification: {str(e)}"
            logger.error(f"Unexpected error in intent classification: {str(e)}")
        
        return state
    
    def _extract_parameters(self, state: AgentState) -> AgentState:
        """Extract parameters with error handling"""
        try:
            parameters = self.parameter_extractor.extract_parameters(
                state["user_message"], 
                state["intent"]
            )
            state["parameters"] = parameters
            state["error_message"] = ""
            logger.info(f"Parameters extracted: {parameters}")
        except ParameterExtractionError as e:
            state["error_message"] = str(e)
            logger.error(f"Parameter extraction failed: {str(e)}")
        except Exception as e:
            state["error_message"] = f"Unexpected error in parameter extraction: {str(e)}"
            logger.error(f"Unexpected error in parameter extraction: {str(e)}")
        
        return state
    
    def _validate_parameters(self, state: AgentState) -> AgentState:
        """Validate if we have all required parameters"""
        intent = state["intent"]
        parameters = state["parameters"]
        
        # Define required parameters for each intent
        required_params = {
            "apply_leave": ["leave_type", "duration"],
            "cancel_leave": ["action"],
            "check_leave_balance": [],
            "view_holidays": [],
            "hr_faq": [],
            "payroll_info": [],
            "benefits_info": []
        }
        
        missing_params = []
        if intent in required_params:
            for param in required_params[intent]:
                if param not in parameters or not parameters.get(param):
                    missing_params.append(param)
        
        state["needs_clarification"] = len(missing_params) > 0
        
        if missing_params:
            logger.info(f"Missing parameters for {intent}: {missing_params}")
        
        return state
    
    def _check_classification_success(self, state: AgentState) -> str:
        """Check if intent classification was successful"""
        return "error" if state.get("error_message") else "success"
    
    def _check_extraction_success(self, state: AgentState) -> str:
        """Check if parameter extraction was successful"""
        return "error" if state.get("error_message") else "success"
    
    def _should_clarify(self, state: AgentState) -> str:
        """Decide if clarification is needed"""
        return "clarify" if state["needs_clarification"] else "proceed"
    
    def _ask_clarification(self, state: AgentState) -> AgentState:
        """Generate clarification questions"""
        intent = state["intent"]
        
        clarification_messages = {
            "apply_leave": "I'd be happy to help you apply for leave. Please specify:\n- Leave type (casual/sick/vacation)\n- Duration (full day/half day)\n- Dates (if not already mentioned)",
            "cancel_leave": "To cancel your leave, please provide the leave details or leave ID you want to cancel.",
            "check_leave_balance": "I can check your leave balance. Would you like to see all leave types or a specific type?",
        }
        
        response_text = clarification_messages.get(
            intent, 
            "Could you provide more details about your request? I want to make sure I help you correctly."
        )
        
        state["response"] = AgentResponse(
            intent=intent,
            confidence=state["confidence"],
            parameters=state["parameters"],
            response_text=response_text,
            requires_action=False
        )
        return state
    
    def _generate_response(self, state: AgentState) -> AgentState:
        """Generate final response based on intent and parameters"""
        intent = state["intent"]
        parameters = state["parameters"]
        
        response_generators = {
            "apply_leave": self._generate_leave_response,
            "cancel_leave": self._generate_cancel_response,
            "check_leave_balance": self._generate_balance_response,
            "view_holidays": self._generate_holidays_response,
            "hr_faq": self._generate_faq_response,
            "payroll_info": self._generate_payroll_response,
            "benefits_info": self._generate_benefits_response,
        }
        
        generator = response_generators.get(intent, self._generate_default_response)
        response_text, requires_action = generator(parameters)
        
        state["response"] = AgentResponse(
            intent=intent,
            confidence=state["confidence"],
            parameters=parameters,
            response_text=response_text,
            requires_action=requires_action
        )
        return state
    
    def _handle_error(self, state: AgentState) -> AgentState:
        """Handle errors gracefully"""
        error_msg = state.get("error_message", "Unknown error occurred")
        
        state["response"] = AgentResponse(
            intent="error",
            confidence=0.0,
            parameters={},
            response_text=f"I'm sorry, I encountered an issue processing your request: {error_msg}. Please try rephrasing your message or contact support if the issue persists.",
            requires_action=False
        )
        return state
    
    def _generate_leave_response(self, params: Dict[str, Any]) -> tuple[str, bool]:
        """Generate leave application response"""
        leave_type = params.get("leave_type", "leave")
        from_date = params.get("from_date", "specified date")
        
        response = f"I'll process your {leave_type} leave application for {from_date}. The request will be submitted to your manager for approval."
        return response, True
    
    def _generate_cancel_response(self, params: Dict[str, Any]) -> tuple[str, bool]:
        """Generate leave cancellation response"""
        response = "I'll help you cancel your leave request. The cancellation will be processed and your manager will be notified."
        return response, True
    
    def _generate_balance_response(self, params: Dict[str, Any]) -> tuple[str, bool]:
        """Generate leave balance response"""
        response = "Here's your current leave balance:\n• Casual Leave: 10 days\n• Sick Leave: 5 days\n• Vacation Leave: 15 days"
        return response, False
    
    def _generate_holidays_response(self, params: Dict[str, Any]) -> tuple[str, bool]:
        """Generate holidays response"""
        response = "Here are the upcoming company holidays:\n• New Year's Day - Jan 1, 2026\n• Independence Day - Jul 4, 2026\n• Christmas Day - Dec 25, 2026"
        return response, False
    
    def _generate_faq_response(self, params: Dict[str, Any]) -> tuple[str, bool]:
        """Generate HR FAQ response"""
        response = "I can help you with HR policies and procedures. What specific information are you looking for?"
        return response, False
    
    def _generate_payroll_response(self, params: Dict[str, Any]) -> tuple[str, bool]:
        """Generate payroll info response"""
        response = "For payroll inquiries, please contact the HR department or check your employee portal for salary and payment information."
        return response, False
    
    def _generate_benefits_response(self, params: Dict[str, Any]) -> tuple[str, bool]:
        """Generate benefits info response"""
        response = "Our employee benefits include health insurance, dental coverage, retirement plans, and wellness programs. Would you like details about any specific benefit?"
        return response, False
    
    def _generate_default_response(self, params: Dict[str, Any]) -> tuple[str, bool]:
        """Generate default response"""
        response = "I'm here to help with your HR needs. You can ask about leave, holidays, policies, or other HR-related questions."
        return response, False
    
    def process_message(self, message: str) -> AgentResponse:
        """
        Process user message through the workflow.
        
        Args:
            message: User's input message
            
        Returns:
            AgentResponse with intent, parameters, and response text
        """
        initial_state = AgentState(
            user_message=message,
            intent="",
            confidence=0.0,
            parameters={},
            response=None,
            needs_clarification=False,
            error_message=""
        )
        
        try:
            result = self.workflow.invoke(initial_state)
            return result["response"]
        except Exception as e:
            logger.error(f"Workflow execution failed: {str(e)}")
            return AgentResponse(
                intent="error",
                confidence=0.0,
                parameters={},
                response_text="I'm sorry, I encountered an unexpected error. Please try again or contact support.",
                requires_action=False
            )