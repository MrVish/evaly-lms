"""
Pydantic schemas for progress tracking and completion
Requirements: 8.1, 8.2, 8.4, 8.5
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class CompletionRuleType(str, Enum):
    PAGES_VIEWED = "pages_viewed"
    TIME_SPENT = "time_spent"
    ASSESSMENT_PASSED = "assessment_passed"
    COMBINED = "combined"


class CompletionStatus(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


# Completion Rule Schemas
class CompletionRuleCreate(BaseModel):
    rule_type: CompletionRuleType
    rule_config: Dict[str, Any]
    replace_existing: bool = False

    class Config:
        from_attributes = True


class CompletionRuleUpdate(BaseModel):
    rule_config: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None

    class Config:
        from_attributes = True


class CompletionRuleResponse(BaseModel):
    id: str
    module_id: str
    rule_type: CompletionRuleType
    rule_config: Dict[str, Any]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Progress Schemas
class ModuleProgressResponse(BaseModel):
    id: str
    user_id: str
    module_id: str
    completion_percentage: float
    pages_completed: int
    total_pages: int
    time_spent_seconds: int
    assessment_score: Optional[float] = None
    assessment_passed: Optional[bool] = None
    status: CompletionStatus
    last_accessed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ModuleProgressSummary(BaseModel):
    module_id: str
    module_title: str
    completion_percentage: float
    status: CompletionStatus
    pages_completed: int
    total_pages: int
    time_spent_seconds: int
    last_accessed_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Completion Event Schemas
class CompletionEventResponse(BaseModel):
    id: str
    progress_id: str
    event_type: str
    event_data: Optional[Dict[str, Any]] = None
    triggered_at: datetime

    class Config:
        from_attributes = True


# Notification Schemas
class CompletionNotificationResponse(BaseModel):
    id: str
    user_id: str
    module_id: str
    notification_type: str
    title: str
    message: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationMarkRead(BaseModel):
    notification_ids: List[str]


# Progress Analytics Schemas
class ProgressAnalytics(BaseModel):
    total_modules: int
    completed_modules: int
    in_progress_modules: int
    not_started_modules: int
    completion_rate: float
    total_time_spent: int
    average_completion_time: Optional[int] = None
    recent_activity: List[CompletionEventResponse]

    class Config:
        from_attributes = True


class ModuleCompletionStats(BaseModel):
    module_id: str
    module_title: str
    total_learners: int
    completed_learners: int
    in_progress_learners: int
    completion_rate: float
    average_time_to_complete: Optional[int] = None
    average_score: Optional[float] = None

    class Config:
        from_attributes = True


# Rule Configuration Helpers
class PagesViewedRuleConfig(BaseModel):
    percentage: float = Field(..., ge=0, le=100, description="Percentage of pages that must be viewed")


class TimeSpentRuleConfig(BaseModel):
    minimum_seconds: int = Field(..., ge=0, description="Minimum time in seconds that must be spent")


class AssessmentPassedRuleConfig(BaseModel):
    required: bool = Field(True, description="Whether passing the assessment is required")


class CombinedRuleConfig(BaseModel):
    operator: str = Field(..., pattern="^(AND|OR)$", description="Logical operator for combining rules")
    rules: List[Dict[str, Any]] = Field(..., description="List of sub-rules to combine")


# Progress Visualization Data
class ProgressVisualizationData(BaseModel):
    daily_progress: List[Dict[str, Any]]  # Daily progress over time
    module_breakdown: List[Dict[str, Any]]  # Progress by module
    time_distribution: List[Dict[str, Any]]  # Time spent distribution
    completion_trends: List[Dict[str, Any]]  # Completion trends over time

    class Config:
        from_attributes = True


class LearnerProgressDashboard(BaseModel):
    user_id: str
    overall_stats: ProgressAnalytics
    module_progress: List[ModuleProgressSummary]
    recent_notifications: List[CompletionNotificationResponse]
    visualization_data: ProgressVisualizationData

    class Config:
        from_attributes = True