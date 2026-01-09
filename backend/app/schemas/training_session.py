"""
Pydantic schemas for training sessions and progress tracking
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.tracking import SessionStatus
from app.models.progress import CompletionStatus


class SessionStartRequest(BaseModel):
    module_id: str = Field(..., description="ID of the module to start session for")
    assignment_id: Optional[str] = Field(None, description="ID of the assignment (if applicable)")


class LearningSessionResponse(BaseModel):
    id: str
    user_id: str
    module_version_id: str
    status: SessionStatus
    started_at: datetime
    completed_at: Optional[datetime]
    total_time_seconds: int

    class Config:
        from_attributes = True


class PageViewRequest(BaseModel):
    session_id: str = Field(..., description="ID of the learning session")
    page_id: str = Field(..., description="ID of the page being viewed")
    enter_at: datetime = Field(..., description="When the user entered the page")
    exit_at: datetime = Field(..., description="When the user exited the page")
    active_time_seconds: int = Field(..., description="Active time spent on the page")
    client_event_id: str = Field(..., description="Unique client-side event ID for idempotency")


class SessionHeartbeatRequest(BaseModel):
    session_id: str = Field(..., description="ID of the learning session")
    timestamp: datetime = Field(..., description="Current timestamp")
    active_time_seconds: int = Field(..., description="Total active time in session")


class ModuleProgressResponse(BaseModel):
    id: str
    user_id: str
    module_id: str
    completion_percentage: float
    pages_completed: int
    total_pages: int
    time_spent_seconds: int
    assessment_score: Optional[float]
    assessment_passed: Optional[bool]
    status: CompletionStatus
    last_accessed_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PageTimeEventResponse(BaseModel):
    id: str
    learning_session_id: str
    page_version_id: str
    enter_at: datetime
    exit_at: datetime
    active_time_seconds: int
    client_event_id: str

    class Config:
        from_attributes = True


class SessionSummary(BaseModel):
    """Summary of a learning session"""
    session_id: str
    module_title: str
    total_time_seconds: int
    pages_viewed: int
    completion_percentage: float
    started_at: datetime
    last_activity: datetime
    status: SessionStatus