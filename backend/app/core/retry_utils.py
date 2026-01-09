"""
Retry utilities for resilient operations, particularly for time tracking and submissions.
Implements requirement 4.4 for retry logic.
"""

import asyncio
import logging
import random
from typing import Callable, Any, Optional, Type, Tuple, List
from functools import wraps
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class RetryConfig:
    """Configuration for retry behavior"""
    
    def __init__(
        self,
        max_attempts: int = 3,
        base_delay: float = 1.0,
        max_delay: float = 60.0,
        exponential_base: float = 2.0,
        jitter: bool = True,
        retryable_exceptions: Optional[Tuple[Type[Exception], ...]] = None
    ):
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential_base = exponential_base
        self.jitter = jitter
        self.retryable_exceptions = retryable_exceptions or (Exception,)


class RetryExhaustedError(Exception):
    """Raised when all retry attempts have been exhausted"""
    
    def __init__(self, attempts: int, last_exception: Exception):
        self.attempts = attempts
        self.last_exception = last_exception
        super().__init__(f"Retry exhausted after {attempts} attempts. Last error: {last_exception}")


def calculate_delay(attempt: int, config: RetryConfig) -> float:
    """Calculate delay for exponential backoff with optional jitter"""
    
    delay = config.base_delay * (config.exponential_base ** (attempt - 1))
    delay = min(delay, config.max_delay)
    
    if config.jitter:
        # Add random jitter to prevent thundering herd
        jitter_range = delay * 0.1
        delay += random.uniform(-jitter_range, jitter_range)
    
    return max(0, delay)


async def retry_async(
    func: Callable,
    config: RetryConfig,
    *args,
    **kwargs
) -> Any:
    """
    Retry an async function with exponential backoff.
    
    Args:
        func: The async function to retry
        config: Retry configuration
        *args, **kwargs: Arguments to pass to the function
    
    Returns:
        The result of the successful function call
    
    Raises:
        RetryExhaustedError: When all retry attempts are exhausted
    """
    
    last_exception = None
    
    for attempt in range(1, config.max_attempts + 1):
        try:
            logger.debug(f"Attempting {func.__name__} (attempt {attempt}/{config.max_attempts})")
            result = await func(*args, **kwargs)
            
            if attempt > 1:
                logger.info(f"Successfully executed {func.__name__} after {attempt} attempts")
            
            return result
            
        except config.retryable_exceptions as e:
            last_exception = e
            
            if attempt == config.max_attempts:
                logger.error(
                    f"All retry attempts exhausted for {func.__name__}",
                    extra={
                        "attempts": attempt,
                        "last_error": str(e),
                        "function": func.__name__
                    }
                )
                break
            
            delay = calculate_delay(attempt, config)
            logger.warning(
                f"Attempt {attempt} failed for {func.__name__}: {str(e)}. "
                f"Retrying in {delay:.2f} seconds",
                extra={
                    "attempt": attempt,
                    "max_attempts": config.max_attempts,
                    "delay": delay,
                    "error": str(e)
                }
            )
            
            await asyncio.sleep(delay)
        
        except Exception as e:
            # Non-retryable exception
            logger.error(
                f"Non-retryable exception in {func.__name__}: {str(e)}",
                extra={"error": str(e), "function": func.__name__}
            )
            raise
    
    raise RetryExhaustedError(config.max_attempts, last_exception)


def retry_sync(
    func: Callable,
    config: RetryConfig,
    *args,
    **kwargs
) -> Any:
    """
    Retry a synchronous function with exponential backoff.
    
    Args:
        func: The function to retry
        config: Retry configuration
        *args, **kwargs: Arguments to pass to the function
    
    Returns:
        The result of the successful function call
    
    Raises:
        RetryExhaustedError: When all retry attempts are exhausted
    """
    
    import time
    
    last_exception = None
    
    for attempt in range(1, config.max_attempts + 1):
        try:
            logger.debug(f"Attempting {func.__name__} (attempt {attempt}/{config.max_attempts})")
            result = func(*args, **kwargs)
            
            if attempt > 1:
                logger.info(f"Successfully executed {func.__name__} after {attempt} attempts")
            
            return result
            
        except config.retryable_exceptions as e:
            last_exception = e
            
            if attempt == config.max_attempts:
                logger.error(
                    f"All retry attempts exhausted for {func.__name__}",
                    extra={
                        "attempts": attempt,
                        "last_error": str(e),
                        "function": func.__name__
                    }
                )
                break
            
            delay = calculate_delay(attempt, config)
            logger.warning(
                f"Attempt {attempt} failed for {func.__name__}: {str(e)}. "
                f"Retrying in {delay:.2f} seconds",
                extra={
                    "attempt": attempt,
                    "max_attempts": config.max_attempts,
                    "delay": delay,
                    "error": str(e)
                }
            )
            
            time.sleep(delay)
        
        except Exception as e:
            # Non-retryable exception
            logger.error(
                f"Non-retryable exception in {func.__name__}: {str(e)}",
                extra={"error": str(e), "function": func.__name__}
            )
            raise
    
    raise RetryExhaustedError(config.max_attempts, last_exception)


def with_retry(config: Optional[RetryConfig] = None):
    """
    Decorator for adding retry logic to async functions.
    
    Args:
        config: Retry configuration. If None, uses default config.
    """
    
    if config is None:
        config = RetryConfig()
    
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            return await retry_async(func, config, *args, **kwargs)
        return wrapper
    
    return decorator


def with_retry_sync(config: Optional[RetryConfig] = None):
    """
    Decorator for adding retry logic to synchronous functions.
    
    Args:
        config: Retry configuration. If None, uses default config.
    """
    
    if config is None:
        config = RetryConfig()
    
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            return retry_sync(func, config, *args, **kwargs)
        return wrapper
    
    return decorator


# Predefined retry configurations for common scenarios

TIME_TRACKING_RETRY_CONFIG = RetryConfig(
    max_attempts=5,
    base_delay=0.5,
    max_delay=10.0,
    exponential_base=1.5,
    jitter=True,
    retryable_exceptions=(ConnectionError, TimeoutError, OSError)
)

ASSESSMENT_SUBMISSION_RETRY_CONFIG = RetryConfig(
    max_attempts=3,
    base_delay=1.0,
    max_delay=30.0,
    exponential_base=2.0,
    jitter=True,
    retryable_exceptions=(ConnectionError, TimeoutError)
)

DATABASE_RETRY_CONFIG = RetryConfig(
    max_attempts=3,
    base_delay=0.1,
    max_delay=5.0,
    exponential_base=2.0,
    jitter=True,
    retryable_exceptions=(ConnectionError, OSError)
)


class CircuitBreaker:
    """
    Circuit breaker pattern implementation for preventing cascading failures.
    """
    
    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: float = 60.0,
        expected_exception: Type[Exception] = Exception
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception
        
        self.failure_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    def __call__(self, func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            if self.state == "OPEN":
                if self._should_attempt_reset():
                    self.state = "HALF_OPEN"
                else:
                    raise Exception("Circuit breaker is OPEN")
            
            try:
                result = await func(*args, **kwargs)
                self._on_success()
                return result
            
            except self.expected_exception as e:
                self._on_failure()
                raise
        
        return wrapper
    
    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset"""
        if self.last_failure_time is None:
            return True
        
        return (datetime.utcnow() - self.last_failure_time).total_seconds() > self.recovery_timeout
    
    def _on_success(self):
        """Handle successful execution"""
        self.failure_count = 0
        self.state = "CLOSED"
    
    def _on_failure(self):
        """Handle failed execution"""
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
            logger.warning(
                f"Circuit breaker opened after {self.failure_count} failures",
                extra={
                    "failure_count": self.failure_count,
                    "threshold": self.failure_threshold
                }
            )