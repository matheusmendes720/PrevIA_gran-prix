"""
Timeout and Retry Utilities for Robust Script Execution
"""

import time
import logging
import functools
from typing import Callable, Any, Optional, Tuple
from contextlib import contextmanager
import signal
import threading

logger = logging.getLogger(__name__)


class TimeoutError(Exception):
    """Custom timeout error"""
    pass


@contextmanager
def timeout_context(seconds: int, operation_name: str = "Operation"):
    """
    Context manager for timeout handling
    
    Args:
        seconds: Timeout in seconds
        operation_name: Name of operation for logging
    """
    def timeout_handler(signum, frame):
        raise TimeoutError(f"{operation_name} timed out after {seconds} seconds")
    
    # Set up signal handler (Unix only)
    if hasattr(signal, 'SIGALRM'):
        old_handler = signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(seconds)
        try:
            yield
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old_handler)
    else:
        # Windows fallback - use threading
        timer = threading.Timer(seconds, lambda: None)
        timer.start()
        try:
            yield
        finally:
            timer.cancel()


def with_timeout(timeout_seconds: int, default_return=None, operation_name: str = "Operation"):
    """
    Decorator to add timeout to functions
    
    Args:
        timeout_seconds: Timeout in seconds
        default_return: Value to return if timeout occurs
        operation_name: Name of operation for logging
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                if hasattr(signal, 'SIGALRM'):
                    # Unix: Use signal-based timeout
                    def timeout_handler(signum, frame):
                        raise TimeoutError(f"{operation_name} timed out after {timeout_seconds} seconds")
                    
                    old_handler = signal.signal(signal.SIGALRM, timeout_handler)
                    signal.alarm(timeout_seconds)
                    try:
                        result = func(*args, **kwargs)
                        return result
                    finally:
                        signal.alarm(0)
                        signal.signal(signal.SIGALRM, old_handler)
                else:
                    # Windows: Use threading-based timeout
                    result_container = [None]
                    exception_container = [None]
                    
                    def target():
                        try:
                            result_container[0] = func(*args, **kwargs)
                        except Exception as e:
                            exception_container[0] = e
                    
                    thread = threading.Thread(target=target)
                    thread.daemon = True
                    thread.start()
                    thread.join(timeout=timeout_seconds)
                    
                    if thread.is_alive():
                        logger.warning(f"{operation_name} timed out after {timeout_seconds}s - returning default")
                        return default_return
                    
                    if exception_container[0]:
                        raise exception_container[0]
                    
                    return result_container[0]
                    
            except TimeoutError as e:
                elapsed = time.time() - start_time
                logger.warning(f"{operation_name} timed out after {elapsed:.1f}s - returning default")
                return default_return
            except Exception as e:
                elapsed = time.time() - start_time
                logger.error(f"{operation_name} failed after {elapsed:.1f}s: {str(e)}")
                raise
            finally:
                elapsed = time.time() - start_time
                if elapsed > timeout_seconds * 0.8:
                    logger.warning(f"{operation_name} took {elapsed:.1f}s (close to timeout of {timeout_seconds}s)")
        
        return wrapper
    return decorator


def retry_with_backoff(max_retries: int = 3, 
                       initial_delay: float = 1.0,
                       max_delay: float = 60.0,
                       exponential_base: float = 2.0,
                       operation_name: str = "Operation"):
    """
    Decorator to retry function with exponential backoff
    
    Args:
        max_retries: Maximum number of retries
        initial_delay: Initial delay in seconds
        max_delay: Maximum delay in seconds
        exponential_base: Base for exponential backoff
        operation_name: Name of operation for logging
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    if attempt > 0:
                        logger.info(f"{operation_name} - Retry attempt {attempt}/{max_retries} after {delay:.1f}s delay")
                        time.sleep(delay)
                        delay = min(delay * exponential_base, max_delay)
                    
                    return func(*args, **kwargs)
                    
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries:
                        logger.warning(f"{operation_name} failed (attempt {attempt + 1}/{max_retries + 1}): {str(e)}")
                    else:
                        logger.error(f"{operation_name} failed after {max_retries + 1} attempts: {str(e)}")
            
            # All retries exhausted
            raise last_exception
        
        return wrapper
    return decorator


@contextmanager
def timed_operation(operation_name: str, log_level: int = logging.INFO):
    """
    Context manager to time an operation
    
    Args:
        operation_name: Name of operation
        log_level: Logging level
    """
    start_time = time.time()
    logger.log(log_level, f"Starting: {operation_name}")
    
    try:
        yield
        elapsed = time.time() - start_time
        logger.log(log_level, f"✓ Completed: {operation_name} in {elapsed:.2f}s")
    except Exception as e:
        elapsed = time.time() - start_time
        logger.error(f"✗ Failed: {operation_name} after {elapsed:.2f}s - {str(e)}")
        raise


def safe_execute(func: Callable, 
                 default_return=None,
                 operation_name: str = "Operation",
                 timeout: Optional[int] = None,
                 max_retries: int = 0) -> Tuple[Any, bool]:
    """
    Safely execute a function with timeout and retry logic
    
    Args:
        func: Function to execute
        default_return: Value to return if execution fails
        operation_name: Name of operation
        timeout: Optional timeout in seconds
        max_retries: Maximum retries
        
    Returns:
        Tuple of (result, success_flag)
    """
    @retry_with_backoff(max_retries=max_retries, operation_name=operation_name)
    @with_timeout(timeout or 3600, default_return=default_return, operation_name=operation_name)
    def _execute():
        return func()
    
    try:
        result = _execute()
        return result, True
    except Exception as e:
        logger.error(f"{operation_name} failed: {str(e)}")
        return default_return, False

