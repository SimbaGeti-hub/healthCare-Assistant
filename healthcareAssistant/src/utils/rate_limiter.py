"""
Rate limiting utilities for the Healthcare RAG Chatbot.
Prevents API abuse and manages request quotas.
"""

import time
from collections import deque
from datetime import datetime, timedelta
from typing import Optional
from config.settings import MAX_REQUESTS_PER_MINUTE, MAX_REQUESTS_PER_HOUR
from src.utils.logger import logger


class RateLimiter:
    """Rate limiter to control API request frequency."""
    
    def __init__(
        self,
        max_per_minute: int = MAX_REQUESTS_PER_MINUTE,
        max_per_hour: int = MAX_REQUESTS_PER_HOUR
    ):
        """
        Initialize rate limiter.
        
        Args:
            max_per_minute: Maximum requests per minute
            max_per_hour: Maximum requests per hour
        """
        self.max_per_minute = max_per_minute
        self.max_per_hour = max_per_hour
        
        # Track requests
        self.minute_requests = deque()
        self.hour_requests = deque()
        
        logger.info(f"Rate limiter initialized: {max_per_minute}/min, {max_per_hour}/hour")
    
    def _clean_old_requests(self):
        """Remove requests outside the time windows."""
        now = datetime.now()
        
        # Clean minute window
        minute_ago = now - timedelta(minutes=1)
        while self.minute_requests and self.minute_requests[0] < minute_ago:
            self.minute_requests.popleft()
        
        # Clean hour window
        hour_ago = now - timedelta(hours=1)
        while self.hour_requests and self.hour_requests[0] < hour_ago:
            self.hour_requests.popleft()
    
    def can_proceed(self) -> tuple[bool, Optional[str]]:
        """
        Check if a request can proceed based on rate limits.
        
        Returns:
            Tuple of (can_proceed, error_message)
        """
        self._clean_old_requests()
        
        # Check minute limit
        if len(self.minute_requests) >= self.max_per_minute:
            remaining_time = 60 - (datetime.now() - self.minute_requests[0]).seconds
            message = f"Rate limit exceeded. Please wait {remaining_time} seconds."
            logger.warning(f"Minute rate limit exceeded: {len(self.minute_requests)}/{self.max_per_minute}")
            return False, message
        
        # Check hour limit
        if len(self.hour_requests) >= self.max_per_hour:
            oldest_request = self.hour_requests[0]
            remaining_time = 3600 - (datetime.now() - oldest_request).seconds
            message = f"Hourly limit reached. Please wait {remaining_time // 60} minutes."
            logger.warning(f"Hour rate limit exceeded: {len(self.hour_requests)}/{self.max_per_hour}")
            return False, message
        
        return True, None
    
    def add_request(self):
        """Record a new request."""
        now = datetime.now()
        self.minute_requests.append(now)
        self.hour_requests.append(now)
        
        logger.debug(
            f"Request recorded. Count: {len(self.minute_requests)}/min, "
            f"{len(self.hour_requests)}/hour"
        )
    
    def get_stats(self) -> dict:
        """
        Get current rate limit statistics.
        
        Returns:
            Dictionary with current usage stats
        """
        self._clean_old_requests()
        
        return {
            "requests_this_minute": len(self.minute_requests),
            "requests_this_hour": len(self.hour_requests),
            "max_per_minute": self.max_per_minute,
            "max_per_hour": self.max_per_hour,
            "remaining_minute": self.max_per_minute - len(self.minute_requests),
            "remaining_hour": self.max_per_hour - len(self.hour_requests),
        }
    
    def reset(self):
        """Reset all rate limit counters."""
        self.minute_requests.clear()
        self.hour_requests.clear()
        logger.info("Rate limiter reset")


# Global rate limiter instance
rate_limiter = RateLimiter()


def check_rate_limit() -> tuple[bool, Optional[str]]:
    """
    Convenience function to check rate limit.
    
    Returns:
        Tuple of (can_proceed, error_message)
    """
    return rate_limiter.can_proceed()


def record_request():
    """Convenience function to record a request."""
    rate_limiter.add_request()