"""
Security headers middleware and CORS configuration for enhanced security.
"""
from typing import Dict, List, Optional
from fastapi import Request, Response
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
import logging

logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Middleware to add security headers to all responses."""
    
    def __init__(self, app, csp_policy: Optional[str] = None):
        super().__init__(app)
        self.csp_policy = csp_policy or self._default_csp_policy()
    
    def _default_csp_policy(self) -> str:
        """Default Content Security Policy."""
        return (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdn.jsdelivr.net; "
            "font-src 'self' https://fonts.gstatic.com; "
            "img-src 'self' data: https:; "
            "connect-src 'self' https:; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "form-action 'self'"
        )
    
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # Add security headers
        security_headers = self._get_security_headers(request)
        
        for header_name, header_value in security_headers.items():
            response.headers[header_name] = header_value
        
        return response
    
    def _get_security_headers(self, request: Request) -> Dict[str, str]:
        """Get security headers based on request."""
        headers = {
            # Prevent MIME type sniffing
            "X-Content-Type-Options": "nosniff",
            
            # Enable XSS protection
            "X-XSS-Protection": "1; mode=block",
            
            # Prevent clickjacking
            "X-Frame-Options": "DENY",
            
            # Strict transport security (HTTPS only)
            "Strict-Transport-Security": "max-age=31536000; includeSubDomains; preload",
            
            # Content Security Policy
            "Content-Security-Policy": self.csp_policy,
            
            # Referrer policy
            "Referrer-Policy": "strict-origin-when-cross-origin",
            
            # Permissions policy (formerly Feature Policy)
            "Permissions-Policy": (
                "geolocation=(), "
                "microphone=(), "
                "camera=(), "
                "payment=(), "
                "usb=(), "
                "magnetometer=(), "
                "gyroscope=(), "
                "speaker=()"
            ),
            
            # Prevent caching of sensitive content
            "Cache-Control": "no-store, no-cache, must-revalidate, private",
            "Pragma": "no-cache",
            "Expires": "0",
        }
        
        # Add CSRF protection header for state-changing requests
        if request.method in ["POST", "PUT", "DELETE", "PATCH"]:
            headers["X-CSRF-Protection"] = "1"
        
        # Remove caching headers for static assets
        if request.url.path.startswith("/static/") or request.url.path.startswith("/assets/"):
            headers.pop("Cache-Control", None)
            headers.pop("Pragma", None)
            headers.pop("Expires", None)
            headers["Cache-Control"] = "public, max-age=31536000"
        
        return headers


class SecureCORSMiddleware:
    """Enhanced CORS middleware with security considerations."""
    
    def __init__(
        self,
        allowed_origins: List[str],
        allowed_methods: List[str] = None,
        allowed_headers: List[str] = None,
        allow_credentials: bool = True,
        max_age: int = 600  # 10 minutes
    ):
        self.allowed_origins = set(allowed_origins)
        self.allowed_methods = allowed_methods or ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
        self.allowed_headers = allowed_headers or [
            "Accept",
            "Accept-Language",
            "Content-Language",
            "Content-Type",
            "Authorization",
            "X-Requested-With",
            "X-CSRF-Token"
        ]
        self.allow_credentials = allow_credentials
        self.max_age = max_age
    
    def is_origin_allowed(self, origin: str) -> bool:
        """Check if origin is allowed."""
        if not origin:
            return False
        
        # Check exact matches
        if origin in self.allowed_origins:
            return True
        
        # Check wildcard patterns (be very careful with this in production)
        for allowed_origin in self.allowed_origins:
            if allowed_origin == "*":
                # Only allow * for non-credentialed requests
                return not self.allow_credentials
            
            if allowed_origin.startswith("*."):
                domain = allowed_origin[2:]
                if origin.endswith(f".{domain}") or origin == domain:
                    return True
        
        return False
    
    def get_cors_headers(self, request: Request) -> Dict[str, str]:
        """Get CORS headers for the request."""
        headers = {}
        
        origin = request.headers.get("origin")
        
        if origin and self.is_origin_allowed(origin):
            headers["Access-Control-Allow-Origin"] = origin
            
            if self.allow_credentials:
                headers["Access-Control-Allow-Credentials"] = "true"
            
            # Handle preflight requests
            if request.method == "OPTIONS":
                headers["Access-Control-Allow-Methods"] = ", ".join(self.allowed_methods)
                headers["Access-Control-Allow-Headers"] = ", ".join(self.allowed_headers)
                headers["Access-Control-Max-Age"] = str(self.max_age)
            
            # Expose headers that the client can access
            headers["Access-Control-Expose-Headers"] = "X-Total-Count, X-Rate-Limit-Remaining"
        
        return headers


def create_secure_cors_middleware(allowed_origins: List[str]) -> CORSMiddleware:
    """Create a secure CORS middleware with proper configuration."""
    
    # Validate origins
    validated_origins = []
    for origin in allowed_origins:
        if origin == "*":
            logger.warning("Using wildcard CORS origin - not recommended for production")
        validated_origins.append(origin)
    
    return CORSMiddleware(
        allow_origins=validated_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=[
            "Accept",
            "Accept-Language",
            "Content-Language",
            "Content-Type",
            "Authorization",
            "X-Requested-With",
            "X-CSRF-Token",
            "X-Session-Token"
        ],
        expose_headers=[
            "X-Total-Count",
            "X-Rate-Limit-Remaining",
            "X-Rate-Limit-Reset"
        ],
        max_age=600  # 10 minutes
    )


class CSRFProtection:
    """CSRF protection utilities."""
    
    def __init__(self, secret_key: str):
        self.secret_key = secret_key.encode()
    
    def generate_csrf_token(self, session_id: str) -> str:
        """Generate CSRF token for a session."""
        import hmac
        import hashlib
        import time
        
        timestamp = str(int(time.time()))
        data = f"{session_id}:{timestamp}"
        
        signature = hmac.new(
            self.secret_key,
            data.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return f"{data}:{signature}"
    
    def verify_csrf_token(self, token: str, session_id: str) -> bool:
        """Verify CSRF token."""
        import hmac
        import hashlib
        import time
        
        try:
            parts = token.split(":")
            if len(parts) != 3:
                return False
            
            token_session_id, timestamp, signature = parts
            
            # Verify session ID matches
            if token_session_id != session_id:
                return False
            
            # Verify token is not too old (1 hour max)
            token_time = int(timestamp)
            if time.time() - token_time > 3600:
                return False
            
            # Verify signature
            data = f"{token_session_id}:{timestamp}"
            expected_signature = hmac.new(
                self.secret_key,
                data.encode(),
                hashlib.sha256
            ).hexdigest()
            
            return hmac.compare_digest(signature, expected_signature)
            
        except (ValueError, TypeError):
            return False


def get_client_ip(request: Request) -> str:
    """Get the real client IP address, considering proxy headers."""
    # Check for forwarded headers (common in reverse proxy setups)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # Take the first IP in the chain (original client)
        return forwarded_for.split(",")[0].strip()
    
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip.strip()
    
    # Fallback to direct connection IP
    return request.client.host if request.client else "unknown"


def is_safe_redirect_url(url: str, allowed_hosts: List[str]) -> bool:
    """Check if a redirect URL is safe (prevents open redirect attacks)."""
    if not url:
        return False
    
    # Relative URLs are generally safe
    if url.startswith("/") and not url.startswith("//"):
        return True
    
    # Check absolute URLs against allowed hosts
    try:
        from urllib.parse import urlparse
        parsed = urlparse(url)
        
        # Must use HTTPS for external redirects
        if parsed.scheme not in ["https"]:
            return False
        
        # Check if host is in allowed list
        return parsed.netloc in allowed_hosts
        
    except Exception:
        return False


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent directory traversal attacks."""
    import re
    import os
    
    if not filename:
        return "unnamed_file"
    
    # Remove directory separators and special characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    filename = re.sub(r'\.\.+', '.', filename)  # Remove multiple dots
    filename = filename.strip('. ')  # Remove leading/trailing dots and spaces
    
    # Ensure filename is not empty after sanitization
    if not filename:
        return "unnamed_file"
    
    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:250] + ext
    
    return filename