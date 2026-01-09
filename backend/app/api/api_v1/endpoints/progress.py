"""
API endpoints for progress tracking and completion
Requirements: 8.1, 8.2, 8.4, 8.5
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.services.progress_service import ProgressService
from app.schemas.progress import (
    CompletionRuleCreate,
    CompletionRuleUpdate,
    CompletionRuleResponse,
    ModuleProgressResponse,
    ModuleProgressSummary,
    CompletionNotificationResponse,
    NotificationMarkRead,
    ProgressAnalytics,
    LearnerProgressDashboard
)

router = APIRouter()


# Completion Rules Endpoints
@router.post("/modules/{module_id}/completion-rules", response_model=CompletionRuleResponse)
def create_completion_rule(
    module_id: str,
    rule_data: CompletionRuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create a completion rule for a module
    Requires: Content Author, Team Admin, or Platform Admin role
    """
    service = ProgressService(db)
    
    # TODO: Add authorization check for content authoring permissions
    
    return service.create_completion_rule(module_id, rule_data)


@router.get("/modules/{module_id}/completion-rules", response_model=List[CompletionRuleResponse])
def get_module_completion_rules(
    module_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all completion rules for a module"""
    service = ProgressService(db)
    return service.get_module_completion_rules(module_id)


@router.put("/completion-rules/{rule_id}", response_model=CompletionRuleResponse)
def update_completion_rule(
    rule_id: str,
    rule_data: CompletionRuleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update a completion rule
    Requires: Content Author, Team Admin, or Platform Admin role
    """
    service = ProgressService(db)
    
    # TODO: Add authorization check for content authoring permissions
    
    return service.update_completion_rule(rule_id, rule_data)


# Progress Tracking Endpoints
@router.get("/users/{user_id}/modules/{module_id}/progress", response_model=ModuleProgressResponse)
def get_user_module_progress(
    user_id: str,
    module_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get progress for a specific user and module"""
    service = ProgressService(db)
    
    # Users can only view their own progress unless they have admin permissions
    if user_id != current_user.id:
        # TODO: Add authorization check for viewing other users' progress
        pass
    
    progress = service.get_user_module_progress(user_id, module_id)
    if not progress:
        # Calculate progress if it doesn't exist
        progress = service.calculate_user_module_progress(user_id, module_id)
    
    return progress


@router.get("/users/{user_id}/progress", response_model=List[ModuleProgressResponse])
def get_user_all_progress(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all progress records for a user"""
    service = ProgressService(db)
    
    # Users can only view their own progress unless they have admin permissions
    if user_id != current_user.id:
        # TODO: Add authorization check for viewing other users' progress
        pass
    
    return service.get_user_all_progress(user_id)


@router.post("/users/{user_id}/modules/{module_id}/progress/page-view")
def update_progress_page_view(
    user_id: str,
    module_id: str,
    page_id: str = Query(..., description="ID of the page that was viewed"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update progress when a user views a page"""
    service = ProgressService(db)
    
    # Users can only update their own progress
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot update progress for other users"
        )
    
    service.update_progress_on_page_view(user_id, module_id, page_id)
    return {"message": "Progress updated successfully"}


@router.post("/users/{user_id}/modules/{module_id}/progress/recalculate", response_model=ModuleProgressResponse)
def recalculate_user_module_progress(
    user_id: str,
    module_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Manually recalculate progress for a user and module"""
    service = ProgressService(db)
    
    # Users can recalculate their own progress, admins can recalculate any user's progress
    if user_id != current_user.id:
        # TODO: Add authorization check for admin permissions
        pass
    
    return service.calculate_user_module_progress(user_id, module_id)


# Notification Endpoints
@router.get("/users/{user_id}/notifications", response_model=List[CompletionNotificationResponse])
def get_user_notifications(
    user_id: str,
    unread_only: bool = Query(False, description="Return only unread notifications"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get completion notifications for a user"""
    service = ProgressService(db)
    
    # Users can only view their own notifications
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot view notifications for other users"
        )
    
    return service.get_user_notifications(user_id, unread_only)


@router.post("/users/{user_id}/notifications/{notification_id}/read")
def mark_notification_read(
    user_id: str,
    notification_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mark a notification as read"""
    service = ProgressService(db)
    
    # Users can only mark their own notifications as read
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot mark notifications for other users"
        )
    
    service.mark_notification_read(notification_id, user_id)
    return {"message": "Notification marked as read"}


@router.post("/users/{user_id}/notifications/read-all")
def mark_all_notifications_read(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mark all notifications as read for a user"""
    service = ProgressService(db)
    
    # Users can only mark their own notifications as read
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot mark notifications for other users"
        )
    
    service.mark_all_notifications_read(user_id)
    return {"message": "All notifications marked as read"}


# Dashboard and Analytics Endpoints
@router.get("/users/{user_id}/dashboard", response_model=LearnerProgressDashboard)
def get_learner_progress_dashboard(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get comprehensive progress dashboard for a learner"""
    service = ProgressService(db)
    
    # Users can only view their own dashboard unless they have admin permissions
    if user_id != current_user.id:
        # TODO: Add authorization check for viewing other users' dashboards
        pass
    
    # Get all progress records
    progress_records = service.get_user_all_progress(user_id)
    
    # Calculate overall statistics
    total_modules = len(progress_records)
    completed_modules = sum(1 for p in progress_records if p.status == "completed")
    in_progress_modules = sum(1 for p in progress_records if p.status == "in_progress")
    not_started_modules = total_modules - completed_modules - in_progress_modules
    
    completion_rate = (completed_modules / total_modules * 100) if total_modules > 0 else 0
    total_time_spent = sum(p.time_spent_seconds for p in progress_records)
    
    # Get recent notifications
    notifications = service.get_user_notifications(user_id, unread_only=False)[:5]
    
    # Build response
    dashboard = LearnerProgressDashboard(
        user_id=user_id,
        overall_stats=ProgressAnalytics(
            total_modules=total_modules,
            completed_modules=completed_modules,
            in_progress_modules=in_progress_modules,
            not_started_modules=not_started_modules,
            completion_rate=completion_rate,
            total_time_spent=total_time_spent,
            recent_activity=[]  # TODO: Implement recent activity
        ),
        module_progress=[
            ModuleProgressSummary(
                module_id=p.module_id,
                module_title=f"Module {p.module_id}",  # TODO: Get actual module title
                completion_percentage=p.completion_percentage,
                status=p.status,
                pages_completed=p.pages_completed,
                total_pages=p.total_pages,
                time_spent_seconds=p.time_spent_seconds,
                last_accessed_at=p.last_accessed_at,
                completed_at=p.completed_at
            ) for p in progress_records
        ],
        recent_notifications=notifications,
        visualization_data={
            "daily_progress": [],  # TODO: Implement visualization data
            "module_breakdown": [],
            "time_distribution": [],
            "completion_trends": []
        }
    )
    
    return dashboard