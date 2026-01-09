"""
Comprehensive error handling middleware and exception handlers for the LMS.
Implements requirements 4.4 and 3.5 for resilient error handling.
"""

import logging
import traceback
import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from pydantic import ValidationError

logger = logging.getLogger(__name__)


class LMSException(Exception):
    """Base exception class for LMS-specific errors"""
    
    def __init__(
        self,
        message: str,
        error_code: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


class BusinessLogicError(LMSException):
    """Exception for business logic violations"""
    
    def __init__(self, message: str, error_code: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details
        )


class ResourceNotFoundError(LMSException):
    """Exception for resource not found errors"""
    
    def __init__(self, resource_type: str, resource_id: str):
        super().__init__(
            message=f"{resource_type} with ID {resource_id} not found",
            error_code="RESOURCE_NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND,
            details={"resource_type": resource_type, "resource_id": resource_id}
        )


class AuthorizationError(LMSException):
    """Exception for authorization failures"""
    
    def __init__(self, message: str = "Insufficient permissions", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code="AUTHORIZATION_ERROR",
            status_code=status.HTTP_403_FORBIDDEN,
            details=details
        )


class TimeTrackingError(LMSException):
    """Exception for time tracking related errors"""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code="TIME_TRACKING_ERROR",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details
        )


class AssessmentError(LMSException):
    """Exception for assessment-related errors"""
    
    def __init__(self, message: str, error_code: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            error_code=error_code,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details
        )


def create_error_response(
    error_code: str,
    message: str,
    status_code: int,
    details: Optional[Dict[str, Any]] = None,
    correlation_id: Optional[str] = None
) -> JSONResponse:
    """Create standardized error response"""
    
    if not correlation_id:
        correlation_id = str(uuid.uuid4())
    
    error_response = {
        "error_code": error_code,
        "message": message,
        "correlation_id": correlation_id,
        "timestamp": datetime.utcnow().isoformat(),
    }
    
    if details:
        error_response["details"] = details
    
    return JSONResponse(
        status_code=status_code,
        content=error_response
    )


async def lms_exception_handler(request: Request, exc: LMSException) -> JSONResponse:
    """Handler for custom LMS exceptions"""
    
    correlation_id = str(uuid.uuid4())
    
    logger.error(
        f"LMS Exception: {exc.error_code} - {exc.message}",
        extra={
            "correlation_id": correlation_id,
            "error_code": exc.error_code,
            "status_code": exc.status_code,
            "details": exc.details,
            "path": request.url.path,
            "method": request.method
        }
    )
    
    return create_error_response(
        error_code=exc.error_code,
        message=exc.message,
        status_code=exc.status_code,
        details=exc.details,
        correlation_id=correlation_id
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handler for FastAPI HTTP exceptions"""
    
    correlation_id = str(uuid.uuid4())
    
    # Map common HTTP status codes to error codes
    error_code_map = {
        401: "AUTHENTICATION_ERROR",
        403: "AUTHORIZATION_ERROR",
        404: "RESOURCE_NOT_FOUND",
        422: "VALIDATION_ERROR",
        429: "RATE_LIMIT_EXCEEDED",
        500: "INTERNAL_SERVER_ERROR"
    }
    
    error_code = error_code_map.get(exc.status_code, "HTTP_ERROR")
    
    logger.error(
        f"HTTP Exception: {error_code} - {exc.detail}",
        extra={
            "correlation_id": correlation_id,
            "status_code": exc.status_code,
            "path": request.url.path,
            "method": request.method
        }
    )
    
    return create_error_response(
        error_code=error_code,
        message=str(exc.detail),
        status_code=exc.status_code,
        correlation_id=correlation_id
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handler for request validation errors"""
    
    correlation_id = str(uuid.uuid4())
    
    # Format validation errors for better client understanding
    formatted_errors = []
    for error in exc.errors():
        formatted_errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    logger.warning(
        f"Validation Error: {len(formatted_errors)} field errors",
        extra={
            "correlation_id": correlation_id,
            "errors": formatted_errors,
            "path": request.url.path,
            "method": request.method
        }
    )
    
    return create_error_response(
        error_code="VALIDATION_ERROR",
        message="Request validation failed",
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        details={"field_errors": formatted_errors},
        correlation_id=correlation_id
    )


async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError) -> JSONResponse:
    """Handler for SQLAlchemy database errors"""
    
    correlation_id = str(uuid.uuid4())
    
    # Handle specific SQLAlchemy errors
    if isinstance(exc, IntegrityError):
        error_code = "DATA_INTEGRITY_ERROR"
        message = "Data integrity constraint violation"
        status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
        
        # Extract constraint information if available
        details = {}
        if hasattr(exc, 'orig') and exc.orig:
            details["constraint_info"] = str(exc.orig)
    else:
        error_code = "DATABASE_ERROR"
        message = "Database operation failed"
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        details = {}
    
    logger.error(
        f"Database Error: {error_code} - {str(exc)}",
        extra={
            "correlation_id": correlation_id,
            "error_type": type(exc).__name__,
            "path": request.url.path,
            "method": request.method
        }
    )
    
    return create_error_response(
        error_code=error_code,
        message=message,
        status_code=status_code,
        details=details,
        correlation_id=correlation_id
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handler for unexpected exceptions"""
    
    correlation_id = str(uuid.uuid4())
    
    logger.error(
        f"Unexpected Error: {type(exc).__name__} - {str(exc)}",
        extra={
            "correlation_id": correlation_id,
            "traceback": traceback.format_exc(),
            "path": request.url.path,
            "method": request.method
        }
    )
    
    # Don't expose internal error details in production
    return create_error_response(
        error_code="INTERNAL_SERVER_ERROR",
        message="An unexpected error occurred",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        correlation_id=correlation_id
    )


class HealthCheckError(Exception):
    """Exception for health check failures"""
    pass


async def health_check_handler() -> Dict[str, Any]:
    """Comprehensive health check for system monitoring"""
    
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {}
    }
    
    try:
        # Database connectivity check
        from app.db.session import SessionLocal
        db = SessionLocal()
        try:
            db.execute("SELECT 1")
            health_status["checks"]["database"] = {"status": "healthy"}
        except Exception as e:
            health_status["checks"]["database"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["status"] = "degraded"
        finally:
            db.close()
        
        # Add more health checks as needed
        # - Redis connectivity (if using Redis for caching)
        # - External service dependencies
        # - Disk space checks
        # - Memory usage checks
        
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["error"] = str(e)
    
    return health_status