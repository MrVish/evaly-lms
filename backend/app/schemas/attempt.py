from typing import Optional, List, Dict, Any
from pydantic import BaseModel, validator
from datetime import datetime
from uuid import UUID
from app.models.tracking import AttemptStatus


# Attempt Answer schemas
class AttemptAnswerBase(BaseModel):
    question_id: UUID
    selected_options: List[UUID]


class AttemptAnswerCreate(AttemptAnswerBase):
    pass


class AttemptAnswer(AttemptAnswerBase):
    id: UUID
    attempt_id: UUID
    is_correct: Optional[bool] = None
    answered_at: datetime

    class Config:
        from_attributes = True


# Assessment Attempt schemas
class AssessmentAttemptBase(BaseModel):
    assessment_id: UUID


class AssessmentAttemptCreate(AssessmentAttemptBase):
    pass


class AssessmentAttempt(AssessmentAttemptBase):
    id: UUID
    user_id: UUID
    attempt_number: int
    status: AttemptStatus
    started_at: datetime
    submitted_at: Optional[datetime] = None
    score_percentage: Optional[float] = None
    passed: Optional[bool] = None
    total_time_seconds: int

    class Config:
        from_attributes = True


class AssessmentAttemptWithAnswers(AssessmentAttempt):
    answers: List[AttemptAnswer] = []


# Assessment Session schemas
class AssessmentSession(BaseModel):
    """Assessment session with questions for delivery"""
    attempt_id: UUID
    assessment_id: UUID
    assessment_title: str
    max_attempts: int
    attempt_number: int
    time_limit_seconds: Optional[int] = None
    pass_percentage: int
    questions: List["SessionQuestion"] = []
    status: AttemptStatus
    started_at: datetime
    total_time_seconds: int
    session_token: Optional[str] = None  # Added for session security


class SessionQuestionOption(BaseModel):
    """Question option for delivery (without correct answer info)"""
    id: UUID
    option_text: str
    order_index: int


class SessionQuestion(BaseModel):
    """Question for delivery in assessment session"""
    id: UUID
    type: str
    prompt: str
    options: List[SessionQuestionOption] = []
    answered: bool = False
    selected_options: List[UUID] = []


# Answer submission schemas
class AnswerSubmission(BaseModel):
    question_id: UUID
    selected_options: List[UUID]

    @validator('selected_options')
    def validate_selected_options(cls, v):
        if not v:
            raise ValueError('At least one option must be selected')
        return v


class AnswerResult(BaseModel):
    success: bool
    message: str
    is_correct: Optional[bool] = None  # Only provided after attempt submission


# Assessment eligibility and results
class AssessmentEligibility(BaseModel):
    eligible: bool
    reason: Optional[str] = None
    attempts_used: int
    max_attempts: int
    has_in_progress: bool
    in_progress_attempt_id: Optional[UUID] = None


class AttemptResult(BaseModel):
    attempt_id: UUID
    score_percentage: float
    passed: bool
    total_questions: int
    correct_answers: int
    total_time_seconds: int
    submitted_at: datetime


# Question randomization config
class RandomizationConfig(BaseModel):
    shuffle_questions: bool = True
    shuffle_options: bool = True
    questions_per_bank: Dict[str, int] = {}  # bank_id -> number of questions


# Update forward references
AssessmentSession.model_rebuild()