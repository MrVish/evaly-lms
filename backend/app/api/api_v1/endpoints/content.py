from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.core.auth import get_current_active_user
from app.models.user import User
from app.schemas.content import (
    LearningModule, 
    LearningModuleCreate, 
    LearningModuleUpdate,
    ModulePage,
    ModulePageCreate,
    ModulePageUpdate,
    ModuleVersion,
    ModulePreview,
    PublishResponse
)
from app.schemas.file_upload import (
    FileUploadResponse,
    FileAttachment,
    FileAttachmentUpdate,
    BulkFileUploadResponse
)
from app.services.content_service import ContentService
from app.services.file_upload_service import FileUploadService

router = APIRouter()


# Learning Module endpoints
@router.post("/teams/{team_id}/modules", response_model=LearningModule)
def create_module(
    team_id: str,
    module: LearningModuleCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new learning module"""
    content_service = ContentService(db)
    return content_service.create_module(module, team_id, current_user)


@router.get("/teams/{team_id}/modules", response_model=List[LearningModule])
def get_team_modules(
    team_id: str,
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all learning modules for a team"""
    content_service = ContentService(db)
    return content_service.get_team_modules(team_id, current_user, skip, limit)


@router.get("/modules/{module_id}", response_model=LearningModule)
def get_module(
    module_id: str, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific learning module"""
    content_service = ContentService(db)
    return content_service.get_module(module_id, current_user)


@router.put("/modules/{module_id}", response_model=LearningModule)
def update_module(
    module_id: str,
    module: LearningModuleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a learning module"""
    content_service = ContentService(db)
    return content_service.update_module(module_id, module, current_user)


# Module Page endpoints
@router.post("/modules/{module_id}/pages", response_model=ModulePage)
def create_page(
    module_id: str,
    page: ModulePageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new page in a module"""
    content_service = ContentService(db)
    return content_service.create_page(module_id, page, current_user)


@router.get("/modules/{module_id}/pages", response_model=List[ModulePage])
def get_module_pages(
    module_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all pages for a module"""
    content_service = ContentService(db)
    return content_service.get_module_pages(module_id, current_user)


@router.put("/pages/{page_id}", response_model=ModulePage)
def update_page(
    page_id: str,
    page: ModulePageUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update a page"""
    content_service = ContentService(db)
    return content_service.update_page(page_id, page, current_user)


@router.delete("/pages/{page_id}")
def delete_page(
    page_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a page"""
    content_service = ContentService(db)
    content_service.delete_page(page_id, current_user)
    return {"message": "Page deleted successfully"}


# Module Publishing and Versioning endpoints
@router.post("/modules/{module_id}/publish", response_model=PublishResponse)
def publish_module(
    module_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Publish a module, creating a new version"""
    content_service = ContentService(db)
    version = content_service.publish_module(module_id, current_user)
    return PublishResponse(version=version)


@router.get("/modules/{module_id}/versions", response_model=List[ModuleVersion])
def get_module_versions(
    module_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all versions of a module"""
    content_service = ContentService(db)
    return content_service.get_module_versions(module_id, current_user)


@router.get("/modules/{module_id}/preview", response_model=ModulePreview)
def preview_module(
    module_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get module preview with current draft content"""
    content_service = ContentService(db)
    return content_service.preview_module(module_id, current_user)


# Legacy endpoints for backward compatibility
@router.get("/modules", response_model=List[LearningModule])
def read_modules(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all learning modules (deprecated - use team-specific endpoint)"""
    # This is a simplified version that gets modules from user's first team
    # In a real implementation, you'd want to specify which team
    from app.core.auth import get_user_teams
    user_teams = get_user_teams(current_user, db)
    
    if not user_teams:
        return []
    
    content_service = ContentService(db)
    return content_service.get_team_modules(user_teams[0].team_id, current_user, skip, limit)


@router.post("/modules", response_model=LearningModule)
def create_module_legacy(
    module: LearningModuleCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new learning module (deprecated - use team-specific endpoint)"""
    # This is a simplified version that creates in user's first team
    from app.core.auth import get_user_teams
    user_teams = get_user_teams(current_user, db)
    
    if not user_teams:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User must be a member of at least one team"
        )
    
    content_service = ContentService(db)
    return content_service.create_module(module, user_teams[0].team_id, current_user)


# Learner-specific endpoints
@router.get("/modules/{module_id}/published")
def get_published_module_content(
    module_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get published module content for learner consumption"""
    from app.services.learner_service import LearnerService
    learner_service = LearnerService(db)
    return learner_service.get_module_content(module_id, current_user)


# File Upload endpoints
@router.post("/modules/{module_id}/upload", response_model=FileUploadResponse)
async def upload_file_to_module(
    module_id: str,
    file: UploadFile = File(...),
    description: Optional[str] = Form(None),
    is_downloadable: bool = Form(True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Upload a file (PDF, PPT, etc.) to a learning module"""
    file_service = FileUploadService(db)
    return await file_service.upload_file(
        module_id=module_id,
        file=file,
        user=current_user,
        description=description,
        is_downloadable=is_downloadable
    )


@router.post("/modules/{module_id}/upload-multiple", response_model=BulkFileUploadResponse)
async def upload_multiple_files_to_module(
    module_id: str,
    files: List[UploadFile] = File(...),
    descriptions: Optional[List[str]] = Form(None),
    is_downloadable: bool = Form(True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Upload multiple files to a learning module"""
    file_service = FileUploadService(db)
    
    successful_uploads = []
    failed_uploads = []
    
    # Parse descriptions if provided
    desc_list = descriptions or []
    
    for i, file in enumerate(files):
        try:
            description = desc_list[i] if i < len(desc_list) else None
            result = await file_service.upload_file(
                module_id=module_id,
                file=file,
                user=current_user,
                description=description,
                is_downloadable=is_downloadable
            )
            successful_uploads.append(result)
        except Exception as e:
            failed_uploads.append({
                "filename": file.filename,
                "error": str(e)
            })
    
    return BulkFileUploadResponse(
        successful_uploads=successful_uploads,
        failed_uploads=failed_uploads,
        total_files=len(files),
        successful_count=len(successful_uploads),
        failed_count=len(failed_uploads)
    )


@router.get("/modules/{module_id}/files", response_model=List[FileAttachment])
def get_module_files(
    module_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all file attachments for a learning module"""
    file_service = FileUploadService(db)
    return file_service.get_file_attachments(module_id)


@router.get("/files/{file_id}/download")
def download_file(
    file_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Download a file attachment"""
    file_service = FileUploadService(db)
    file_path = file_service.get_file_path(file_id)
    
    if not file_path or not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    # Get file info from database
    from app.models.file_storage import FileAttachment
    attachment = db.query(FileAttachment).filter(FileAttachment.id == file_id).first()
    
    if not attachment:
        raise HTTPException(status_code=404, detail="File record not found")
    
    if not attachment.is_downloadable:
        raise HTTPException(status_code=403, detail="File is not available for download")
    
    return FileResponse(
        path=str(file_path),
        filename=attachment.original_filename,
        media_type=attachment.mime_type
    )


@router.put("/files/{file_id}", response_model=FileAttachment)
def update_file_metadata(
    file_id: str,
    file_update: FileAttachmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update file attachment metadata"""
    from app.models.file_storage import FileAttachment as FileAttachmentModel
    
    attachment = db.query(FileAttachmentModel).filter(FileAttachmentModel.id == file_id).first()
    if not attachment:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Update fields
    if file_update.description is not None:
        attachment.description = file_update.description
    if file_update.is_downloadable is not None:
        attachment.is_downloadable = file_update.is_downloadable
    
    db.commit()
    db.refresh(attachment)
    
    download_url = f"/api/v1/content/files/{attachment.id}/download"
    
    return FileAttachment(
        id=attachment.id,
        filename=attachment.filename,
        original_filename=attachment.original_filename,
        file_size=attachment.file_size,
        mime_type=attachment.mime_type,
        description=attachment.description,
        is_downloadable=attachment.is_downloadable,
        uploaded_at=attachment.uploaded_at,
        download_url=download_url
    )


@router.delete("/files/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_file(
    file_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a file attachment"""
    file_service = FileUploadService(db)
    success = file_service.delete_file(file_id, current_user)
    
    if not success:
        raise HTTPException(status_code=404, detail="File not found or could not be deleted")