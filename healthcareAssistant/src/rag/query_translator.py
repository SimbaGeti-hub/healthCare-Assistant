"""
Query Translator for Advanced RAG
Transforms user queries for better retrieval.
"""

from typing import List
from src.utils.logger import logger
from src.prompts.templates import template_manager


class QueryTranslator:
    """Translates and expands user queries for better retrieval."""
    
    def __init__(self):
        """Initialize query translator."""
        pass
    
    def generate_variations(self, query: str) -> List[str]:
        """
        Generate query variations for better retrieval.
        
        Args:
            query: Original user query
            
        Returns:
            List of query variations
        """
        logger.info(f"Generating query variations for: {query[:50]}...")
        
        variations = [query]  # Always include original
        
        # Add medical terminology if common terms used
        medical_terms = {
            "heart attack": ["myocardial infarction", "cardiac arrest", "coronary event"],
            "high blood pressure": ["hypertension", "elevated BP"],
            "sugar diabetes": ["diabetes mellitus", "hyperglycemia"],
            "breathing problems": ["respiratory distress", "dyspnea"],
            "stomach pain": ["abdominal pain", "gastric discomfort"],
        }
        
        query_lower = query.lower()
        for common, medical in medical_terms.items():
            if common in query_lower:
                for term in medical:
                    variations.append(query_lower.replace(common, term))
        
        # Remove duplicates while preserving order
        seen = set()
        unique_variations = []
        for var in variations:
            if var.lower() not in seen:
                seen.add(var.lower())
                unique_variations.append(var)
        
        logger.info(f"Generated {len(unique_variations)} query variations")
        return unique_variations[:3]  # Return top 3
    
    def expand_query(self, query: str) -> str:
        """
        Expand query with related terms.
        
        Args:
            query: Original query
            
        Returns:
            Expanded query
        """
        # Add context words for medical queries
        expansions = {
            "symptoms": "symptoms signs indicators manifestations",
            "treatment": "treatment therapy management intervention",
            "causes": "causes etiology risk factors",
            "prevention": "prevention prophylaxis risk reduction",
        }
        
        expanded = query
        for key, value in expansions.items():
            if key in query.lower():
                expanded = f"{query} {value}"
                break
        
        return expanded