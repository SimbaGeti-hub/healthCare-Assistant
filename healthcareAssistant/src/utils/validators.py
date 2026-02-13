"""
Input validation utilities for the Healthcare RAG Chatbot.
Ensures user inputs are safe and properly formatted.
"""

import re
from typing import Tuple
from src.utils.logger import logger


class InputValidator:
    """Validates user inputs for security and format."""
    
    # Maximum input lengths
    MAX_QUERY_LENGTH = 1000
    MAX_NAME_LENGTH = 100
    MAX_MEDICATION_LENGTH = 200
    
    # Dangerous patterns
    INJECTION_PATTERNS = [
        r"<script",
        r"javascript:",
        r"on\w+\s*=",
        r"eval\s*\(",
        r"exec\s*\(",
    ]
    
    @staticmethod
    def validate_query(query: str) -> Tuple[bool, str]:
        """
        Validate user query input.
        
        Args:
            query: User's question or message
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not query or not query.strip():
            return False, "Query cannot be empty"
        
        if len(query) > InputValidator.MAX_QUERY_LENGTH:
            return False, f"Query exceeds maximum length of {InputValidator.MAX_QUERY_LENGTH} characters"
        
        # Check for injection attempts
        query_lower = query.lower()
        for pattern in InputValidator.INJECTION_PATTERNS:
            if re.search(pattern, query_lower, re.IGNORECASE):
                logger.warning(f"Potential injection attempt detected: {pattern}")
                return False, "Invalid characters detected in query"
        
        return True, ""
    
    @staticmethod
    def validate_numeric_input(value: str, min_val: float = None, max_val: float = None) -> Tuple[bool, str, float]:
        """
        Validate numeric input.
        
        Args:
            value: String representation of number
            min_val: Minimum acceptable value
            max_val: Maximum acceptable value
            
        Returns:
            Tuple of (is_valid, error_message, parsed_value)
        """
        try:
            num = float(value)
            
            if min_val is not None and num < min_val:
                return False, f"Value must be at least {min_val}", 0.0
            
            if max_val is not None and num > max_val:
                return False, f"Value must not exceed {max_val}", 0.0
            
            return True, "", num
            
        except ValueError:
            return False, "Invalid numeric input", 0.0
    
    @staticmethod
    def sanitize_text(text: str) -> str:
        """
        Sanitize text input by removing potentially dangerous content.
        
        Args:
            text: Input text
            
        Returns:
            Sanitized text
        """
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        # Limit length
        if len(text) > InputValidator.MAX_QUERY_LENGTH:
            text = text[:InputValidator.MAX_QUERY_LENGTH]
        
        return text.strip()
    
    @staticmethod
    def validate_medication_name(medication: str) -> Tuple[bool, str]:
        """
        Validate medication name input.
        
        Args:
            medication: Medication name
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not medication or not medication.strip():
            return False, "Medication name cannot be empty"
        
        if len(medication) > InputValidator.MAX_MEDICATION_LENGTH:
            return False, f"Medication name too long (max {InputValidator.MAX_MEDICATION_LENGTH} characters)"
        
        # Only allow alphanumeric, spaces, hyphens, and parentheses
        if not re.match(r'^[a-zA-Z0-9\s\-()]+$', medication):
            return False, "Medication name contains invalid characters"
        
        return True, ""
    
    @staticmethod
    def validate_symptoms(symptoms: str) -> Tuple[bool, str]:
        """
        Validate symptom description.
        
        Args:
            symptoms: Symptom description
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not symptoms or not symptoms.strip():
            return False, "Symptoms description cannot be empty"
        
        if len(symptoms) > InputValidator.MAX_QUERY_LENGTH:
            return False, "Symptoms description too long"
        
        # Basic validation
        if len(symptoms.strip()) < 3:
            return False, "Please provide a more detailed description"
        
        return True, ""


# Convenience function
def validate_input(input_text: str, input_type: str = "query") -> Tuple[bool, str]:
    """
    Convenience function to validate different types of inputs.
    
    Args:
        input_text: Text to validate
        input_type: Type of input (query, medication, symptoms)
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    validator = InputValidator()
    
    if input_type == "query":
        return validator.validate_query(input_text)
    elif input_type == "medication":
        return validator.validate_medication_name(input_text)
    elif input_type == "symptoms":
        return validator.validate_symptoms(input_text)
    else:
        return True, ""