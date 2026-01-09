"""
File upload service for handling file storage and management.
"""
import os
import hashlib
import shutil
import mimetypes
from typing import List, Optional, Tuple
from pathlib import Path
from fastapi import UploadFile, HTTPException, status
from sqlalchemy.orm import Session
import uuid

from app.core.config import settings
from app.models.file_storage import FileAttachment, FileProcessingJob
from app.models.content import LearningModule
from app.models.user import User
from app.schemas.file_upload import FileUploadResponse, FileAttachment as FileAttachmentSchema
from app.core.validation import ValidationError


class FileUploadService:
    """Service for handling file uploads and management."""
    
    def __init__(self, db: Session):
        self.db = db
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.upload_dir.mkdir(exist_ok=True)
    
    def _validate_file(self, file: UploadFile) -> Tuple[str, int]:
        """Validate uploaded file and return mime type and size."""
        # Check file size
        file.file.seek(0, 2)  # Seek to end
        file_size = file.file.tell()
        file.file.seek(0)  # Reset to beginning
        
        if file_size > settings.MAX_FILE_SIZE:
            raise ValidationError(f"File size ({file_size} bytes) exceeds maximum allowed size ({settings.MAX_FILE_SIZE} bytes)")
        
        if file_size == 0:
            raise ValidationError("Empty file not allowed")
        
        # Use mimetypes library (built-in Python) and fallback to content-type header
        mime_type = None
        if file.filename:
            mime_type, _ = mimetypes.guess_type(file.filename)
        
        # Fallback to content type from upload
        if not mime_type:
            mime_type = file.content_type or "application/octet-stream"
        
        # Additional validation based on file extension
        if file.filename:
            ext = Path(file.filename).suffix.lower()
            
            # Map common extensions to MIME types for better detection
            ext_mime_map = {
                '.pdf': 'application/pdf',
                '.ppt': 'application/vnd.ms-powerpoint',
                '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
                '.doc': 'application/msword',
                '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.webp': 'image/webp',
                '.mp4': 'video/mp4',
                '.webm': 'video/webm',
                '.mp3': 'audio/mpeg',
                '.wav': 'audio/wav',
                '.txt': 'text/plain',
                '.csv': 'text/csv'
            }
            
            if ext in ext_mime_map:
                mime_type = ext_mime_map[ext]
            
            # Check for dangerous extensions
            dangerous_extensions = ['.exe', '.bat', '.cmd', '.scr', '.pif', '.com', '.vbs', '.js', '.jar', '.msi', '.dll']
            if ext in dangerous_extensions:
                raise ValidationError(f"File extension '{ext}' is not allowed for security reasons")
        
        # Validate MIME type
        if mime_type not in settings.ALLOWED_FILE_TYPES:
            raise ValidationError(f"File type '{mime_type}' is not allowed. Allowed types: {', '.join(settings.ALLOWED_FILE_TYPES)}")
        
        return mime_type, file_size
    
    def _generate_file_hash(self, file_content: bytes) -> str:
        """Generate SHA256 hash of file content."""
        return hashlib.sha256(file_content).hexdigest()
    
    def _generate_unique_filename(self, original_filename: str) -> str:
        """Generate unique filename while preserving extension."""
        if not original_filename:
            return str(uuid.uuid4())
        
        stem = Path(original_filename).stem
        suffix = Path(original_filename).suffix
        unique_id = str(uuid.uuid4())[:8]
        
        # Sanitize filename
        safe_stem = "".join(c for c in stem if c.isalnum() or c in "._-")[:50]
        
        return f"{safe_stem}_{unique_id}{suffix}"
    
    def _save_file_to_disk(self, file: UploadFile, filename: str) -> Tuple[str, bytes]:
        """Save file to disk and return path and content."""
        # Create subdirectory based on date
        from datetime import datetime
        date_dir = datetime.now().strftime("%Y/%m")
        save_dir = self.upload_dir / date_dir
        save_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = save_dir / filename
        
        # Read and save file content
        file_content = file.file.read()
        
        with open(file_path, "wb") as buffer:
            buffer.write(file_content)
        
        # Return relative path from upload directory
        relative_path = str(file_path.relative_to(self.upload_dir))
        
        return relative_path, file_content
    
    async def upload_file(
        self, 
        module_id: str, 
        file: UploadFile, 
        user: User,
        description: Optional[str] = None,
        is_downloadable: bool = True
    ) -> FileUploadResponse:
        """Upload a single file and attach it to a learning module."""
        
        # Verify module exists and user has access
        module = self.db.query(LearningModule).filter(LearningModule.id == module_id).first()
        if not module:
            raise HTTPException(status_code=404, detail="Learning module not found")
        
        # Check file count limit
        existing_files = self.db.query(FileAttachment).filter(
            FileAttachment.module_id == module_id
        ).count()
        
        if existing_files >= settings.MAX_FILES_PER_MODULE:
            raise HTTPException(
                status_code=400, 
                detail=f"Maximum number of files ({settings.MAX_FILES_PER_MODULE}) reached for this module"
            )
        
        try:
            # Validate file
            mime_type, file_size = self._validate_file(file)
            
            # Generate unique filename
            unique_filename = self._generate_unique_filename(file.filename or "unnamed")
            
            # Save file to disk
            file_path, file_content = self._save_file_to_disk(file, unique_filename)
            
            # Generate file hash
            file_hash = self._generate_file_hash(file_content)
            
            # Check for duplicate files
            existing_file = self.db.query(FileAttachment).filter(
                FileAttachment.file_hash == file_hash,
                FileAttachment.module_id == module_id
            ).first()
            
            if existing_file:
                # Remove the newly uploaded file since it's a duplicate
                os.remove(self.upload_dir / file_path)
                raise HTTPException(
                    status_code=400, 
                    detail="This file has already been uploaded to this module"
                )
            
            # Create database record
            db_file = FileAttachment(
                module_id=module_id,
                filename=unique_filename,
                original_filename=file.filename or "unnamed",
                file_path=file_path,
                file_size=file_size,
                mime_type=mime_type,
                file_hash=file_hash,
                description=description,
                is_downloadable=is_downloadable,
                uploaded_by=str(user.id)
            )
            
            self.db.add(db_file)
            self.db.commit()
            self.db.refresh(db_file)
            
            # Generate download URL
            download_url = f"/api/v1/content/files/{db_file.id}/download"
            
            return FileUploadResponse(
                id=db_file.id,
                filename=db_file.filename,
                original_filename=db_file.original_filename,
                file_size=db_file.file_size,
                mime_type=db_file.mime_type,
                description=db_file.description,
                is_downloadable=db_file.is_downloadable,
                uploaded_at=db_file.uploaded_at,
                download_url=download_url
            )
            
        except ValidationError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            # Clean up file if database operation fails
            try:
                if 'file_path' in locals():
                    os.remove(self.upload_dir / file_path)
            except:
                pass
            raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")
    
    def get_file_attachments(self, module_id: str) -> List[FileAttachmentSchema]:
        """Get all file attachments for a learning module."""
        attachments = self.db.query(FileAttachment).filter(
            FileAttachment.module_id == module_id
        ).order_by(FileAttachment.uploaded_at.desc()).all()
        
        result = []
        for attachment in attachments:
            download_url = f"/api/v1/content/files/{attachment.id}/download"
            result.append(FileAttachmentSchema(
                id=attachment.id,
                filename=attachment.filename,
                original_filename=attachment.original_filename,
                file_size=attachment.file_size,
                mime_type=attachment.mime_type,
                description=attachment.description,
                is_downloadable=attachment.is_downloadable,
                uploaded_at=attachment.uploaded_at,
                download_url=download_url
            ))
        
        return result
    
    def get_file_path(self, file_id: str) -> Optional[Path]:
        """Get the file system path for a file attachment."""
        attachment = self.db.query(FileAttachment).filter(FileAttachment.id == file_id).first()
        if not attachment:
            return None
        
        return self.upload_dir / attachment.file_path
    
    def delete_file(self, file_id: str, user: User) -> bool:
        """Delete a file attachment."""
        attachment = self.db.query(FileAttachment).filter(FileAttachment.id == file_id).first()
        if not attachment:
            return False
        
        try:
            # Remove file from disk
            file_path = self.upload_dir / attachment.file_path
            if file_path.exists():
                os.remove(file_path)
            
            # Remove database record
            self.db.delete(attachment)
            self.db.commit()
            
            return True
        except Exception:
            self.db.rollback()
            return False