from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session
from datetime import datetime

from app.api.deps import get_current_user, get_db, require_role
from app.models.user import User, TeamRole
from app.services.audit_service import AuditService
from app.schemas.audit import (
    AuditLogResponse, 
    AuditLogFilter, 
    AuditLogListResponse,
    AuditLogSearchRequest,
    ContentChangeLogResponse,
    ContentChangeLogListResponse,
    UserActivitySummary,
    TeamActivitySummary
)

router = APIRouter()


@router.get("/logs", response_model=AuditLogListResponse)
async def get_audit_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    user_id: Optional[str] = Query(None),
    team_id: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    resource_type: Optional[str] = Query(None),
    resource_id: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    ip_address: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get audit logs with filtering. Requires admin or manager role."""
    # Check permissions - only admins and managers can view audit logs
    user_roles = [membership.role for membership in current_user.team_memberships]
    if not any(role in [TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN, TeamRole.MANAGER] for role in user_roles):
        raise HTTPException(status_code=403, detail="Insufficient permissions to view audit logs")
    
    audit_service = AuditService(db)
    
    # If user is not platform admin, restrict to their teams
    if TeamRole.PLATFORM_ADMIN not in user_roles:
        user_team_ids = [membership.team_id for membership in current_user.team_memberships]
        if team_id and team_id not in user_team_ids:
            raise HTTPException(status_code=403, detail="Cannot access audit logs for this team")
        if not team_id:
            # If no team specified, default to user's first team
            team_id = user_team_ids[0] if user_team_ids else None
    
    filters = AuditLogFilter(
        user_id=user_id,
        team_id=team_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        start_date=start_date,
        end_date=end_date,
        ip_address=ip_address
    )
    
    logs = await audit_service.get_audit_logs(filters, skip, limit)
    
    # Enrich with user and team names
    enriched_logs = []
    for log in logs:
        log_dict = {
            "id": log.id,
            "user_id": log.user_id,
            "team_id": log.team_id,
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "details": log.details,
            "ip_address": log.ip_address,
            "user_agent": log.user_agent,
            "timestamp": log.timestamp,
            "user_name": log.user.name if log.user else None,
            "team_name": log.team.name if log.team else None
        }
        enriched_logs.append(AuditLogResponse(**log_dict))
    
    # Get total count for pagination
    total_logs = await audit_service.get_audit_logs(filters, 0, 10000)  # Get all for count
    total = len(total_logs)
    
    return AuditLogListResponse(
        logs=enriched_logs,
        total=total,
        skip=skip,
        limit=limit
    )


@router.post("/logs/search", response_model=AuditLogListResponse)
async def search_audit_logs(
    search_request: AuditLogSearchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Search audit logs by text. Requires admin or manager role."""
    # Check permissions
    user_roles = [membership.role for membership in current_user.team_memberships]
    if not any(role in [TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN, TeamRole.MANAGER] for role in user_roles):
        raise HTTPException(status_code=403, detail="Insufficient permissions to search audit logs")
    
    audit_service = AuditService(db)
    
    # Restrict search to user's teams if not platform admin
    team_id = search_request.team_id
    if TeamRole.PLATFORM_ADMIN not in user_roles:
        user_team_ids = [membership.team_id for membership in current_user.team_memberships]
        if team_id and team_id not in user_team_ids:
            raise HTTPException(status_code=403, detail="Cannot search audit logs for this team")
        if not team_id:
            team_id = user_team_ids[0] if user_team_ids else None
    
    logs = await audit_service.search_audit_logs(
        search_request.search_term,
        team_id,
        search_request.skip,
        search_request.limit
    )
    
    # Enrich with user and team names
    enriched_logs = []
    for log in logs:
        log_dict = {
            "id": log.id,
            "user_id": log.user_id,
            "team_id": log.team_id,
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "details": log.details,
            "ip_address": log.ip_address,
            "user_agent": log.user_agent,
            "timestamp": log.timestamp,
            "user_name": log.user.name if log.user else None,
            "team_name": log.team.name if log.team else None
        }
        enriched_logs.append(AuditLogResponse(**log_dict))
    
    return AuditLogListResponse(
        logs=enriched_logs,
        total=len(logs),  # For search, we return actual result count
        skip=search_request.skip,
        limit=search_request.limit
    )


@router.get("/content-changes", response_model=ContentChangeLogListResponse)
async def get_content_change_logs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    module_id: Optional[str] = Query(None),
    user_id: Optional[str] = Query(None),
    change_type: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get content change logs. Requires admin or manager role."""
    # Check permissions
    user_roles = [membership.role for membership in current_user.team_memberships]
    if not any(role in [TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN, TeamRole.MANAGER] for role in user_roles):
        raise HTTPException(status_code=403, detail="Insufficient permissions to view content change logs")
    
    audit_service = AuditService(db)
    
    logs = await audit_service.get_content_change_logs(
        module_id=module_id,
        user_id=user_id,
        change_type=change_type,
        start_date=start_date,
        end_date=end_date,
        skip=skip,
        limit=limit
    )
    
    # Enrich with user and module names
    enriched_logs = []
    for log in logs:
        log_dict = {
            "id": log.id,
            "module_id": log.module_id,
            "user_id": log.user_id,
            "change_type": log.change_type,
            "field_changes": log.field_changes,
            "version_created": log.version_created,
            "timestamp": log.timestamp,
            "user_name": log.user.name if log.user else None,
            "module_title": log.module.title if log.module else None
        }
        enriched_logs.append(ContentChangeLogResponse(**log_dict))
    
    # Get total count
    all_logs = await audit_service.get_content_change_logs(
        module_id=module_id,
        user_id=user_id,
        change_type=change_type,
        start_date=start_date,
        end_date=end_date,
        skip=0,
        limit=10000
    )
    total = len(all_logs)
    
    return ContentChangeLogListResponse(
        logs=enriched_logs,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/user-activity/{user_id}", response_model=UserActivitySummary)
async def get_user_activity_summary(
    user_id: str,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get activity summary for a specific user. Requires admin role or self-access."""
    # Check permissions - users can view their own activity, admins can view any
    user_roles = [membership.role for membership in current_user.team_memberships]
    is_admin = any(role in [TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN] for role in user_roles)
    
    if not is_admin and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Can only view your own activity summary")
    
    audit_service = AuditService(db)
    summary = await audit_service.get_user_activity_summary(user_id, days)
    
    return UserActivitySummary(**summary)


@router.get("/team-activity/{team_id}", response_model=TeamActivitySummary)
async def get_team_activity_summary(
    team_id: str,
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get activity summary for a specific team. Requires admin or manager role."""
    # Check permissions and team access
    user_roles = [membership.role for membership in current_user.team_memberships]
    user_team_ids = [membership.team_id for membership in current_user.team_memberships]
    
    is_admin = any(role in [TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN, TeamRole.MANAGER] for role in user_roles)
    has_team_access = team_id in user_team_ids
    
    if not is_admin or not has_team_access:
        raise HTTPException(status_code=403, detail="Insufficient permissions to view team activity")
    
    audit_service = AuditService(db)
    summary = await audit_service.get_team_activity_summary(team_id, days)
    
    return TeamActivitySummary(**summary)