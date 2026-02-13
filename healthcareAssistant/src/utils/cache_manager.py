"""
Advanced Caching System
Caches LLM responses to reduce API calls and costs.
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, List


class CacheManager:
    """Manages caching of LLM responses."""
    
    def __init__(self, cache_dir: Path = None, ttl_hours: int = 24):
        """Initialize cache manager."""
        self.cache_dir = cache_dir or Path("data/cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.cache_file = self.cache_dir / "responses.json"
        self.stats_file = self.cache_dir / "stats.json"
        
        self.ttl = timedelta(hours=ttl_hours)
        self.cache = self._load_cache()
        self.stats = self._load_stats()
    
    def _load_cache(self) -> Dict:
        """Load cache from file."""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_cache(self):
        """Save cache to file."""
        try:
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving cache: {e}")
    
    def _load_stats(self) -> Dict:
        """Load cache statistics."""
        if self.stats_file.exists():
            try:
                with open(self.stats_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        return {"hits": 0, "misses": 0, "total_saved_cost": 0.0}
    
    def _save_stats(self):
        """Save statistics."""
        try:
            with open(self.stats_file, 'w') as f:
                json.dump(self.stats, f, indent=2)
        except:
            pass
    
    def _generate_key(self, text: str, model: str = "") -> str:
        """Generate cache key."""
        normalized = text.lower().strip()
        if model:
            normalized = f"{model}:{normalized}"
        hash_object = hashlib.md5(normalized.encode('utf-8'))
        return hash_object.hexdigest()
    
    def _is_expired(self, entry: Dict) -> bool:
        """Check if entry is expired."""
        if "timestamp" not in entry:
            return True
        try:
            cached_time = datetime.fromisoformat(entry["timestamp"])
            return datetime.now() - cached_time > self.ttl
        except:
            return True
    
    def get_cached_response(self, query: str, model: str, context: str = "") -> Optional[str]:
        """Get cached response."""
        cache_key = self._generate_key(query + context, model)
        
        if cache_key in self.cache:
            entry = self.cache[cache_key]
            
            if not self._is_expired(entry):
                self.stats["hits"] += 1
                self.stats["total_saved_cost"] += entry.get("cost", 0.01)
                self._save_stats()
                return entry["response"]
        
        self.stats["misses"] += 1
        self._save_stats()
        return None
    
    def cache_response(self, query: str, response: str, model: str,
                      context: str = "", cost: float = 0.01, sources: List = None):
        """Cache a response."""
        cache_key = self._generate_key(query + context, model)
        
        self.cache[cache_key] = {
            "query": query,
            "response": response,
            "model": model,
            "cost": cost,
            "sources": sources if sources else [],
            "timestamp": datetime.now().isoformat()
        }
        
        # Clean old entries periodically
        if len(self.cache) % 10 == 0:
            self.cache = {k: v for k, v in self.cache.items() 
                         if not self._is_expired(v)}
        
        self._save_cache()
    
    def get_stats(self) -> Dict:
        """Get cache statistics."""
        total = self.stats["hits"] + self.stats["misses"]
        hit_rate = (self.stats["hits"] / total * 100) if total > 0 else 0
        
        return {
            "hits": self.stats["hits"],
            "misses": self.stats["misses"],
            "hit_rate": hit_rate,
            "total_saved_cost": self.stats["total_saved_cost"],
            "cache_size": len(self.cache)
        }
    
    def clear_cache(self):
        """Clear all caches."""
        self.cache = {}
        self._save_cache()
    
    def clear_stats(self):
        """Clear statistics."""
        self.stats = {"hits": 0, "misses": 0, "total_saved_cost": 0.0}
        self._save_stats()


# Global instance
cache_manager = CacheManager(ttl_hours=24)