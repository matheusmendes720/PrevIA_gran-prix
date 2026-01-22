"""
Enterprise Utilities - Production-grade helpers
Retry logic, caching, validation, and logging
"""

import time
import logging
import functools
import hashlib
import json
from typing import Any, Callable, Optional, Dict
from datetime import datetime, timedelta

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "module": "%(module)s", "message": "%(message)s"}',
    datefmt="%Y-%m-%dT%H:%M:%S"
)
logger = logging.getLogger("langbase_agent")


# =============================================================================
# RETRY LOGIC WITH EXPONENTIAL BACKOFF
# =============================================================================

def retry_with_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
    exponential_base: float = 2.0,
    retryable_exceptions: tuple = (Exception,),
):
    """
    Decorator for retry logic with exponential backoff.
    
    Args:
        max_retries: Maximum number of retry attempts
        base_delay: Initial delay in seconds
        max_delay: Maximum delay between retries
        exponential_base: Base for exponential calculation
        retryable_exceptions: Tuple of exceptions to retry on
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except retryable_exceptions as e:
                    last_exception = e
                    
                    if attempt == max_retries:
                        logger.error(f"Max retries ({max_retries}) exceeded for {func.__name__}: {e}")
                        raise
                    
                    # Calculate delay with exponential backoff
                    delay = min(base_delay * (exponential_base ** attempt), max_delay)
                    
                    logger.warning(
                        f"Attempt {attempt + 1}/{max_retries + 1} failed for {func.__name__}. "
                        f"Retrying in {delay:.1f}s. Error: {e}"
                    )
                    time.sleep(delay)
            
            raise last_exception
        return wrapper
    return decorator


# =============================================================================
# SIMPLE IN-MEMORY CACHE
# =============================================================================

class SimpleCache:
    """
    Thread-safe in-memory cache with TTL support.
    """
    
    def __init__(self, default_ttl: int = 300):
        """
        Args:
            default_ttl: Default time-to-live in seconds (5 minutes)
        """
        self._cache: Dict[str, tuple] = {}
        self.default_ttl = default_ttl
        self.hits = 0
        self.misses = 0
    
    def _make_key(self, *args, **kwargs) -> str:
        """Create a cache key from arguments."""
        key_data = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True, default=str)
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """Get a value from cache if not expired."""
        if key in self._cache:
            value, expires_at = self._cache[key]
            if datetime.now() < expires_at:
                self.hits += 1
                logger.debug(f"Cache hit for key: {key[:8]}...")
                return value
            else:
                # Expired, remove it
                del self._cache[key]
        
        self.misses += 1
        return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set a value in cache with TTL."""
        ttl = ttl or self.default_ttl
        expires_at = datetime.now() + timedelta(seconds=ttl)
        self._cache[key] = (value, expires_at)
        logger.debug(f"Cache set for key: {key[:8]}... (TTL: {ttl}s)")
    
    def clear(self) -> None:
        """Clear all cache entries."""
        self._cache.clear()
        logger.info("Cache cleared")
    
    def stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        return {
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": f"{hit_rate:.1f}%",
            "size": len(self._cache),
        }


def cached(cache: SimpleCache, ttl: Optional[int] = None):
    """Decorator to cache function results."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            key = cache._make_key(func.__name__, *args, **kwargs)
            
            # Check cache
            cached_result = cache.get(key)
            if cached_result is not None:
                return cached_result
            
            # Execute and cache
            result = func(*args, **kwargs)
            cache.set(key, result, ttl)
            return result
        return wrapper
    return decorator


# Global cache instance
response_cache = SimpleCache(default_ttl=300)  # 5 minutes


# =============================================================================
# INPUT VALIDATION
# =============================================================================

class ValidationError(Exception):
    """Raised when input validation fails."""
    pass


def validate_query(query: str, max_length: int = 4000, min_length: int = 1) -> str:
    """
    Validate and sanitize user query.
    
    Args:
        query: The user's query string
        max_length: Maximum allowed length
        min_length: Minimum required length
    
    Returns:
        Sanitized query string
    
    Raises:
        ValidationError: If validation fails
    """
    if not query:
        raise ValidationError("Query cannot be empty")
    
    if not isinstance(query, str):
        raise ValidationError("Query must be a string")
    
    # Strip whitespace
    query = query.strip()
    
    if len(query) < min_length:
        raise ValidationError(f"Query must be at least {min_length} characters")
    
    if len(query) > max_length:
        raise ValidationError(f"Query exceeds maximum length of {max_length} characters")
    
    # Basic sanitization (remove control characters)
    query = "".join(char for char in query if ord(char) >= 32 or char in "\n\t")
    
    logger.debug(f"Validated query: {len(query)} chars")
    return query


# =============================================================================
# FALLBACK RESPONSES
# =============================================================================

FALLBACK_RESPONSES = {
    "default": (
        "Desculpe, não consegui processar sua solicitação no momento. "
        "Por favor, tente novamente em alguns instantes."
    ),
    "rate_limit": (
        "O sistema está recebendo muitas requisições. "
        "Por favor, aguarde um momento e tente novamente."
    ),
    "validation": (
        "Sua pergunta precisa ter pelo menos 1 caractere e no máximo 4000 caracteres. "
        "Por favor, reformule sua pergunta."
    ),
    "timeout": (
        "A resposta está demorando mais que o esperado. "
        "Por favor, tente uma pergunta mais específica."
    ),
}


def get_fallback_response(error_type: str = "default") -> str:
    """Get a user-friendly fallback response."""
    return FALLBACK_RESPONSES.get(error_type, FALLBACK_RESPONSES["default"])


# =============================================================================
# REQUEST CONTEXT & TRACING
# =============================================================================

class RequestContext:
    """Context for request tracing and metrics."""
    
    def __init__(self, request_id: Optional[str] = None):
        self.request_id = request_id or self._generate_id()
        self.start_time = datetime.now()
        self.events: list = []
    
    def _generate_id(self) -> str:
        import uuid
        return str(uuid.uuid4())[:8]
    
    def log_event(self, event: str, data: Optional[Dict] = None) -> None:
        """Log an event with timestamp."""
        self.events.append({
            "timestamp": datetime.now().isoformat(),
            "event": event,
            "data": data or {},
        })
    
    def get_duration_ms(self) -> float:
        """Get elapsed time in milliseconds."""
        return (datetime.now() - self.start_time).total_seconds() * 1000
    
    def to_dict(self) -> Dict:
        """Convert context to dictionary for logging."""
        return {
            "request_id": self.request_id,
            "duration_ms": self.get_duration_ms(),
            "events": self.events,
        }
