from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from app.models.tracking import AttemptStatus, SessionStatus


# Assessment Attempt schemas
class AssessmentAttemptBase(BaseModel):
    attempt_number: int
    status: AttemptStatus = AttemptStatus.IN_PROGRESS


class AssessmentAttemptCreate(AssessmentAttemptBase):
    assessment_id: UUID


class AssessmentAttempt(AssessmentAttemptBase):
    id: UUID
    assessment_id: UUID
    user_id: UUID
    started_at: datetime
    submitted_at: Optional[datetime] = None
    score_percentage: Optional[float] = None
    passed: Optional[bool] = None
    total_time_seconds: int

    class Config:
        from_attributes = True


# Learning Session schemas
class LearningSessionBase(BaseModel):
    status: SessionStatus = SessionStatus.IN_PROGRESS


class LearningSessionCreate(LearningSessionBase):
    module_version_id: UUID


class LearningSession(LearningSessionBase):
    id: UUID
    user_id: UUID
    module_version_id: UUID
    started_at: datetime
    completed_at: Optional[datetime] = None
    total_time_seconds: int

    class Config:
        from_attributes = True


# Page Time Event schemas
class PageTimeEventBase(BaseModel):
    page_version_id: UUID
    enter_at: datetime
    exit_at: datetime
    active_time_seconds: int
    client_event_id: str


class PageTimeEventCreate(PageTimeEventBase):
    learning_session_id: Optional[UUID] = None  # Optional for batch creation


class PageTimeEvent(PageTimeEventBase):
    id: UUID
    learning_session_id: UUID

    class Config:
        from_attributes = True


# Question Time Event schemas
class QuestionTimeEventBase(BaseModel):
    question_id: UUID
    enter_at: datetime
    exit_at: datetime
    active_time_seconds: int
    client_event_id: str


class QuestionTimeEventCreate(QuestionTimeEventBase):
    attempt_id: Optional[UUID] = None  # Optional for batch creation


class QuestionTimeEvent(QuestionTimeEventBase):
    id: UUID
    attempt_id: UUID

    class Config:
        from_attributes = True


# Time Analytics schemas
class TimeAnalyticsFilter(BaseModel):
    user_id: Optional[UUID] = None
    module_version_id: Optional[UUID] = None
    assessment_id: Optional[UUID] = None
    team_id: Optional[UUID] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class PageAnalytics(BaseModel):
    page_version_id: str
    total_time_seconds: int
    view_count: int
    average_time_seconds: float


class QuestionAnalytics(BaseModel):
    question_id: str
    total_time_seconds: int
    attempt_count: int
    average_time_seconds: float
    min_time_seconds: int
    max_time_seconds: int


class SessionSummary(BaseModel):
    total_sessions: int
    completed_sessions: int
    completion_rate: float
    total_time_seconds: int
    average_session_time: float


class TimeAnalytics(BaseModel):
    summary: SessionSummary
    page_analytics: List[PageAnalytics]


class UserTimeSummary(BaseModel):
    user_id: str
    learning_summary: dict
    assessment_summary: dict
    overall_time_seconds: int