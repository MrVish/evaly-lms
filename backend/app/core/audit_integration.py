from typing import Optional, Dict, Any, Callable
from functools import wraps
from sqlalchemy.orm import Session
from fastapi import Request
import inspect
import asyncio

from app.services.audit_service import AuditService
from app.schemas.audit import AuditActions, ResourceTypes
from app.models.user import User


class AuditLogger:
    """Helper class for integrating audit logging into existing services."""
    
    def __init__(self, db: Session):
        self.db = db
        self.audit_service = AuditService(db)
    
    def log_content_action(
        self,
        action: str,
        module_id: str,
        user: User,
        details: Optional[Dict[str, Any]] = None,
        field_changes: Optional[Dict[str, Any]] = None,
        version_created: Optional[str] = None
    ):
        """Log content-related actions with both audit log and content change log."""
        try:
            # Log general audit entry
            asyncio.create_task(self.audit_service.log_action(
                action=action,
                resource_type=ResourceTypes.LEARNING_MODULE,
                user_id=user.id,
                team_id=self._get_user_team_id(user),
                resource_id=module_id,
                details=details
            ))
            
            # Log content change if it's a content modification
            if action in [AuditActions.CREATE_MODULE, AuditActions.UPDATE_MODULE, 
                         AuditActions.PUBLISH_MODULE, AuditActions.ARCHIVE_MODULE]:
                asyncio.create_task(self.audit_service.log_content_change(
                    module_id=module_id,
                    user_id=user.id,
                    change_type=self._get_change_type_from_action(action),
                    field_changes=field_changes,
                    version_created=version_created
                ))
        except Exception as e:
            # Don't let audit logging break the main functionality
            print(f"Audit logging failed: {e}")
    
    def log_assessment_action(
        self,
        action: str,
        assessment_id: str,
        user: User,
        details: Optional[Dict[str, Any]] = None
    ):
        """Log assessment-related actions."""
        try:
            asyncio.create_task(self.audit_service.log_action(
                action=action,
                resource_type=ResourceTypes.ASSESSMENT,
                user_id=user.id,
                team_id=self._get_user_team_id(user),
                resource_id=assessment_id,
                details=details
            ))
        except Exception as e:
            print(f"Audit logging failed: {e}")
    
    def log_user_action(
        self,
        action: str,
        target_user_id: Optional[str] = None,
        user: Optional[User] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        """Log user-related actions."""
        try:
            asyncio.create_task(self.audit_service.log_action(
                action=action,
                resource_type=ResourceTypes.USER,
                user_id=user.id if user else None,
                team_id=self._get_user_team_id(user) if user else None,
                resource_id=target_user_id,
                details=details
            ))
        except Exception as e:
            print(f"Audit logging failed: {e}")
    
    def log_team_action(
        self,
        action: str,
        team_id: str,
        user: User,
        details: Optional[Dict[str, Any]] = None
    ):
        """Log team-related actions."""
        try:
            asyncio.create_task(self.audit_service.log_action(
                action=action,
                resource_type=ResourceTypes.TEAM,
                user_id=user.id,
                team_id=team_id,
                resource_id=team_id,
                details=details
            ))
        except Exception as e:
            print(f"Audit logging failed: {e}")
    
    def log_learning_action(
        self,
        action: str,
        resource_type: str,
        resource_id: str,
        user: User,
        details: Optional[Dict[str, Any]] = None
    ):
        """Log learning-related actions (sessions, attempts, etc.)."""
        try:
            asyncio.create_task(self.audit_service.log_action(
                action=action,
                resource_type=resource_type,
                user_id=user.id,
                team_id=self._get_user_team_id(user),
                resource_id=resource_id,
                details=details
            ))
        except Exception as e:
            print(f"Audit logging failed: {e}")
    
    def _get_user_team_id(self, user: User) -> Optional[str]:
        """Get the primary team ID for a user (first team membership)."""
        if user and user.team_memberships:
            return user.team_memberships[0].team_id
        return None
    
    def _get_change_type_from_action(self, action: str) -> str:
        """Convert audit action to content change type."""
        action_to_change_type = {
            AuditActions.CREATE_MODULE: "create",
            AuditActions.UPDATE_MODULE: "update",
            AuditActions.PUBLISH_MODULE: "publish",
            AuditActions.ARCHIVE_MODULE: "archive",
            AuditActions.DELETE_MODULE: "delete"
        }
        return action_to_change_type.get(action, "update")


def audit_action(action: str, resource_type: str = None, extract_resource_id: Callable = None):
    """Decorator to automatically log actions in service methods."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Execute the original function
            result = await func(*args, **kwargs) if inspect.iscoroutinefunction(func) else func(*args, **kwargs)
            
            # Try to extract audit information from function arguments
            try:
                # Look for common parameter patterns
                user = None
                resource_id = None
                db = None
                
                # Check args for common patterns
                for arg in args:
                    if isinstance(arg, User):
                        user = arg
                    elif isinstance(arg, Session):
                        db = arg
                
                # Check kwargs
                if 'user' in kwargs:
                    user = kwargs['user']
                if 'db' in kwargs:
                    db = kwargs['db']
                
                # Extract resource ID
                if extract_resource_id:
                    resource_id = extract_resource_id(*args, **kwargs)
                elif 'module_id' in kwargs:
                    resource_id = kwargs['module_id']
                elif 'assessment_id' in kwargs:
                    resource_id = kwargs['assessment_id']
                elif 'user_id' in kwargs:
                    resource_id = kwargs['user_id']
                
                # Log the action if we have the necessary information
                if db and user:
                    audit_logger = AuditLogger(db)
                    await audit_logger.audit_service.log_action(
                        action=action,
                        resource_type=resource_type or ResourceTypes.SYSTEM,
                        user_id=user.id,
                        team_id=audit_logger._get_user_team_id(user),
                        resource_id=resource_id
                    )
            
            except Exception as e:
                # Don't let audit logging break the main functionality
                print(f"Audit logging failed: {e}")
            
            return result
        
        return wrapper
    return decorator