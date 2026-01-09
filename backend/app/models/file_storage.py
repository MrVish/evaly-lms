"""
File storage models for handling uploaded files and attachments.
"""
from sqlalchemy import Column, String, DateTime, Integer, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.db.base import Base


class FileAttachment(Base):
    """Model for storing file attachments linked to learning modules."""
    __tablename__ = "file_attachments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    module_id = Column(String, ForeignKey("learning_modules.id"), nullable=False)
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String, nullable=False)
    file_hash = Column(String, nullable=False)  # SHA256 hash for deduplication
    description = Column(Text, nullable=True)
    is_downloadable = Column(Boolean, default=True)
    uploaded_by = Column(String, ForeignKey("users.id"), nullable=False)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    module = relationship("LearningModule", back_populates="attachments")
    uploader = relationship("User")


class FileProcessingJob(Base):
    """Model for tracking file processing jobs (thumbnails, conversions, etc.)."""
    __tablename__ = "file_processing_jobs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    file_id = Column(String, ForeignKey("file_attachments.id"), nullable=False)
    job_type = Column(String, nullable=False)  # thumbnail, pdf_preview, etc.
    status = Column(String, nullable=False, default="pending")  # pending, processing, completed, failed
    result_path = Column(String, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    file_attachment = relationship("FileAttachment")