"""
Token Usage and Cost Calculator
Tracks API usage and estimates costs.
"""

import tiktoken
from typing import Dict
from datetime import datetime


class TokenCounter:
    """Track token usage and calculate costs."""
    
    # OpenAI pricing (per 1K tokens)
    PRICING = {
        "gpt-4-turbo-preview": {"input": 0.01, "output": 0.03},
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
        "gpt-4o": {"input": 0.005, "output": 0.015},
        "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
    }
    
    def __init__(self):
        """Initialize token counter."""
        self.session_stats = {
            "total_input_tokens": 0,
            "total_output_tokens": 0,
            "total_cost": 0.0,
            "queries": [],
            "start_time": datetime.now()
        }
        
        try:
            self.encoder = tiktoken.encoding_for_model("gpt-4")
        except:
            self.encoder = tiktoken.get_encoding("cl100k_base")
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        try:
            return len(self.encoder.encode(text))
        except:
            return len(text) // 4  # Rough estimate
    
    def calculate_cost(self, input_tokens: int, output_tokens: int, model: str) -> float:
        """Calculate cost for API call."""
        if model not in self.PRICING:
            model = "gpt-4-turbo-preview"
        
        pricing = self.PRICING[model]
        input_cost = (input_tokens / 1000) * pricing["input"]
        output_cost = (output_tokens / 1000) * pricing["output"]
        
        return input_cost + output_cost
    
    def log_query(self, query: str, response: str, model: str, context: str = ""):
        """Log a query with token usage."""
        input_tokens = self.count_tokens(query + context)
        output_tokens = self.count_tokens(response)
        cost = self.calculate_cost(input_tokens, output_tokens, model)
        
        self.session_stats["total_input_tokens"] += input_tokens
        self.session_stats["total_output_tokens"] += output_tokens
        self.session_stats["total_cost"] += cost
        
        self.session_stats["queries"].append({
            "timestamp": datetime.now().isoformat(),
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost": cost
        })
    
    def get_session_stats(self) -> Dict:
        """Get session statistics."""
        return {
            "total_queries": len(self.session_stats["queries"]),
            "total_input_tokens": self.session_stats["total_input_tokens"],
            "total_output_tokens": self.session_stats["total_output_tokens"],
            "total_tokens": self.session_stats["total_input_tokens"] + 
                          self.session_stats["total_output_tokens"],
            "total_cost": self.session_stats["total_cost"],
            "avg_cost_per_query": (self.session_stats["total_cost"] / 
                                  len(self.session_stats["queries"])) 
                                  if self.session_stats["queries"] else 0
        }
    
    def get_last_query_stats(self) -> Dict:
        """Get stats for last query."""
        if not self.session_stats["queries"]:
            return None
        return self.session_stats["queries"][-1]
    
    def reset_session(self):
        """Reset session statistics."""
        self.session_stats = {
            "total_input_tokens": 0,
            "total_output_tokens": 0,
            "total_cost": 0.0,
            "queries": [],
            "start_time": datetime.now()
        }


# Global instance
token_counter = TokenCounter()