"""
Advanced Caching System
Intelligent caching for performance optimization
"""

import logging
import hashlib
import json
import pickle
from pathlib import Path
from typing import Any, Optional, Callable
from datetime import datetime, timedelta
import time

logger = logging.getLogger(__name__)


class AdvancedCache:
    """Advanced caching system with TTL and invalidation"""
    
    def __init__(self, cache_dir: Path, default_ttl: int = 3600):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.default_ttl = default_ttl
        self.memory_cache = {}
        self.cache_stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'evictions': 0,
        }
    
    def _get_cache_key(self, key: str) -> str:
        """Generate cache key"""
        return hashlib.md5(key.encode()).hexdigest()
    
    def _get_cache_path(self, key: str) -> Path:
        """Get cache file path"""
        cache_key = self._get_cache_key(key)
        return self.cache_dir / f"{cache_key}.cache"
    
    def get(self, key: str) -> Optional[Any]:
        """Get from cache"""
        # Check memory cache first
        if key in self.memory_cache:
            entry = self.memory_cache[key]
            if entry['expires'] > time.time():
                self.cache_stats['hits'] += 1
                return entry['value']
            else:
                del self.memory_cache[key]
        
        # Check disk cache
        cache_path = self._get_cache_path(key)
        if cache_path.exists():
            try:
                with open(cache_path, 'rb') as f:
                    entry = pickle.load(f)
                
                if entry['expires'] > time.time():
                    # Load into memory cache
                    self.memory_cache[key] = entry
                    self.cache_stats['hits'] += 1
                    return entry['value']
                else:
                    # Expired, remove
                    cache_path.unlink()
                    self.cache_stats['evictions'] += 1
            except Exception as e:
                logger.error(f"Error reading cache: {str(e)}")
        
        self.cache_stats['misses'] += 1
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set cache value"""
        ttl = ttl or self.default_ttl
        expires = time.time() + ttl
        
        entry = {
            'value': value,
            'expires': expires,
            'created': time.time(),
        }
        
        # Store in memory
        self.memory_cache[key] = entry
        
        # Store on disk
        cache_path = self._get_cache_path(key)
        try:
            with open(cache_path, 'wb') as f:
                pickle.dump(entry, f)
            self.cache_stats['sets'] += 1
        except Exception as e:
            logger.error(f"Error writing cache: {str(e)}")
    
    def invalidate(self, key: str):
        """Invalidate cache entry"""
        # Remove from memory
        if key in self.memory_cache:
            del self.memory_cache[key]
        
        # Remove from disk
        cache_path = self._get_cache_path(key)
        if cache_path.exists():
            cache_path.unlink()
    
    def clear(self):
        """Clear all cache"""
        self.memory_cache.clear()
        
        for cache_file in self.cache_dir.glob("*.cache"):
            try:
                cache_file.unlink()
            except Exception as e:
                logger.error(f"Error removing cache file: {str(e)}")
        
        logger.info("Cache cleared")
    
    def get_stats(self) -> Dict:
        """Get cache statistics"""
        total_requests = self.cache_stats['hits'] + self.cache_stats['misses']
        hit_rate = (self.cache_stats['hits'] / total_requests * 100) if total_requests > 0 else 0
        
        return {
            **self.cache_stats,
            'hit_rate': round(hit_rate, 2),
            'memory_entries': len(self.memory_cache),
            'disk_entries': len(list(self.cache_dir.glob("*.cache"))),
        }


def cached(ttl: int = 3600, cache: Optional[AdvancedCache] = None):
    """Decorator for caching function results"""
    if cache is None:
        cache = AdvancedCache(Path("data/cache"), default_ttl=ttl)
    
    def decorator(func: Callable):
        def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            cache_key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            
            # Try to get from cache
            cached_value = cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Execute function
            result = func(*args, **kwargs)
            
            # Store in cache
            cache.set(cache_key, result, ttl=ttl)
            
            return result
        
        return wrapper
    return decorator

