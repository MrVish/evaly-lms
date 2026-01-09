from typing import Optional, List, Dict, Any
from pydantic import BaseModel, validator, Field
from datetime import datetime
from uuid import UUID
from app.models.assessment import QuestionType
from app.core.validation import (
    SecureBaseModel,
    validate_content_title,
    validate_assessment_config,
    sanitize_text,
    ValidationError
)


# Question Bank schemas
class QuestionBankBase(SecureBaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    
    @validator('name')
    def validate_name(cls, v):
        return validate_content_title(v)
    
    @validator('description')
    def validate_description(cls, v):
        if v:
            return sanitize_text(v)
        return v


class QuestionBankCreate(QuestionBankBase):
    pass


class QuestionBankUpdate(QuestionBankBase):
    pass


class QuestionBank(QuestionBankBase):
    id: str
    team_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class QuestionBankWithQuestions(QuestionBank):
    questions: List["Question"] = []


# Question schemas
class QuestionOptionBase(SecureBaseModel):
    option_text: str = Field(..., min_length=1, max_length=500)
    is_correct: bool
    order_index: int = Field(..., ge=0, le=20)
    
    @validator('option_text')
    def validate_option_text(cls, v):
        return sanitize_text(v)


class QuestionOptionCreate(QuestionOptionBase):
    pass


class QuestionOption(QuestionOptionBase):
    id: str
    question_id: str

    class Config:
        from_attributes = True


class QuestionBase(SecureBaseModel):
    type: QuestionType
    prompt: str = Field(..., min_length=1, max_length=2000)
    explanation: Optional[str] = Field(None, max_length=1000)
    difficulty_tag: Optional[str] = Field(None, max_length=50)
    
    @validator('prompt')
    def validate_prompt(cls, v):
        return sanitize_text(v)
    
    @validator('explanation')
    def validate_explanation(cls, v):
        if v:
            return sanitize_text(v)
        return v
    
    @validator('difficulty_tag')
    def validate_difficulty_tag(cls, v):
        if v:
            return sanitize_text(v)
        return v


class QuestionCreate(QuestionBase):
    options: List[QuestionOptionCreate]

    @validator('options')
    def validate_options(cls, v, values):
        if not v:
            raise ValueError('Question must have at least one option')
        
        # Check for unique order indices
        order_indices = [opt.order_index for opt in v]
        if len(set(order_indices)) != len(order_indices):
            raise ValueError('Option order indices must be unique')
        
        return v


class QuestionUpdate(QuestionCreate):
    pass


class Question(QuestionBase):
    id: str
    bank_id: str
    created_at: datetime
    options: List[QuestionOption] = []

    class Config:
        from_attributes = True


# Assessment schemas
class AssessmentBase(SecureBaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    max_attempts: int = Field(default=3, ge=1, le=10)
    pass_percentage: int = Field(default=70, ge=0, le=100)
    time_limit_seconds: Optional[int] = Field(None, ge=60, le=86400)  # 1 minute to 24 hours
    randomization_config: Dict[str, Any] = Field(default_factory=dict)

    @validator('title')
    def validate_title(cls, v):
        return validate_content_title(v)
    
    @validator('description')
    def validate_description(cls, v):
        if v:
            return sanitize_text(v)
        return v

    @validator('max_attempts')
    def validate_max_attempts(cls, v):
        if v < 1 or v > 10:
            raise ValueError('Max attempts must be between 1 and 10')
        return v

    @validator('pass_percentage')
    def validate_pass_percentage(cls, v):
        if v < 0 or v > 100:
            raise ValueError('Pass percentage must be between 0 and 100')
        return v
    
    @validator('time_limit_seconds')
    def validate_time_limit(cls, v):
        if v is not None:
            if v < 60:
                raise ValueError('Time limit must be at least 60 seconds')
            if v > 86400:  # 24 hours
                raise ValueError('Time limit cannot exceed 24 hours')
        return v
    
    @validator('randomization_config')
    def validate_randomization_config(cls, v):
        try:
            return validate_assessment_config(v)
        except ValidationError as e:
            raise ValueError(str(e))


class AssessmentCreate(AssessmentBase):
    module_id: Optional[str] = None


class AssessmentUpdate(AssessmentBase):
    module_id: Optional[str] = None


class Assessment(AssessmentBase):
    id: str
    team_id: str
    module_id: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class AssessmentWithQuestionBanks(Assessment):
    question_banks: List[QuestionBank] = []


# Assessment Question Bank Association schemas
class AssessmentQuestionBankAdd(BaseModel):
    question_bank_id: str
    questions_to_select: int = 1

    @validator('questions_to_select')
    def validate_questions_to_select(cls, v):
        if v < 1:
            raise ValueError('Questions to select must be at least 1')
        return v


class AssessmentQuestionBankConfig(BaseModel):
    question_bank_id: str
    questions_to_select: int
    bank_name: str


# Response schemas
class AssessmentPublishResponse(BaseModel):
    success: bool
    message: str
    assessment: Assessment


# Update forward references
QuestionBankWithQuestions.model_rebuild()