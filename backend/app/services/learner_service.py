"""
Service for learner-specific functionality
Handles learner dashboard, progress tracking, and module access
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from fastapi import HTTPException, status
from uuid import UUID

from app.models.user import User, TeamRole, TeamMembership
from app.models.content import LearningModule, ModulePage, ModuleVersion
from app.models.assessment import Assessment
from app.models.tracking import AssessmentAttempt, AttemptStatus, LearningSession, PageTimeEvent
from app.models.progress import ModuleProgress, CompletionStatus
from app.models.enrollment import ModuleAssignment, AssignmentStatus
from app.schemas.learner import (
    LearnerDashboardData, 
    ModuleWithProgress, 
    LearningProgress,
    ModuleWithPages,
    AssessmentEligibility
)
from app.services.progress_service import ProgressService


class LearnerService:
    def __init__(self, db: Session):
        self.db = db
        self.progress_service = ProgressService(db)

    def get_learner_dashboard(self, user: User) -> LearnerDashboardData:
        """Get comprehensive dashboard data for a learner"""
        
        # Get assigned modules for this user
        assignments = self.db.query(ModuleAssignment).filter(
            ModuleAssignment.user_id == user.id
        ).all()
        
        if not assignments:
            # Return empty dashboard if user has no assignments
            return LearnerDashboardData(
                assigned_modules=[],
                recent_attempts=[],
                overall_progress={
                    "modules_completed": 0,
                    "total_modules": 0,
                    "total_time_spent": 0,
                    "average_score": 0.0
                }
            )
        
        # Get assigned modules
        assigned_modules = self.get_assigned_modules(user)
        
        # Get recent assessment attempts
        recent_attempts = self.db.query(AssessmentAttempt).filter(
            AssessmentAttempt.user_id == user.id
        ).order_by(AssessmentAttempt.started_at.desc()).limit(10).all()
        
        # Calculate overall progress
        overall_progress = self._calculate_overall_progress(user.id, assigned_modules, recent_attempts)
        
        return LearnerDashboardData(
            assigned_modules=assigned_modules,
            recent_attempts=recent_attempts,
            overall_progress=overall_progress
        )

    def get_assigned_modules(self, user: User) -> List[ModuleWithProgress]:
        """Get all modules assigned to the learner with their progress"""
        
        # Get modules assigned to this user
        assignments = self.db.query(ModuleAssignment).join(LearningModule).filter(
            and_(
                ModuleAssignment.user_id == user.id,
                LearningModule.status == "published",
                LearningModule.published_version_id.isnot(None)
            )
        ).all()
        
        result = []
        for assignment in assignments:
            module = assignment.module
            progress = self._get_module_progress(user.id, module.id)
            
            # Create module with progress using explicit field mapping
            module_with_progress = ModuleWithProgress(
                id=module.id,
                team_id=module.team_id,
                title=module.title,
                description=module.description,
                status=module.status,
                published_version_id=module.published_version_id,
                created_by=module.created_by,
                created_at=module.created_at,
                updated_at=module.updated_at,
                progress=progress
            )
            result.append(module_with_progress)
        
        return result

    def get_module_content(self, module_id: str, user: User) -> ModuleWithPages:
        """Get module content with pages for learner consumption"""
        
        # Get the module
        module = self.db.query(LearningModule).filter(LearningModule.id == module_id).first()
        if not module:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module not found"
            )
        
        # Check if user has access (has assignment for this module)
        assignment = self.db.query(ModuleAssignment).filter(
            and_(
                ModuleAssignment.user_id == user.id,
                ModuleAssignment.module_id == module_id
            )
        ).first()
        
        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Module not assigned to user"
            )
        
        # Check if module is published
        if module.status != "published" or not module.published_version_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module is not published"
            )
        
        # Get published version
        version = self.db.query(ModuleVersion).filter(
            ModuleVersion.id == module.published_version_id
        ).first()
        
        # Get pages for the published version
        pages = self.db.query(ModulePage).filter(
            and_(
                ModulePage.module_id == module_id,
                ModulePage.version_id == module.published_version_id
            )
        ).order_by(ModulePage.order_index).all()
        
        return ModuleWithPages(
            module=module,
            pages=pages,
            version=version
        )

    def get_module_progress(self, module_id: str, user: User) -> LearningProgress:
        """Get detailed progress for a specific module"""
        
        # Verify access
        module = self.db.query(LearningModule).filter(LearningModule.id == module_id).first()
        if not module or not self._check_learner_access(user, module.team_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        return self._get_module_progress(user.id, module_id)

    def get_module_assessment(self, module_id: str, user: User) -> Optional[Assessment]:
        """Get assessment associated with a module"""
        
        # Verify access to module
        module = self.db.query(LearningModule).filter(LearningModule.id == module_id).first()
        if not module or not self._check_learner_access(user, module.team_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Get published assessment for this module
        assessment = self.db.query(Assessment).filter(
            and_(
                Assessment.module_id == module_id,
                Assessment.status == "published"
            )
        ).first()
        
        return assessment

    def check_assessment_eligibility(self, assessment_id: str, user: User) -> AssessmentEligibility:
        """Check if user is eligible to take an assessment"""
        
        assessment = self.db.query(Assessment).filter(Assessment.id == assessment_id).first()
        if not assessment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assessment not found"
            )
        
        # Check access through module
        if assessment.module_id:
            module = self.db.query(LearningModule).filter(LearningModule.id == assessment.module_id).first()
            if not module or not self._check_learner_access(user, module.team_id):
                return AssessmentEligibility(
                    eligible=False,
                    reason="Access denied",
                    attempts_used=0,
                    max_attempts=assessment.max_attempts,
                    has_in_progress=False
                )
        
        # Get user's attempts for this assessment
        attempts = self.db.query(AssessmentAttempt).filter(
            and_(
                AssessmentAttempt.assessment_id == assessment_id,
                AssessmentAttempt.user_id == user.id
            )
        ).all()
        
        attempts_used = len(attempts)
        has_in_progress = any(attempt.status == AttemptStatus.IN_PROGRESS for attempt in attempts)
        in_progress_attempt_id = None
        
        if has_in_progress:
            in_progress_attempt = next(
                (attempt for attempt in attempts if attempt.status == AttemptStatus.IN_PROGRESS),
                None
            )
            if in_progress_attempt:
                in_progress_attempt_id = str(in_progress_attempt.id)
        
        # Check if user has exceeded max attempts
        if attempts_used >= assessment.max_attempts and not has_in_progress:
            return AssessmentEligibility(
                eligible=False,
                reason=f"Maximum attempts ({assessment.max_attempts}) exceeded",
                attempts_used=attempts_used,
                max_attempts=assessment.max_attempts,
                has_in_progress=has_in_progress,
                in_progress_attempt_id=in_progress_attempt_id
            )
        
        return AssessmentEligibility(
            eligible=True,
            attempts_used=attempts_used,
            max_attempts=assessment.max_attempts,
            has_in_progress=has_in_progress,
            in_progress_attempt_id=in_progress_attempt_id
        )

    def get_assessment_history(self, user: User) -> List[AssessmentAttempt]:
        """Get user's assessment attempt history"""
        
        return self.db.query(AssessmentAttempt).filter(
            AssessmentAttempt.user_id == user.id
        ).order_by(AssessmentAttempt.started_at.desc()).all()

    def get_module_assessment_history(self, module_id: str, user: User) -> List[AssessmentAttempt]:
        """Get user's assessment attempts for a specific module"""
        
        # Verify access
        module = self.db.query(LearningModule).filter(LearningModule.id == module_id).first()
        if not module or not self._check_learner_access(user, module.team_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Get assessment for this module
        assessment = self.db.query(Assessment).filter(
            Assessment.module_id == module_id
        ).first()
        
        if not assessment:
            return []
        
        return self.db.query(AssessmentAttempt).filter(
            and_(
                AssessmentAttempt.assessment_id == assessment.id,
                AssessmentAttempt.user_id == user.id
            )
        ).order_by(AssessmentAttempt.started_at.desc()).all()

    def _get_module_progress(self, user_id: str, module_id: str) -> LearningProgress:
        """Calculate progress for a specific module using the new progress system"""
        
        # Use the progress service to get or calculate progress
        progress = self.progress_service.get_user_module_progress(user_id, module_id)
        if not progress:
            progress = self.progress_service.calculate_user_module_progress(user_id, module_id)
        
        # Convert to LearningProgress schema format
        return LearningProgress(
            module_id=progress.module_id,
            user_id=progress.user_id,
            completion_percentage=progress.completion_percentage,
            pages_completed=progress.pages_completed,
            total_pages=progress.total_pages,
            time_spent_seconds=progress.time_spent_seconds,
            last_accessed_at=progress.last_accessed_at,
            completed_at=progress.completed_at,
            status=progress.status.value if isinstance(progress.status, CompletionStatus) else progress.status
        )

    def _calculate_overall_progress(self, user_id: str, modules: List[ModuleWithProgress], attempts: List[AssessmentAttempt]) -> Dict[str, Any]:
        """Calculate overall progress statistics"""
        
        total_modules = len(modules)
        completed_modules = sum(1 for module in modules if module.progress.status == "completed")
        
        total_time_spent = sum(module.progress.time_spent_seconds for module in modules)
        
        # Calculate average score from submitted attempts
        submitted_attempts = [attempt for attempt in attempts if attempt.status == AttemptStatus.SUBMITTED and attempt.score_percentage is not None]
        average_score = sum(attempt.score_percentage for attempt in submitted_attempts) / len(submitted_attempts) if submitted_attempts else 0.0
        
        return {
            "modules_completed": completed_modules,
            "total_modules": total_modules,
            "total_time_spent": total_time_spent,
            "average_score": average_score
        }

    def _check_learner_access(self, user: User, team_id: str) -> bool:
        """Check if user has learner access to a team's content"""
        
        membership = self.db.query(TeamMembership).filter(
            and_(
                TeamMembership.user_id == user.id,
                TeamMembership.team_id == team_id,
                TeamMembership.role.in_([TeamRole.LEARNER, TeamRole.CONTENT_AUTHOR, TeamRole.TEAM_ADMIN, TeamRole.PLATFORM_ADMIN])
            )
        ).first()
        
        return membership is not None