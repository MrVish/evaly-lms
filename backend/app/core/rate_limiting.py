"""
Rate limiting middleware and utilities for API protection.
"""
import time
import asyncio
from typing import Dict, Optional, Tuple
from collections import defaultdict, deque
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """In-memory rate limiter using sliding window algorithm."""
    
    def __init__(self):
        # Store request timestamps for each client
        self._requests: Dict[str, deque] = defaultdict(deque)
        # Store blocked clients with their unblock time
        self._blocked: Dict[str, float] = {}
        # Lock for thread safety
        self._lock = asyncio.Lock()
    
    async def is_allowed(
        self, 
        client_id: str, 
        max_requests: int, 
        window_seconds: int,
        block_duration: int = 300  # 5 minutes default block
    ) -> Tuple[bool, Optional[int]]:
        """
        Check if request is allowed for the client.
        
        Returns:
            Tuple of (is_allowed, retry_after_seconds)
        """
        async with self._lock:
            current_time = time.time()
            
            # Check if client is currently blocked
            if client_id in self._blocked:
                if current_time < self._blocked[client_id]:
                    retry_after = int(self._blocked[client_id] - current_time)
                    return False, retry_after
                else:
                    # Unblock the client
                    del self._blocked[client_id]
            
            # Clean old requests outside the window
            client_requests = self._requests[client_id]
            cutoff_time = current_time - window_seconds
            
            while client_requests and client_requests[0] < cutoff_time:
                client_requests.popleft()
            
            # Check if limit is exceeded
            if len(client_requests) >= max_requests:
                # Block the client
                self._blocked[client_id] = current_time + block_duration
                logger.warning(f"Rate limit exceeded for client {client_id}. Blocked for {block_duration} seconds.")
                return False, block_duration
            
            # Add current request
            client_requests.append(current_time)
            return True, None
    
    async def cleanup_old_entries(self):
        """Clean up old entries to prevent memory leaks."""
        async with self._lock:
            current_time = time.time()
            
            # Clean up old request records (older than 1 hour)
            cutoff_time = current_time - 3600
            clients_to_remove = []
            
            for client_id, requests in self._requests.items():
                while requests and requests[0] < cutoff_time:
                    requests.popleft()
                
                if not requests:
                    clients_to_remove.append(client_id)
            
            for client_id in clients_to_remove:
                del self._requests[client_id]
            
            # Clean up expired blocks
            expired_blocks = [
                client_id for client_id, unblock_time in self._blocked.items()
                if current_time >= unblock_time
            ]
            
            for client_id in expired_blocks:
                del self._blocked[client_id]


# Global rate limiter instance
rate_limiter = RateLimiter()


def get_client_id(request: Request) -> str:
    """Extract client identifier from request."""
    # Try to get real IP from headers (for reverse proxy setups)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # Take the first IP in the chain
        client_ip = forwarded_for.split(",")[0].strip()
    else:
        client_ip = request.client.host if request.client else "unknown"
    
    # Include user agent for better identification
    user_agent = request.headers.get("User-Agent", "")[:100]  # Limit length
    
    return f"{client_ip}:{hash(user_agent) % 10000}"


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware for FastAPI."""
    
    def __init__(self, app, default_requests: int = 200, default_window: int = 60):
        super().__init__(app)
        self.default_requests = default_requests
        self.default_window = default_window
        
        # Different limits for different endpoint types - More lenient limits
        self.endpoint_limits = {
            # Authentication endpoints - more reasonable limits
            "/api/v1/auth/login": (10, 60, 300),  # 10 requests per minute, 5min block
            "/api/v1/auth/register": (5, 300, 900),  # 5 requests per 5 minutes, 15min block
            "/api/v1/auth/change-password": (5, 300, 600),  # 5 requests per 5 minutes, 10min block
            
            # Assessment endpoints - prevent cheating but more lenient
            "/api/v1/assessments/*/start": (20, 300, 300),  # 20 attempts per 5 minutes, 5min block
            "/api/v1/attempts/*/submit": (3, 30, 180),  # 3 submissions per 30 seconds, 3min block
            
            # Content creation - higher limits for development
            "/api/v1/content": (50, 60, 180),  # 50 requests per minute, 3min block
            "/api/v1/assessments": (50, 60, 180),  # 50 requests per minute, 3min block
            
            # Analytics and reporting - much higher limits
            "/api/v1/analytics": (100, 60, 180),  # 100 requests per minute, 3min block
            "/api/v1/audit": (80, 60, 180),  # 80 requests per minute, 3min block
            
            # File upload endpoints - special handling
            "/api/v1/content/*/upload": (10, 60, 300),  # 10 uploads per minute, 5min block
        }
    
    async def dispatch(self, request: Request, call_next):
        # Skip rate limiting for health checks
        if request.url.path in ["/health", "/health/simple", "/"]:
            return await call_next(request)
        
        # Skip rate limiting in development mode (check for localhost or development headers)
        if self._is_development_request(request):
            return await call_next(request)
        
        client_id = get_client_id(request)
        path = request.url.path
        method = request.method
        
        # Determine rate limit for this endpoint
        max_requests, window_seconds, block_duration = self._get_limits_for_path(path, method)
        
        # Check rate limit
        is_allowed, retry_after = await rate_limiter.is_allowed(
            client_id, max_requests, window_seconds, block_duration
        )
        
        if not is_allowed:
            logger.warning(f"Rate limit exceeded for {client_id} on {method} {path}")
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": "Rate limit exceeded",
                    "message": "Too many requests. Please try again later.",
                    "retry_after": retry_after
                },
                headers={"Retry-After": str(retry_after)} if retry_after else {}
            )
        
        return await call_next(request)
    
    def _is_development_request(self, request: Request) -> bool:
        """Check if request is from development environment."""
        # Check for localhost/127.0.0.1
        host = request.client.host if request.client else ""
        if host in ["127.0.0.1", "localhost", "::1"]:
            return True
        
        # Check for development header
        if request.headers.get("X-Development-Mode") == "true":
            return True
        
        # Check for specific development user agent patterns
        user_agent = request.headers.get("User-Agent", "").lower()
        dev_patterns = ["postman", "insomnia", "curl", "httpie", "development"]
        if any(pattern in user_agent for pattern in dev_patterns):
            return True
        
        return False
    
    def _get_limits_for_path(self, path: str, method: str) -> Tuple[int, int, int]:
        """Get rate limits for a specific path and method."""
        # Check for exact matches first
        if path in self.endpoint_limits:
            return self.endpoint_limits[path]
        
        # Check for pattern matches
        for pattern, limits in self.endpoint_limits.items():
            if "*" in pattern:
                # Simple wildcard matching
                pattern_parts = pattern.split("*")
                if len(pattern_parts) == 2:
                    prefix, suffix = pattern_parts
                    if path.startswith(prefix) and path.endswith(suffix):
                        return limits
        
        # Apply stricter limits for POST/PUT/DELETE operations
        if method in ["POST", "PUT", "DELETE"]:
            return (self.default_requests // 2, self.default_window, 300)
        
        # Default limits for GET requests
        return (self.default_requests, self.default_window, 300)


async def cleanup_rate_limiter():
    """Background task to clean up rate limiter memory."""
    while True:
        try:
            await rate_limiter.cleanup_old_entries()
            await asyncio.sleep(300)  # Clean up every 5 minutes
        except Exception as e:
            logger.error(f"Error in rate limiter cleanup: {e}")
            await asyncio.sleep(60)  # Retry after 1 minute on error


def create_endpoint_rate_limit(max_requests: int, window_seconds: int, block_duration: int = 300):
    """Decorator to create custom rate limits for specific endpoints."""
    def decorator(func):
        async def wrapper(request: Request, *args, **kwargs):
            client_id = get_client_id(request)
            
            is_allowed, retry_after = await rate_limiter.is_allowed(
                client_id, max_requests, window_seconds, block_duration
            )
            
            if not is_allowed:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail={
                        "error": "Rate limit exceeded",
                        "message": "Too many requests. Please try again later.",
                        "retry_after": retry_after
                    },
                    headers={"Retry-After": str(retry_after)} if retry_after else {}
                )
            
            return await func(request, *args, **kwargs)
        
        return wrapper
    return decorator