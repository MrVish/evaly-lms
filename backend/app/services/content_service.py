from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from fastapi import HTTPException, status
import hashlib
import json
from datetime import datetime

from app.models.content import LearningModule, ModuleVersion, ModulePage, ContentStatus
from app.models.user import User, TeamMembership, TeamRole
from app.schemas.content import (
    LearningModuleCreate, 
    LearningModule as LearningModuleSchema,
    ModulePageCreate,
    ModulePage as ModulePageSchema,
    ModuleVersion as ModuleVersionSchema
)
from app.core.audit_integration import AuditLogger
from app.schemas.audit import AuditActions


class ContentService:
    def __init__(self, db: Session):
        self.db = db
        self.audit_logger = AuditLogger(db)

    def _check_team_access(self, user: User, team_id: str, required_roles: List[TeamRole] = None) -> bool:
        """Check if user has access to team and required roles"""
        if required_roles is None:
            required_roles = [TeamRole.CONTENT_AUTHOR, TeamRole.TEAM_ADMIN, TeamRole.PLATFORM_ADMIN]
        
        membership = self.db.query(TeamMembership).filter(
            and_(
                TeamMembership.user_id == user.id,
                TeamMembership.team_id == team_id,
                TeamMembership.role.in_(required_roles)
            )
        ).first()
        
        # Check if user is platform admin in any team
        platform_admin_membership = self.db.query(TeamMembership).filter(
            and_(
                TeamMembership.user_id == user.id,
                TeamMembership.role == TeamRole.PLATFORM_ADMIN
            )
        ).first()
        
        return membership is not None or platform_admin_membership is not None

    def _generate_content_hash(self, pages: List[Dict[str, Any]]) -> str:
        """Generate hash for module content to track versions"""
        content_str = json.dumps(pages, sort_keys=True)
        return hashlib.sha256(content_str.encode()).hexdigest()

    def create_module(self, module_data: LearningModuleCreate, team_id: str, user: User) -> LearningModuleSchema:
        """Create a new learning module"""
        # Check permissions
        if not self._check_team_access(user, str(team_id)):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to create content in this team"
            )

        # Create module
        db_module = LearningModule(
            title=module_data.title,
            description=module_data.description,
            team_id=str(team_id),
            created_by=str(user.id),
            status=ContentStatus.DRAFT
        )
        
        self.db.add(db_module)
        self.db.commit()
        self.db.refresh(db_module)
        
        # Log audit trail
        self.audit_logger.log_content_action(
            action=AuditActions.CREATE_MODULE,
            module_id=db_module.id,
            user=user,
            details={
                "title": module_data.title,
                "description": module_data.description,
                "team_id": team_id
            },
            field_changes={
                "title": {"before": None, "after": module_data.title},
                "description": {"before": None, "after": module_data.description},
                "status": {"before": None, "after": ContentStatus.DRAFT.value}
            }
        )
        
        return LearningModuleSchema.from_orm(db_module)

    def update_module(self, module_id: str, module_data: LearningModuleCreate, user: User) -> LearningModuleSchema:
        """Update an existing learning module"""
        # Get module and check permissions
        module = self.db.query(LearningModule).filter(LearningModule.id == str(module_id)).first()
        if not module:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module not found"
            )

        if not self._check_team_access(user, module.team_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to edit this module"
            )

        # Store old values for audit
        old_title = module.title
        old_description = module.description

        # Update module
        module.title = module_data.title
        module.description = module_data.description
        
        self.db.commit()
        self.db.refresh(module)
        
        # Log audit trail
        field_changes = {}
        if old_title != module_data.title:
            field_changes["title"] = {"before": old_title, "after": module_data.title}
        if old_description != module_data.description:
            field_changes["description"] = {"before": old_description, "after": module_data.description}
        
        if field_changes:
            self.audit_logger.log_content_action(
                action=AuditActions.UPDATE_MODULE,
                module_id=module.id,
                user=user,
                details={
                    "title": module_data.title,
                    "description": module_data.description
                },
                field_changes=field_changes
            )
        
        return LearningModuleSchema.from_orm(module)

    def get_module(self, module_id: str, user: User) -> LearningModuleSchema:
        """Get a specific learning module"""
        module = self.db.query(LearningModule).filter(LearningModule.id == str(module_id)).first()
        if not module:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module not found"
            )

        # Check team access (learners can view published modules)
        if not self._check_team_access(user, module.team_id, [TeamRole.LEARNER, TeamRole.CONTENT_AUTHOR, TeamRole.TEAM_ADMIN, TeamRole.PLATFORM_ADMIN]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to view this module"
            )

        return LearningModuleSchema.from_orm(module)

    def get_team_modules(self, team_id: str, user: User, skip: int = 0, limit: int = 100) -> List[LearningModuleSchema]:
        """Get all modules for a team"""
        if not self._check_team_access(user, str(team_id), [TeamRole.LEARNER, TeamRole.CONTENT_AUTHOR, TeamRole.TEAM_ADMIN, TeamRole.PLATFORM_ADMIN]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to view team modules"
            )

        modules = self.db.query(LearningModule).filter(
            LearningModule.team_id == str(team_id)
        ).offset(skip).limit(limit).all()
        
        return [LearningModuleSchema.from_orm(module) for module in modules]

    def create_page(self, module_id: str, page_data: ModulePageCreate, user: User) -> ModulePageSchema:
        """Create a new page in a module"""
        # Get module and check permissions
        module = self.db.query(LearningModule).filter(LearningModule.id == str(module_id)).first()
        if not module:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module not found"
            )

        if not self._check_team_access(user, module.team_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to edit this module"
            )

        # Create page
        db_page = ModulePage(
            module_id=str(module_id),
            title=page_data.title,
            content_json=page_data.content_json,
            order_index=page_data.order_index
        )
        
        self.db.add(db_page)
        self.db.commit()
        self.db.refresh(db_page)
        
        return ModulePageSchema.from_orm(db_page)

    def update_page(self, page_id: str, page_data: ModulePageCreate, user: User) -> ModulePageSchema:
        """Update an existing page"""
        # Get page and check permissions
        page = self.db.query(ModulePage).filter(ModulePage.id == str(page_id)).first()
        if not page:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Page not found"
            )

        module = self.db.query(LearningModule).filter(LearningModule.id == page.module_id).first()
        if not self._check_team_access(user, module.team_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to edit this page"
            )

        # Update page
        page.title = page_data.title
        page.content_json = page_data.content_json
        page.order_index = page_data.order_index
        
        self.db.commit()
        self.db.refresh(page)
        
        return ModulePageSchema.from_orm(page)

    def get_module_pages(self, module_id: str, user: User) -> List[ModulePageSchema]:
        """Get all pages for a module"""
        # Get module and check permissions
        module = self.db.query(LearningModule).filter(LearningModule.id == str(module_id)).first()
        if not module:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module not found"
            )

        if not self._check_team_access(user, module.team_id, [TeamRole.LEARNER, TeamRole.CONTENT_AUTHOR, TeamRole.TEAM_ADMIN, TeamRole.PLATFORM_ADMIN]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to view this module"
            )

        pages = self.db.query(ModulePage).filter(
            ModulePage.module_id == str(module_id)
        ).order_by(ModulePage.order_index).all()
        
        return [ModulePageSchema.from_orm(page) for page in pages]

    def delete_page(self, page_id: str, user: User) -> bool:
        """Delete a page"""
        # Get page and check permissions
        page = self.db.query(ModulePage).filter(ModulePage.id == str(page_id)).first()
        if not page:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Page not found"
            )

        module = self.db.query(LearningModule).filter(LearningModule.id == page.module_id).first()
        if not self._check_team_access(user, module.team_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to delete this page"
            )

        self.db.delete(page)
        self.db.commit()
        return True

    def publish_module(self, module_id: str, user: User) -> ModuleVersionSchema:
        """Publish a module, creating a new version"""
        # Get module and check permissions
        module = self.db.query(LearningModule).filter(LearningModule.id == str(module_id)).first()
        if not module:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module not found"
            )

        if not self._check_team_access(user, module.team_id, [TeamRole.CONTENT_AUTHOR, TeamRole.TEAM_ADMIN, TeamRole.PLATFORM_ADMIN]):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to publish this module"
            )

        # Get current pages for content hash
        pages = self.db.query(ModulePage).filter(
            ModulePage.module_id == str(module_id)
        ).order_by(ModulePage.order_index).all()
        
        if not pages:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot publish module without pages"
            )

        # Generate content hash
        pages_data = [
            {
                "title": page.title,
                "content_json": page.content_json,
                "order_index": page.order_index
            }
            for page in pages
        ]
        content_hash = self._generate_content_hash(pages_data)

        # Get next version number
        last_version = self.db.query(ModuleVersion).filter(
            ModuleVersion.module_id == str(module_id)
        ).order_by(desc(ModuleVersion.version_number)).first()
        
        version_number = (last_version.version_number + 1) if last_version else 1

        # Store old status for audit
        old_status = module.status

        # Create new version
        db_version = ModuleVersion(
            module_id=str(module_id),
            version_number=version_number,
            published_by=str(user.id),
            content_hash=content_hash
        )
        
        self.db.add(db_version)
        self.db.flush()  # Get the ID without committing

        # Update module status and published version
        module.status = ContentStatus.PUBLISHED
        module.published_version_id = db_version.id
        
        self.db.commit()
        self.db.refresh(db_version)
        
        # Log audit trail
        self.audit_logger.log_content_action(
            action=AuditActions.PUBLISH_MODULE,
            module_id=module.id,
            user=user,
            details={
                "version_number": version_number,
                "content_hash": content_hash,
                "pages_count": len(pages)
            },
            field_changes={
                "status": {"before": old_status.value, "after": ContentStatus.PUBLISHED.value},
                "published_version_id": {"before": module.published_version_id, "after": db_version.id}
            },
            version_created=db_version.id
        )
        
        return ModuleVersionSchema.from_orm(db_version)

    def get_module_versions(self, module_id: str, user: User) -> List[ModuleVersionSchema]:
        """Get all versions of a module"""
        # Get module and check permissions
        module = self.db.query(LearningModule).filter(LearningModule.id == str(module_id)).first()
        if not module:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module not found"
            )

        if not self._check_team_access(user, module.team_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to view module versions"
            )

        versions = self.db.query(ModuleVersion).filter(
            ModuleVersion.module_id == str(module_id)
        ).order_by(desc(ModuleVersion.version_number)).all()
        
        return [ModuleVersionSchema.from_orm(version) for version in versions]

    def preview_module(self, module_id: str, user: User) -> Dict[str, Any]:
        """Get module preview with current draft content"""
        # Get module and check permissions
        module = self.db.query(LearningModule).filter(LearningModule.id == str(module_id)).first()
        if not module:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module not found"
            )

        if not self._check_team_access(user, module.team_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions to preview this module"
            )

        # Get current pages
        pages = self.db.query(ModulePage).filter(
            ModulePage.module_id == str(module_id)
        ).order_by(ModulePage.order_index).all()

        return {
            "module": LearningModuleSchema.from_orm(module),
            "pages": [ModulePageSchema.from_orm(page) for page in pages],
            "is_preview": True
        }