"""
Service for managing training sessions and progress tracking
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from fastapi import HTTPException

from app.models.tracking import LearningSession, PageTimeEvent, SessionStatus
from app.models.progress import ModuleProgress, CompletionStatus, CompletionEvent
from app.models.content import LearningModule, ModulePage, ModuleVersion
from app.models.enrollment import ModuleAssignment, AssignmentStatus
from app.services.audit_service import AuditService


class TrainingSessionService:
    def __init__(self, db: Session):
        self.db = db
        self.audit_service = AuditService(db)

    def start_session(
        self,
        user_id: str,
        module_id: str,
        assignment_id: Optional[str] = None
    ) -> LearningSession:
        """Start a new learning session for a module"""
        
        # Get the module
        module = self.db.query(LearningModule).filter(LearningModule.id == module_id).first()
        if not module:
            raise HTTPException(status_code=404, detail="Module not found")
        
        # Get the published version of the module
        if not module.published_version_id:
            raise HTTPException(status_code=400, detail="Module has no published version")
        
        # Check if there's already an active session
        existing_session = self.db.query(LearningSession).filter(
            and_(
                LearningSession.user_id == user_id,
                LearningSession.module_version_id == module.published_version_id,
                LearningSession.status == SessionStatus.IN_PROGRESS
            )
        ).first()
        
        if existing_session:
            # Return existing session
            return existing_session
        
        # Create new session
        session = LearningSession(
            user_id=user_id,
            module_version_id=module.published_version_id,
            status=SessionStatus.IN_PROGRESS
        )
        
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        # Update assignment status if provided
        if assignment_id:
            assignment = self.db.query(ModuleAssignment).filter(
                ModuleAssignment.id == assignment_id
            ).first()
            if assignment and assignment.status == AssignmentStatus.ASSIGNED:
                assignment.status = AssignmentStatus.IN_PROGRESS
                assignment.started_at = datetime.now()
                self.db.commit()
        
        # Create or update module progress
        progress = self.db.query(ModuleProgress).filter(
            and_(
                ModuleProgress.user_id == user_id,
                ModuleProgress.module_id == module_id
            )
        ).first()
        
        if not progress:
            # Count total pages in the module
            total_pages = self.db.query(ModulePage).filter(
                ModulePage.module_id == module_id
            ).count()
            
            progress = ModuleProgress(
                user_id=user_id,
                module_id=module_id,
                total_pages=total_pages,
                status=CompletionStatus.IN_PROGRESS
            )
            self.db.add(progress)
        else:
            progress.status = CompletionStatus.IN_PROGRESS
        
        progress.last_accessed_at = datetime.now()
        self.db.commit()
        
        # Log session start event (simplified for now)
        # In a full implementation, you'd properly handle async audit logging
        # self.audit_service.log_action(...)
        
        return session

    def get_current_session(self, user_id: str, module_id: str) -> Optional[LearningSession]:
        """Get current active session for a module"""
        
        # Get the module to find its published version
        module = self.db.query(LearningModule).filter(LearningModule.id == module_id).first()
        if not module or not module.published_version_id:
            return None
        
        return self.db.query(LearningSession).filter(
            and_(
                LearningSession.user_id == user_id,
                LearningSession.module_version_id == module.published_version_id,
                LearningSession.status == SessionStatus.IN_PROGRESS
            )
        ).first()

    def end_session(self, session_id: str, user_id: str, total_time_seconds: int) -> None:
        """End a learning session"""
        
        session = self.db.query(LearningSession).filter(
            and_(
                LearningSession.id == session_id,
                LearningSession.user_id == user_id
            )
        ).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session.status = SessionStatus.COMPLETED
        session.completed_at = datetime.now()
        session.total_time_seconds = total_time_seconds
        
        self.db.commit()
        
        # Log session end event (simplified for now)
        # In a full implementation, you'd properly handle async audit logging
        # self.audit_service.log_action(...)

    def log_page_view(
        self,
        session_id: str,
        page_id: str,
        enter_at: datetime,
        exit_at: datetime,
        active_time_seconds: int,
        client_event_id: str,
        user_id: str
    ) -> None:
        """Log a page view event"""
        
        # Check if this event already exists (idempotency)
        existing_event = self.db.query(PageTimeEvent).filter(
            PageTimeEvent.client_event_id == client_event_id
        ).first()
        
        if existing_event:
            return  # Already logged
        
        # Verify session belongs to user
        session = self.db.query(LearningSession).filter(
            and_(
                LearningSession.id == session_id,
                LearningSession.user_id == user_id
            )
        ).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Create page time event
        page_event = PageTimeEvent(
            learning_session_id=session_id,
            page_version_id=page_id,  # In a real system, this would be the page version ID
            enter_at=enter_at,
            exit_at=exit_at,
            active_time_seconds=active_time_seconds,
            client_event_id=client_event_id
        )
        
        self.db.add(page_event)
        
        # Update session total time
        session.total_time_seconds += active_time_seconds
        
        # Update module progress
        self._update_module_progress_from_page_view(user_id, session, page_id, active_time_seconds)
        
        self.db.commit()

    def update_session_heartbeat(
        self,
        session_id: str,
        user_id: str,
        active_time_seconds: int
    ) -> None:
        """Update session with heartbeat data"""
        
        session = self.db.query(LearningSession).filter(
            and_(
                LearningSession.id == session_id,
                LearningSession.user_id == user_id
            )
        ).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session.total_time_seconds = active_time_seconds
        
        # Update module progress last accessed time
        progress = self.db.query(ModuleProgress).filter(
            and_(
                ModuleProgress.user_id == user_id,
                ModuleProgress.module_id == session.module_version.module_id
            )
        ).first()
        
        if progress:
            progress.last_accessed_at = datetime.now()
            progress.time_spent_seconds = active_time_seconds
        
        self.db.commit()

    def get_module_progress(self, user_id: str, module_id: str) -> ModuleProgress:
        """Get progress for a specific module"""
        
        progress = self.db.query(ModuleProgress).filter(
            and_(
                ModuleProgress.user_id == user_id,
                ModuleProgress.module_id == module_id
            )
        ).first()
        
        if not progress:
            # Create initial progress record
            total_pages = self.db.query(ModulePage).filter(
                ModulePage.module_id == module_id
            ).count()
            
            progress = ModuleProgress(
                user_id=user_id,
                module_id=module_id,
                total_pages=total_pages,
                status=CompletionStatus.NOT_STARTED
            )
            self.db.add(progress)
            self.db.commit()
            self.db.refresh(progress)
        
        return progress

    def update_module_progress(
        self,
        user_id: str,
        module_id: str,
        progress_data: Dict[str, Any]
    ) -> ModuleProgress:
        """Update progress for a specific module"""
        
        progress = self.get_module_progress(user_id, module_id)
        
        # Update allowed fields
        allowed_fields = [
            'completion_percentage', 'pages_completed', 'time_spent_seconds',
            'assessment_score', 'assessment_passed', 'status'
        ]
        
        for field, value in progress_data.items():
            if field in allowed_fields and hasattr(progress, field):
                setattr(progress, field, value)
        
        progress.updated_at = datetime.now()
        
        # Check if module is completed
        if progress.completion_percentage >= 100 and progress.status != CompletionStatus.COMPLETED:
            progress.status = CompletionStatus.COMPLETED
            progress.completed_at = datetime.now()
            
            # Update assignment status if exists
            assignment = self.db.query(ModuleAssignment).filter(
                and_(
                    ModuleAssignment.user_id == user_id,
                    ModuleAssignment.module_id == module_id,
                    ModuleAssignment.status.in_([AssignmentStatus.ASSIGNED, AssignmentStatus.IN_PROGRESS])
                )
            ).first()
            
            if assignment:
                assignment.status = AssignmentStatus.COMPLETED
                assignment.completed_at = datetime.now()
        
        self.db.commit()
        self.db.refresh(progress)
        
        return progress

    def _update_module_progress_from_page_view(
        self,
        user_id: str,
        session: LearningSession,
        page_id: str,
        active_time_seconds: int
    ) -> None:
        """Update module progress based on page view"""
        
        # Get module ID from session
        module_version = session.module_version if hasattr(session, 'module_version') else None
        if not module_version:
            module_version = self.db.query(ModuleVersion).filter(
                ModuleVersion.id == session.module_version_id
            ).first()
        
        if not module_version:
            return
        
        module_id = module_version.module_id
        
        # Get or create progress
        progress = self.db.query(ModuleProgress).filter(
            and_(
                ModuleProgress.user_id == user_id,
                ModuleProgress.module_id == module_id
            )
        ).first()
        
        if not progress:
            return
        
        # Update time spent
        progress.time_spent_seconds += active_time_seconds
        progress.last_accessed_at = datetime.now()
        
        # Count unique pages viewed in this session
        unique_pages_viewed = self.db.query(PageTimeEvent.page_version_id).filter(
            PageTimeEvent.learning_session_id == session.id
        ).distinct().count()
        
        # Update pages completed (assuming each page view counts as completion)
        progress.pages_completed = max(progress.pages_completed, unique_pages_viewed)
        
        # Calculate completion percentage
        if progress.total_pages > 0:
            progress.completion_percentage = (progress.pages_completed / progress.total_pages) * 100
        
        # Update status
        if progress.completion_percentage >= 100:
            progress.status = CompletionStatus.COMPLETED
        elif progress.completion_percentage > 0:
            progress.status = CompletionStatus.IN_PROGRESS

    def get_session_summary(self, session_id: str, user_id: str) -> Dict[str, Any]:
        """Get summary of a learning session"""
        
        session = self.db.query(LearningSession).filter(
            and_(
                LearningSession.id == session_id,
                LearningSession.user_id == user_id
            )
        ).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Get page views count
        page_views = self.db.query(PageTimeEvent).filter(
            PageTimeEvent.learning_session_id == session_id
        ).count()
        
        # Get module progress
        module_version = self.db.query(ModuleVersion).filter(
            ModuleVersion.id == session.module_version_id
        ).first()
        
        progress = None
        if module_version:
            progress = self.db.query(ModuleProgress).filter(
                and_(
                    ModuleProgress.user_id == user_id,
                    ModuleProgress.module_id == module_version.module_id
                )
            ).first()
        
        return {
            "session_id": session.id,
            "module_title": module_version.module.title if module_version else "Unknown",
            "total_time_seconds": session.total_time_seconds,
            "pages_viewed": page_views,
            "completion_percentage": progress.completion_percentage if progress else 0,
            "started_at": session.started_at,
            "last_activity": session.completed_at or session.started_at,
            "status": session.status
        }