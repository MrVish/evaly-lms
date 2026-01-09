from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_, or_
from datetime import datetime, timedelta
import json

from app.models.audit import AuditLog, ContentChangeLog
from app.models.user import User, Team
from app.schemas.audit import AuditLogCreate, AuditLogResponse, ContentChangeLogCreate, ContentChangeLogResponse, AuditLogFilter


class AuditService:
    def __init__(self, db: Session):
        self.db = db

    async def log_action(
        self,
        action: str,
        resource_type: str,
        user_id: Optional[str] = None,
        team_id: Optional[str] = None,
        resource_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> AuditLog:
        """Create an immutable audit log entry for any user action."""
        audit_log = AuditLog(
            user_id=user_id,
            team_id=team_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            details=details,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        self.db.add(audit_log)
        self.db.commit()
        self.db.refresh(audit_log)
        
        return audit_log

    async def log_content_change(
        self,
        module_id: str,
        user_id: str,
        change_type: str,
        field_changes: Optional[Dict[str, Any]] = None,
        version_created: Optional[str] = None
    ) -> ContentChangeLog:
        """Log content changes with before/after values."""
        change_log = ContentChangeLog(
            module_id=module_id,
            user_id=user_id,
            change_type=change_type,
            field_changes=field_changes,
            version_created=version_created
        )
        
        self.db.add(change_log)
        self.db.commit()
        self.db.refresh(change_log)
        
        return change_log

    async def get_audit_logs(
        self,
        filters: AuditLogFilter,
        skip: int = 0,
        limit: int = 100
    ) -> List[AuditLog]:
        """Retrieve audit logs with filtering and pagination."""
        query = self.db.query(AuditLog)
        
        # Apply filters
        if filters.user_id:
            query = query.filter(AuditLog.user_id == filters.user_id)
        
        if filters.team_id:
            query = query.filter(AuditLog.team_id == filters.team_id)
        
        if filters.action:
            query = query.filter(AuditLog.action == filters.action)
        
        if filters.resource_type:
            query = query.filter(AuditLog.resource_type == filters.resource_type)
        
        if filters.resource_id:
            query = query.filter(AuditLog.resource_id == filters.resource_id)
        
        if filters.start_date:
            query = query.filter(AuditLog.timestamp >= filters.start_date)
        
        if filters.end_date:
            query = query.filter(AuditLog.timestamp <= filters.end_date)
        
        if filters.ip_address:
            query = query.filter(AuditLog.ip_address == filters.ip_address)
        
        # Order by timestamp descending (most recent first)
        query = query.order_by(desc(AuditLog.timestamp))
        
        return query.offset(skip).limit(limit).all()

    async def get_content_change_logs(
        self,
        module_id: Optional[str] = None,
        user_id: Optional[str] = None,
        change_type: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[ContentChangeLog]:
        """Retrieve content change logs with filtering."""
        query = self.db.query(ContentChangeLog)
        
        if module_id:
            query = query.filter(ContentChangeLog.module_id == module_id)
        
        if user_id:
            query = query.filter(ContentChangeLog.user_id == user_id)
        
        if change_type:
            query = query.filter(ContentChangeLog.change_type == change_type)
        
        if start_date:
            query = query.filter(ContentChangeLog.timestamp >= start_date)
        
        if end_date:
            query = query.filter(ContentChangeLog.timestamp <= end_date)
        
        query = query.order_by(desc(ContentChangeLog.timestamp))
        
        return query.offset(skip).limit(limit).all()

    async def get_user_activity_summary(
        self,
        user_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get activity summary for a specific user."""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        logs = self.db.query(AuditLog).filter(
            and_(
                AuditLog.user_id == user_id,
                AuditLog.timestamp >= start_date
            )
        ).all()
        
        # Group by action type
        action_counts = {}
        for log in logs:
            action_counts[log.action] = action_counts.get(log.action, 0) + 1
        
        return {
            "user_id": user_id,
            "period_days": days,
            "total_actions": len(logs),
            "action_breakdown": action_counts,
            "first_activity": logs[-1].timestamp if logs else None,
            "last_activity": logs[0].timestamp if logs else None
        }

    async def get_team_activity_summary(
        self,
        team_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get activity summary for a specific team."""
        start_date = datetime.utcnow() - timedelta(days=days)
        
        logs = self.db.query(AuditLog).filter(
            and_(
                AuditLog.team_id == team_id,
                AuditLog.timestamp >= start_date
            )
        ).all()
        
        # Group by user and action
        user_activity = {}
        action_counts = {}
        
        for log in logs:
            # User activity
            if log.user_id:
                if log.user_id not in user_activity:
                    user_activity[log.user_id] = 0
                user_activity[log.user_id] += 1
            
            # Action counts
            action_counts[log.action] = action_counts.get(log.action, 0) + 1
        
        return {
            "team_id": team_id,
            "period_days": days,
            "total_actions": len(logs),
            "active_users": len(user_activity),
            "user_activity": user_activity,
            "action_breakdown": action_counts
        }

    async def search_audit_logs(
        self,
        search_term: str,
        team_id: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[AuditLog]:
        """Search audit logs by action, resource type, or details."""
        query = self.db.query(AuditLog)
        
        # Search in action, resource_type, and details (JSON field)
        search_filter = or_(
            AuditLog.action.ilike(f"%{search_term}%"),
            AuditLog.resource_type.ilike(f"%{search_term}%"),
            AuditLog.details.astext.ilike(f"%{search_term}%")
        )
        
        query = query.filter(search_filter)
        
        if team_id:
            query = query.filter(AuditLog.team_id == team_id)
        
        query = query.order_by(desc(AuditLog.timestamp))
        
        return query.offset(skip).limit(limit).all()