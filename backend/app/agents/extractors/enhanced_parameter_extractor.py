"""
Enhanced parameter extractor with slot filling capabilities.
Intelligently extracts and validates parameters for different intents.
"""

from typing import Dict, Any, List, Optional, Tuple
from langchain_google_genai import ChatGoogleGenerativeAI
import json
import re
from datetime import datetime, timedelta

from app.agents.interfaces.agent_interfaces import IParameterExtractor
from app.core.config import settings
from app.exceptions.custom_exceptions import ParameterExtractionError
from app.utils.helpers import logger
from app.models.conversation_state import INTENT_PARAMETERS

class EnhancedParameterExtractor(IParameterExtractor):
    """
    Enhanced parameter extractor with natural language understanding
    and context-aware slot filling.
    """
    
    def __init__(self):
        """Initialize the parameter extractor"""
        try:
            self.llm = ChatGoogleGenerativeAI(
                model="gemma-3-12b",
                google_api_key=settings.google_api_key,
                temperature=0.1,  # Low temperature for consistent extraction
                max_output_tokens=200,
            )
        except Exception as e:
            raise ParameterExtractionError(f"Failed to initialize parameter extractor: {e}")
        
        # Parameter extraction prompts for each intent
        self.extraction_prompts = self._build_extraction_prompts()
    
    def extract_parameters(self, message: str, intent: str, 
                         existing_params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Extract parameters from user message based on intent.
        
        Args:
            message: User's input message
            intent: Detected intent
            existing_params: Already collected parameters from conversation
            
        Returns:
            Dictionary of extracted parameters
        """
        if not message or not message.strip():
            raise ParameterExtractionError("Empty message provided")
        
        if intent not in INTENT_PARAMETERS:
            logger.warning(f"Unknown intent for parameter extraction: {intent}")
            return {}
        
        try:
            # Get required and optional parameters for this intent
            param_config = INTENT_PARAMETERS[intent]
            required_params = param_config.get("required", [])
            optional_params = param_config.get("optional", [])
            all_params = required_params + optional_params
            
            # Extract parameters using LLM
            extracted_params = self._llm_extract_parameters(message, intent, all_params)
            
            # Merge with existing parameters (new values override)
            if existing_params:
                merged_params = existing_params.copy()
                merged_params.update(extracted_params)
                extracted_params = merged_params
            
            # Validate and normalize parameters
            validated_params = self._validate_parameters(extracted_params, intent)
            
            logger.info(f"Extracted parameters for {intent}: {validated_params}")
            return validated_params
            
        except Exception as e:
            if isinstance(e, ParameterExtractionError):
                raise
            raise ParameterExtractionError(f"Parameter extraction failed: {e}")
    
    def _llm_extract_parameters(self, message: str, intent: str, 
                              parameters: List[str]) -> Dict[str, Any]:
        """Use LLM to extract parameters from message"""
        
        # Get intent-specific prompt
        base_prompt = self.extraction_prompts.get(intent, self._get_generic_prompt())
        
        # Build parameter list for prompt
        param_list = ", ".join(parameters)
        
        prompt = f"""Extract parameters from the user message for intent '{intent}'.

PARAMETERS TO EXTRACT: {param_list}

USER MESSAGE: "{message}"

{base_prompt}

Extract ONLY the parameters that are explicitly mentioned or can be clearly inferred.
Return as valid JSON object. If a parameter is not found, omit it from the response.

Example response format:
{{
    "leave_type": "casual",
    "start_date": "2026-02-10",
    "reason": "personal work"
}}

EXTRACTED PARAMETERS:"""
        
        try:
            response = self.llm.invoke(prompt)
            result_text = response.content.strip()
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                params_json = json_match.group(0)
                extracted_params = json.loads(params_json)
                return extracted_params
            else:
                logger.warning(f"No JSON found in LLM response: {result_text}")
                return {}
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from LLM response: {e}")
            return {}
        except Exception as e:
            logger.error(f"LLM parameter extraction failed: {e}")
            return {}
    
    def _validate_parameters(self, params: Dict[str, Any], intent: str) -> Dict[str, Any]:
        """Validate and normalize extracted parameters"""
        validated = {}
        
        for key, value in params.items():
            if not value or (isinstance(value, str) and not value.strip()):
                continue
                
            # Intent-specific validation
            if intent == "apply_leave":
                validated_param = self._validate_leave_params(key, value)
            elif intent == "cancel_leave":
                validated_param = self._validate_cancel_params(key, value)
            elif intent == "update_personal_details":
                validated_param = self._validate_update_params(key, value)
            elif intent == "raise_hr_ticket":
                validated_param = self._validate_ticket_params(key, value)
            else:
                validated_param = value
            
            if validated_param is not None:
                validated[key] = validated_param
        
        return validated
    
    def _validate_leave_params(self, key: str, value: Any) -> Any:
        """Validate leave-specific parameters"""
        if key == "leave_type":
            valid_types = ["casual", "sick", "vacation", "maternity", "paternity"]
            if str(value).lower() in valid_types:
                return str(value).lower()
            else:
                # Try to map common variations
                type_mapping = {
                    "personal": "casual",
                    "medical": "sick",
                    "holiday": "vacation",
                    "annual": "vacation"
                }
                return type_mapping.get(str(value).lower(), value)
        
        elif key in ["start_date", "end_date"]:
            return self._normalize_date(value)
        
        elif key == "duration":
            if str(value).lower() in ["full", "full_day", "full day", "whole day"]:
                return "full_day"
            elif str(value).lower() in ["half", "half_day", "half day"]:
                return "half_day"
            return value
        
        return value
    
    def _validate_cancel_params(self, key: str, value: Any) -> Any:
        """Validate cancellation parameters"""
        if key == "leave_request_id":
            # Try to extract ID from various formats
            id_str = str(value).upper()
            # Remove common prefixes
            for prefix in ["ID", "REQ", "LR", "LEAVE"]:
                if id_str.startswith(prefix):
                    id_str = id_str[len(prefix):].strip(" -_")
            return id_str
        
        return value
    
    def _validate_update_params(self, key: str, value: Any) -> Any:
        """Validate personal details update parameters"""
        if key == "field_to_update":
            # Map common variations
            field_mapping = {
                "phone": "phone_number",
                "mobile": "phone_number",
                "contact": "phone_number",
                "email": "email_address",
                "mail": "email_address",
                "address": "home_address",
                "emergency contact": "emergency_contact"
            }
            return field_mapping.get(str(value).lower(), value)
        
        return value
    
    def _validate_ticket_params(self, key: str, value: Any) -> Any:
        """Validate HR ticket parameters"""
        if key == "issue_type":
            # Map to standard categories
            type_mapping = {
                "payroll": "payroll_issue",
                "salary": "payroll_issue",
                "benefits": "benefits_inquiry",
                "insurance": "benefits_inquiry",
                "policy": "policy_question",
                "harassment": "workplace_issue",
                "discrimination": "workplace_issue",
                "technical": "technical_support"
            }
            return type_mapping.get(str(value).lower(), value)
        
        elif key == "priority":
            if str(value).lower() in ["high", "urgent", "critical"]:
                return "high"
            elif str(value).lower() in ["normal", "medium", "standard"]:
                return "medium"
            elif str(value).lower() in ["low", "minor"]:
                return "low"
            return "medium"  # default
        
        return value
    
    def _normalize_date(self, date_value: Any) -> Optional[str]:
        """Normalize various date formats to ISO format"""
        if not date_value:
            return None
        
        date_str = str(date_value).strip().lower()
        
        # Handle relative dates
        if "today" in date_str:
            return datetime.now().strftime("%Y-%m-%d")
        elif "tomorrow" in date_str:
            return (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        elif "monday" in date_str or "tuesday" in date_str or "wednesday" in date_str or \
             "thursday" in date_str or "friday" in date_str:
            # Handle "next Monday", etc. (simplified)
            return self._next_weekday(date_str)
        
        # Try to parse absolute dates (simplified - in production use dateutil)
        date_patterns = [
            r"(\d{4}-\d{2}-\d{2})",  # 2026-02-10
            r"(\d{2}/\d{2}/\d{4})",  # 02/10/2026
            r"(\d{2}-\d{2}-\d{4})",  # 02-10-2026
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, date_str)
            if match:
                # Simple validation (in production, use proper date parsing)
                return match.group(1) if "-" in match.group(1) else self._convert_date_format(match.group(1))
        
        return date_str  # Return as-is if can't parse
    
    def _next_weekday(self, date_str: str) -> str:
        """Get next occurrence of weekday (simplified implementation)"""
        # This is a simplified implementation
        # In production, use proper date parsing libraries
        return (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    
    def _convert_date_format(self, date_str: str) -> str:
        """Convert MM/DD/YYYY or MM-DD-YYYY to YYYY-MM-DD"""
        # Simplified conversion
        if "/" in date_str:
            parts = date_str.split("/")
        else:
            parts = date_str.split("-")
        
        if len(parts) == 3:
            return f"{parts[2]}-{parts[0].zfill(2)}-{parts[1].zfill(2)}"
        
        return date_str
    
    def _build_extraction_prompts(self) -> Dict[str, str]:
        """Build intent-specific extraction prompts"""
        return {
            "apply_leave": """
            For leave applications, extract these parameters:
            - leave_type: casual, sick, vacation, maternity, paternity
            - start_date: when leave starts (YYYY-MM-DD format)
            - end_date: when leave ends (YYYY-MM-DD format)
            - reason: reason for leave
            - duration: full_day or half_day
            
            Be flexible with date formats and convert to YYYY-MM-DD.
            Map common leave type variations (personal=casual, medical=sick, etc.)
            """,
            
            "cancel_leave": """
            For leave cancellations, extract:
            - leave_request_id: ID or reference number of leave to cancel
            
            Look for patterns like "ID123", "REQ456", "leave request LR789"
            """,
            
            "update_personal_details": """
            For personal detail updates, extract:
            - field_to_update: which field (phone_number, email_address, home_address, etc.)
            - new_value: the new value for that field
            
            Map common variations (phone=phone_number, email=email_address)
            """,
            
            "raise_hr_ticket": """
            For HR tickets, extract:
            - issue_type: category of issue (payroll_issue, benefits_inquiry, policy_question, etc.)
            - description: detailed description of the issue
            - priority: high, medium, low (default: medium)
            """
        }
    
    def _get_generic_prompt(self) -> str:
        """Generic extraction prompt for unknown intents"""
        return """
        Extract any relevant parameters from the user message.
        Focus on dates, names, types, quantities, and specific requests.
        """
    
    def get_missing_parameters(self, intent: str, collected_params: Dict[str, Any]) -> List[str]:
        """Get list of missing required parameters for an intent"""
        if intent not in INTENT_PARAMETERS:
            return []
        
        required_params = INTENT_PARAMETERS[intent].get("required", [])
        missing = []
        
        for param in required_params:
            if param not in collected_params or not collected_params[param]:
                missing.append(param)
        
        return missing