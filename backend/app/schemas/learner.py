"""
Pydantic schemas for learner-specific functionality
"""

from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID

from app.schemas.content import LearningModule, ModulePage, ModuleVersion
from app.schemas.assessment import Assessment
from app.schemas.attempt import AssessmentAttempt


class LearningProgress(BaseModel):
    module_id: str
    user_id: str
    completion_percentage: float
    pages_completed: int
    total_pages: int
    time_spent_seconds: int
    last_accessed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: str  # "not_started", "in_progress", "completed"

    class Config:
        from_attributes = True


class ModuleWithProgress(LearningModule):
    progress: LearningProgress

    class Config:
        from_attributes = True


class ModuleWithPages(BaseModel):
    module: LearningModule
    pages: List[ModulePage]
    version: Optional[ModuleVersion] = None

    class Config:
        from_attributes = True


class AssessmentEligibility(BaseModel):
    eligible: bool
    reason: Optional[str] = None
    attempts_used: int
    max_attempts: int
    has_in_progress: bool
    in_progress_attempt_id: Optional[str] = None

    class Config:
        from_attributes = True


class LearnerDashboardData(BaseModel):
    assigned_modules: List[ModuleWithProgress]
    recent_attempts: List[AssessmentAttempt]
    overall_progress: Dict[str, Any]

    class Config:
        from_attributes = True


class AssessmentSession(BaseModel):
    attempt_id: str
    assessment_id: str
    assessment_title: str
    max_attempts: int
    attempt_number: int
    time_limit_seconds: Optional[int] = None
    pass_percentage: float
    questions: List[Dict[str, Any]]  # Will be populated by attempt service
    status: str
    started_at: datetime
    total_time_seconds: int

    class Config:
        from_attributes = True