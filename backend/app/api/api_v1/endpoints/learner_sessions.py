"""
API endpoints for learner training sessions
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.db.session import get_db
from app.core.auth import get_current_active_user
from app.models.user import User
from app.services.training_session_service import TrainingSessionService
from app.schemas.training_session import (
    SessionStartRequest,
    LearningSessionResponse,
    PageViewRequest,
    SessionHeartbeatRequest,
    ModuleProgressResponse
)

router = APIRouter()


def get_training_session_service(db: Session = Depends(get_db)) -> TrainingSessionService:
    return TrainingSessionService(db)


@router.post("/sessions/start", response_model=LearningSessionResponse)
def start_learning_session(
    request: SessionStartRequest,
    current_user: User = Depends(get_current_active_user),
    service: TrainingSessionService = Depends(get_training_session_service)
):
    """Start a new learning session for a module"""
    return service.start_session(
        user_id=current_user.id,
        module_id=request.module_id,
        assignment_id=request.assignment_id
    )


@router.get("/sessions/current/{module_id}", response_model=LearningSessionResponse)
def get_current_session(
    module_id: str,
    current_user: User = Depends(get_current_active_user),
    service: TrainingSessionService = Depends(get_training_session_service)
):
    """Get current active session for a module"""
    session = service.get_current_session(current_user.id, module_id)
    if not session:
        raise HTTPException(
            status_code=404,
            detail="No active session found for this module"
        )
    return session


@router.post("/sessions/{session_id}/end")
def end_learning_session(
    session_id: str,
    total_time_seconds: int,
    current_user: User = Depends(get_current_active_user),
    service: TrainingSessionService = Depends(get_training_session_service)
):
    """End a learning session"""
    service.end_session(session_id, current_user.id, total_time_seconds)
    return {"message": "Session ended successfully"}


@router.post("/sessions/page-view")
def log_page_view(
    request: PageViewRequest,
    current_user: User = Depends(get_current_active_user),
    service: TrainingSessionService = Depends(get_training_session_service)
):
    """Log a page view event"""
    service.log_page_view(
        session_id=request.session_id,
        page_id=request.page_id,
        enter_at=request.enter_at,
        exit_at=request.exit_at,
        active_time_seconds=request.active_time_seconds,
        client_event_id=request.client_event_id,
        user_id=current_user.id
    )
    return {"message": "Page view logged successfully"}


@router.post("/sessions/heartbeat")
def session_heartbeat(
    request: SessionHeartbeatRequest,
    current_user: User = Depends(get_current_active_user),
    service: TrainingSessionService = Depends(get_training_session_service)
):
    """Send session heartbeat to keep session alive"""
    service.update_session_heartbeat(
        session_id=request.session_id,
        user_id=current_user.id,
        active_time_seconds=request.active_time_seconds
    )
    return {"message": "Heartbeat received"}


@router.get("/modules/{module_id}/progress", response_model=ModuleProgressResponse)
def get_module_progress(
    module_id: str,
    current_user: User = Depends(get_current_active_user),
    service: TrainingSessionService = Depends(get_training_session_service)
):
    """Get progress for a specific module"""
    return service.get_module_progress(current_user.id, module_id)


@router.put("/modules/{module_id}/progress", response_model=ModuleProgressResponse)
def update_module_progress(
    module_id: str,
    progress_data: dict,
    current_user: User = Depends(get_current_active_user),
    service: TrainingSessionService = Depends(get_training_session_service)
):
    """Update progress for a specific module"""
    return service.update_module_progress(
        user_id=current_user.id,
        module_id=module_id,
        progress_data=progress_data
    )