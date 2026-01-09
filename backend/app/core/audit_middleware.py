from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response as StarletteResponse
from sqlalchemy.orm import Session
import json
import time
from typing import Callable

from app.db.session import SessionLocal
from app.services.audit_service import AuditService
from app.schemas.audit import AuditActions, ResourceTypes
from app.core.security import decode_access_token


class AuditMiddleware(BaseHTTPMiddleware):
    """Middleware to automatically log API requests for audit trail."""
    
    def __init__(self, app, skip_paths: list = None):
        super().__init__(app)
        self.skip_paths = skip_paths or [
            "/docs", "/redoc", "/openapi.json", "/health",
            "/api/v1/audit/logs",  # Don't audit audit log requests
            "/api/v1/audit/search",
            "/api/v1/audit/content-changes"
        ]
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Skip certain paths
        if any(request.url.path.startswith(path) for path in self.skip_paths):
            return await call_next(request)
        
        # Skip GET requests for most endpoints (except sensitive ones)
        if request.method == "GET" and not self._should_audit_get_request(request.url.path):
            return await call_next(request)
        
        start_time = time.time()
        
        # Extract user info from JWT token
        user_id = None
        team_id = None
        
        try:
            auth_header = request.headers.get("Authorization")
            if auth_header and auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
                payload = decode_access_token(token)
                user_id = payload.get("sub")
                # We'll need to get team_id from user's memberships
        except Exception:
            pass  # Continue without user info for public endpoints
        
        # Process the request
        response = await call_next(request)
        
        # Log the action if it's a successful operation
        if response.status_code < 400:
            await self._log_request(request, response, user_id, team_id, time.time() - start_time)
        
        return response
    
    def _should_audit_get_request(self, path: str) -> bool:
        """Determine if GET requests should be audited for specific paths."""
        sensitive_get_paths = [
            "/api/v1/users",
            "/api/v1/teams",
            "/api/v1/assessments",
            "/api/v1/content"
        ]
        return any(path.startswith(sensitive_path) for sensitive_path in sensitive_get_paths)
    
    async def _log_request(self, request: Request, response: Response, user_id: str, team_id: str, duration: float):
        """Log the request to audit trail."""
        try:
            db = SessionLocal()
            audit_service = AuditService(db)
            
            # Determine action and resource type from URL and method
            action, resource_type, resource_id = self._parse_request_info(request)
            
            # Get client IP and user agent
            ip_address = request.client.host if request.client else None
            user_agent = request.headers.get("user-agent")
            
            # Prepare details
            details = {
                "method": request.method,
                "path": str(request.url.path),
                "status_code": response.status_code,
                "duration_ms": round(duration * 1000, 2)
            }
            
            # Add query parameters if present
            if request.url.query:
                details["query_params"] = str(request.url.query)
            
            await audit_service.log_action(
                action=action,
                resource_type=resource_type,
                user_id=user_id,
                team_id=team_id,
                resource_id=resource_id,
                details=details,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            db.close()
            
        except Exception as e:
            # Don't let audit logging break the main request
            print(f"Audit logging error: {e}")
    
    def _parse_request_info(self, request: Request) -> tuple[str, str, str]:
        """Parse request to determine action, resource type, and resource ID."""
        path = request.url.path
        method = request.method
        
        # Default values
        action = f"{method.lower()}_request"
        resource_type = "unknown"
        resource_id = None
        
        # Parse common API patterns
        if "/api/v1/auth/login" in path:
            return AuditActions.LOGIN, ResourceTypes.USER, None
        elif "/api/v1/auth/logout" in path:
            return AuditActions.LOGOUT, ResourceTypes.USER, None
        
        elif "/api/v1/users" in path:
            resource_type = ResourceTypes.USER
            if method == "POST":
                action = AuditActions.CREATE_USER
            elif method == "PUT" or method == "PATCH":
                action = AuditActions.UPDATE_USER
                resource_id = self._extract_resource_id(path, "users")
        
        elif "/api/v1/teams" in path:
            resource_type = ResourceTypes.TEAM
            if method == "POST":
                action = AuditActions.CREATE_TEAM
            elif method == "PUT" or method == "PATCH":
                action = AuditActions.UPDATE_TEAM
                resource_id = self._extract_resource_id(path, "teams")
        
        elif "/api/v1/content" in path:
            resource_type = ResourceTypes.LEARNING_MODULE
            if method == "POST":
                action = AuditActions.CREATE_MODULE
            elif method == "PUT" or method == "PATCH":
                action = AuditActions.UPDATE_MODULE
                resource_id = self._extract_resource_id(path, "content")
            elif "publish" in path:
                action = AuditActions.PUBLISH_MODULE
                resource_id = self._extract_resource_id(path, "content")
        
        elif "/api/v1/assessments" in path:
            resource_type = ResourceTypes.ASSESSMENT
            if method == "POST":
                action = AuditActions.CREATE_ASSESSMENT
            elif method == "PUT" or method == "PATCH":
                action = AuditActions.UPDATE_ASSESSMENT
                resource_id = self._extract_resource_id(path, "assessments")
        
        elif "/api/v1/attempts" in path:
            resource_type = ResourceTypes.ASSESSMENT_ATTEMPT
            if method == "POST":
                if "start" in path:
                    action = AuditActions.START_ASSESSMENT
                elif "submit" in path:
                    action = AuditActions.SUBMIT_ASSESSMENT
                resource_id = self._extract_resource_id(path, "attempts")
        
        return action, resource_type, resource_id
    
    def _extract_resource_id(self, path: str, resource_name: str) -> str:
        """Extract resource ID from URL path."""
        try:
            parts = path.split("/")
            if resource_name in parts:
                idx = parts.index(resource_name)
                if idx + 1 < len(parts):
                    return parts[idx + 1]
        except Exception:
            pass
        return None