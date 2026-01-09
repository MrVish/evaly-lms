from typing import List, Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.auth import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.services.time_tracking_service import TimeTrackingService
from app.schemas.tracking import (
    LearningSession,
    LearningSessionCreate,
    PageTimeEventCreate,
    PageTimeEvent,
    TimeAnalyticsFilter,
    TimeAnalytics,
    UserTimeSummary
)

router = APIRouter()


def get_time_tracking_service(db: Session = Depends(get_db)) -> TimeTrackingService:
    return TimeTrackingService(db)


@router.post("/sessions", response_model=LearningSession)
async def start_learning_session(
    session_data: LearningSessionCreate,
    current_user: User = Depends(get_current_user),
    service: TimeTrackingService = Depends(get_time_tracking_service)
):
    """
    Start a new learning session for a module.
    Requirement 4.1: Track active time spent on training pages
    """
    return await service.start_learning_session(
        user_id=UUID(current_user.id),
        module_version_id=session_data.module_version_id
    )


@router.post("/sessions/{session_id}/complete", response_model=LearningSession)
async def complete_learning_session(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    service: TimeTrackingService = Depends(get_time_tracking_service)
):
    """
    Mark a learning session as completed.
    """
    return await service.complete_learning_session(session_id)


@router.post("/sessions/{session_id}/page-events", response_model=List[PageTimeEvent])
async def record_page_time_events(
    session_id: UUID,
    page_events: List[PageTimeEventCreate],
    current_user: User = Depends(get_current_user),
    service: TimeTrackingService = Depends(get_time_tracking_service)
):
    """
    Record page time events with heartbeat mechanism.
    Requirement 4.1: Track active time spent on training pages
    Requirement 4.3: Only count time when browser tab is visible and user activity is detected
    Requirement 4.4: Store time tracking data locally and sync when connection is restored
    """
    return await service.record_page_time_events(session_id, page_events)


@router.post("/attempts/{attempt_id}/question-events")
async def record_question_time_events(
    attempt_id: UUID,
    question_events: List[Dict[str, Any]],
    current_user: User = Depends(get_current_user),
    service: TimeTrackingService = Depends(get_time_tracking_service)
):
    """
    Record question-level time tracking during assessments.
    Requirement 4.2: Track time spent per individual question
    """
    return await service.record_question_time_events(attempt_id, question_events)


@router.get("/analytics/sessions")
async def get_session_analytics(
    user_id: Optional[UUID] = None,
    module_version_id: Optional[UUID] = None,
    team_id: Optional[UUID] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_user),
    service: TimeTrackingService = Depends(get_time_tracking_service)
):
    """
    Get time analytics with aggregation.
    Requirement 4.5: Aggregate time tracking data to show total time per module, page, and question
    """
    return await service.get_session_analytics(
        user_id=user_id,
        module_version_id=module_version_id,
        team_id=team_id,
        start_date=start_date,
        end_date=end_date
    )


@router.get("/analytics/questions")
async def get_question_analytics(
    assessment_id: Optional[UUID] = None,
    question_id: Optional[UUID] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_user),
    service: TimeTrackingService = Depends(get_time_tracking_service)
):
    """
    Get question-level time analytics.
    Requirement 4.2: Track time spent per individual question
    """
    return await service.get_question_analytics(
        assessment_id=assessment_id,
        question_id=question_id,
        start_date=start_date,
        end_date=end_date
    )


@router.get("/users/{user_id}/summary", response_model=UserTimeSummary)
async def get_user_time_summary(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    service: TimeTrackingService = Depends(get_time_tracking_service)
):
    """
    Get comprehensive time summary for a specific user.
    """
    # TODO: Add authorization check to ensure user can access this data
    return await service.get_user_time_summary(user_id)


@router.get("/users/me/summary", response_model=UserTimeSummary)
async def get_my_time_summary(
    current_user: User = Depends(get_current_user),
    service: TimeTrackingService = Depends(get_time_tracking_service)
):
    """
    Get comprehensive time summary for the current user.
    """
    return await service.get_user_time_summary(UUID(current_user.id))


# Heartbeat endpoint for client-side time tracking
@router.post("/heartbeat")
async def heartbeat(
    session_data: Dict[str, Any],
    current_user: User = Depends(get_current_user)
):
    """
    Heartbeat endpoint for client-side activity detection.
    Requirement 4.3: Only count time when browser tab is visible and user activity is detected
    """
    # This endpoint can be used by the frontend to maintain active session state
    # and detect when users are actively engaged with content
    return {
        "status": "active",
        "timestamp": datetime.utcnow(),
        "user_id": current_user.id
    }