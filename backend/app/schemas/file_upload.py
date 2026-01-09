"""
Pydantic schemas for file upload functionality.
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime


class FileUploadResponse(BaseModel):
    """Response schema for successful file upload."""
    id: str
    filename: str
    original_filename: str
    file_size: int
    mime_type: str
    description: Optional[str] = None
    is_downloadable: bool = True
    uploaded_at: datetime
    download_url: str
    
    class Config:
        from_attributes = True


class FileAttachmentUpdate(BaseModel):
    """Schema for updating file attachment metadata."""
    description: Optional[str] = None
    is_downloadable: Optional[bool] = None


class FileAttachment(BaseModel):
    """Schema for file attachment information."""
    id: str
    filename: str
    original_filename: str
    file_size: int
    mime_type: str
    description: Optional[str] = None
    is_downloadable: bool = True
    uploaded_at: datetime
    download_url: str
    
    class Config:
        from_attributes = True


class FileUploadRequest(BaseModel):
    """Schema for file upload request metadata."""
    description: Optional[str] = Field(None, max_length=500)
    is_downloadable: bool = Field(True)
    
    @validator('description')
    def validate_description(cls, v):
        if v and len(v.strip()) == 0:
            return None
        return v


class BulkFileUploadResponse(BaseModel):
    """Response schema for bulk file upload."""
    successful_uploads: List[FileUploadResponse]
    failed_uploads: List[dict]
    total_files: int
    successful_count: int
    failed_count: int


class FileProcessingStatus(BaseModel):
    """Schema for file processing job status."""
    job_id: str
    file_id: str
    job_type: str
    status: str
    result_path: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True