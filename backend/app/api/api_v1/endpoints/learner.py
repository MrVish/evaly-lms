"""
API endpoints for learner functionality
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.session import get_db
from app.core.auth import get_current_active_user
from app.models.user import User
from app.services.learner_service import LearnerService
from app.schemas.learner import (
    LearnerDashboardData,
    ModuleWithProgress,
    ModuleWithPages,
    LearningProgress,
    AssessmentEligibility
)
from app.schemas.assessment import Assessment
from app.schemas.attempt import AssessmentAttempt

router = APIRouter()


def get_learner_service(db: Session = Depends(get_db)) -> LearnerService:
    return LearnerService(db)


@router.get("/dashboard", response_model=LearnerDashboardData)
def get_learner_dashboard(
    current_user: User = Depends(get_current_active_user),
    service: LearnerService = Depends(get_learner_service)
):
    """Get comprehensive dashboard data for the current learner"""
    return service.get_learner_dashboard(current_user)


@router.get("/modules", response_model=List[ModuleWithProgress])
def get_assigned_modules(
    current_user: User = Depends(get_current_active_user),
    service: LearnerService = Depends(get_learner_service)
):
    """Get all modules assigned to the current learner"""
    return service.get_assigned_modules(current_user)


@router.get("/modules/{module_id}/progress", response_model=LearningProgress)
def get_module_progress(
    module_id: str,
    current_user: User = Depends(get_current_active_user),
    service: LearnerService = Depends(get_learner_service)
):
    """Get detailed progress for a specific module"""
    return service.get_module_progress(module_id, current_user)


@router.get("/modules/{module_id}/attempts", response_model=List[AssessmentAttempt])
def get_module_assessment_history(
    module_id: str,
    current_user: User = Depends(get_current_active_user),
    service: LearnerService = Depends(get_learner_service)
):
    """Get assessment attempt history for a specific module"""
    return service.get_module_assessment_history(module_id, current_user)


@router.get("/attempts/history", response_model=List[AssessmentAttempt])
def get_assessment_history(
    current_user: User = Depends(get_current_active_user),
    service: LearnerService = Depends(get_learner_service)
):
    """Get complete assessment attempt history for the current learner"""
    return service.get_assessment_history(current_user)


# Content access endpoints
@router.get("/content/modules/{module_id}/published", response_model=ModuleWithPages)
def get_published_module_content(
    module_id: str,
    current_user: User = Depends(get_current_active_user),
    service: LearnerService = Depends(get_learner_service)
):
    """Get published module content for learner consumption"""
    return service.get_module_content(module_id, current_user)


# Assessment access endpoints  
@router.get("/assessments/module/{module_id}", response_model=Optional[Assessment])
def get_module_assessment(
    module_id: str,
    current_user: User = Depends(get_current_active_user),
    service: LearnerService = Depends(get_learner_service)
):
    """Get assessment associated with a module"""
    return service.get_module_assessment(module_id, current_user)


@router.get("/assessments/{assessment_id}/eligibility", response_model=AssessmentEligibility)
def check_assessment_eligibility(
    assessment_id: str,
    current_user: User = Depends(get_current_active_user),
    service: LearnerService = Depends(get_learner_service)
):
    """Check if the current user is eligible to take an assessment"""
    return service.check_assessment_eligibility(assessment_id, current_user)