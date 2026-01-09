from typing import Optional, List, Dict, Any
from pydantic import BaseModel, validator, Field
from datetime import datetime
from uuid import UUID
from app.models.content import ContentStatus
from app.core.validation import (
    SecureBaseModel,
    validate_content_title,
    validate_json_content,
    sanitize_text,
    SecureTitle,
    SecureDescription
)


# Learning Module schemas
class LearningModuleBase(SecureBaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    
    @validator('title')
    def validate_title(cls, v):
        return validate_content_title(v)
    
    @validator('description')
    def validate_description(cls, v):
        if v:
            return sanitize_text(v)
        return v


class LearningModuleCreate(LearningModuleBase):
    pass


class LearningModuleUpdate(LearningModuleBase):
    pass


class LearningModule(LearningModuleBase):
    id: UUID
    team_id: UUID
    status: ContentStatus
    published_version_id: Optional[UUID] = None
    created_by: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Module Page schemas
class ModulePageBase(SecureBaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content_json: Dict[str, Any]
    order_index: int = Field(..., ge=0, le=1000)
    
    @validator('title')
    def validate_title(cls, v):
        return validate_content_title(v)
    
    @validator('content_json')
    def validate_content(cls, v):
        return validate_json_content(v)
    
    @validator('order_index')
    def validate_order_index(cls, v):
        if v < 0:
            raise ValueError("Order index must be non-negative")
        return v


class ModulePageCreate(ModulePageBase):
    pass


class ModulePageUpdate(ModulePageBase):
    pass


class ModulePage(ModulePageBase):
    id: UUID
    module_id: UUID
    updated_at: datetime

    class Config:
        from_attributes = True


# Module Version schemas
class ModuleVersionBase(BaseModel):
    version_number: int
    content_hash: str


class ModuleVersion(ModuleVersionBase):
    id: UUID
    module_id: UUID
    published_at: datetime
    published_by: UUID

    class Config:
        from_attributes = True


# Preview and response schemas
class ModulePreview(BaseModel):
    module: LearningModule
    pages: List[ModulePage]
    is_preview: bool = True


class PublishResponse(BaseModel):
    version: ModuleVersion
    message: str = "Module published successfully"