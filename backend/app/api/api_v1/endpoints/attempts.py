from fastapi import APIRouter, Depends, HTTPException, status, Request, Header
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.db.session import get_db
from app.core.auth import get_current_user, get_current_team_user, TeamUser
from app.services.attempt_service import AttemptService
from app.schemas.attempt import (
    AssessmentEligibility, AssessmentSession, AnswerSubmission, 
    AnswerResult, AttemptResult, AssessmentAttempt
)
from app.core.rate_limiting import create_endpoint_rate_limit
from app.core.assessment_security import security_manager

router = APIRouter()


def get_attempt_service(db: Session = Depends(get_db)) -> AttemptService:
    return AttemptService(db)


@router.get("/assessments/{assessment_id}/eligibility", response_model=AssessmentEligibility)
def check_assessment_eligibility(
    assessment_id: UUID,
    current_user = Depends(get_current_user),
    service: AttemptService = Depends(get_attempt_service)
):
    """Check if the current user is eligible to start an assessment attempt"""
    return service.check_assessment_eligibility(assessment_id, current_user.id)


@router.post("/assessments/{assessment_id}/start", response_model=AssessmentSession)
@create_endpoint_rate_limit(max_requests=10, window_seconds=300, block_duration=600)  # 10 starts per 5 minutes, 10min block
async def start_assessment_attempt(
    request: Request,
    assessment_id: UUID,
    current_user = Depends(get_current_user),
    service: AttemptService = Depends(get_attempt_service),
    db: Session = Depends(get_db)
):
    """Start a new assessment attempt or resume an existing one"""
    # Security validation
    eligibility = security_manager.validate_attempt_eligibility(
        db, str(current_user.id), str(assessment_id)
    )
    
    if not eligibility["can_start"] and "existing_attempt" not in eligibility:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=eligibility.get("message", "Cannot start assessment attempt")
        )
    
    # Check for concurrent attempts
    if security_manager.check_concurrent_attempts(db, str(current_user.id), str(assessment_id)):
        security_manager.log_security_event(
            db, "concurrent_attempt_detected", "", str(current_user.id),
            {"assessment_id": str(assessment_id)}
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Multiple concurrent attempts detected"
        )
    
    session = service.start_assessment_attempt(assessment_id, current_user.id)
    
    # Generate secure session token
    session_token = security_manager.generate_session_token(
        str(session.attempt_id), str(current_user.id)
    )
    
    # Add session token to response
    session_dict = session.model_dump()
    session_dict["session_token"] = session_token
    
    return session_dict


@router.get("/{attempt_id}/session", response_model=AssessmentSession)
def get_assessment_session(
    attempt_id: UUID,
    current_user = Depends(get_current_user),
    service: AttemptService = Depends(get_attempt_service)
):
    """Get current assessment session details"""
    return service.get_assessment_session(attempt_id, current_user.id)


@router.post("/{attempt_id}/answers", response_model=AnswerResult)
@create_endpoint_rate_limit(max_requests=1, window_seconds=2, block_duration=300)  # 1 answer per 2 seconds, 5min block
async def submit_answer(
    request: Request,
    attempt_id: UUID,
    answer_submission: AnswerSubmission,
    current_user = Depends(get_current_user),
    service: AttemptService = Depends(get_attempt_service),
    db: Session = Depends(get_db),
    x_session_token: Optional[str] = Header(None)
):
    """Submit an answer for a specific question in an attempt"""
    if not x_session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session token required"
        )
    
    # Validate answer submission with security checks
    validation_result = security_manager.validate_answer_submission(
        db, str(attempt_id), str(answer_submission.question_id),
        answer_submission.model_dump(), x_session_token, str(current_user.id)
    )
    
    # Submit the answer
    result = service.submit_answer(attempt_id, current_user.id, answer_submission)
    
    # Log the submission for audit
    security_manager.log_security_event(
        db, "answer_submitted", str(attempt_id), str(current_user.id),
        {
            "question_id": str(answer_submission.question_id),
            "time_spent": answer_submission.time_spent_seconds
        }
    )
    
    return result


@router.post("/{attempt_id}/submit", response_model=AttemptResult)
@create_endpoint_rate_limit(max_requests=1, window_seconds=10, block_duration=300)  # 1 submission per 10 seconds, 5min block
async def submit_assessment(
    request: Request,
    attempt_id: UUID,
    current_user = Depends(get_current_user),
    service: AttemptService = Depends(get_attempt_service),
    db: Session = Depends(get_db),
    x_session_token: Optional[str] = Header(None)
):
    """Submit an assessment attempt and get the results"""
    if not x_session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session token required"
        )
    
    # Verify session token
    if not security_manager.verify_session_token(x_session_token, str(attempt_id), str(current_user.id)):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session token"
        )
    
    # Get attempt for timing analysis
    from app.models.tracking import AssessmentAttempt
    attempt = db.query(AssessmentAttempt).filter(
        AssessmentAttempt.id == attempt_id,
        AssessmentAttempt.user_id == current_user.id
    ).first()
    
    if not attempt:
        raise HTTPException(status_code=404, detail="Assessment attempt not found")
    
    # Analyze timing patterns for suspicious behavior
    # This would typically get question times from the attempt answers
    question_times = []  # In a real implementation, extract from attempt answers
    
    if question_times:
        warnings = security_manager.detect_suspicious_timing(attempt, question_times)
        if warnings:
            security_manager.log_security_event(
                db, "suspicious_timing_detected", str(attempt_id), str(current_user.id),
                {"warnings": warnings}
            )
    
    # Submit the assessment
    result = service.finalize_attempt(attempt_id, current_user.id)
    
    # Log the final submission
    security_manager.log_security_event(
        db, "assessment_submitted", str(attempt_id), str(current_user.id),
        {
            "score": result.score_percentage,
            "passed": result.passed,
            "total_time": result.total_time_seconds
        }
    )
    
    return result


@router.get("/assessments/{assessment_id}/attempts", response_model=List[AssessmentAttempt])
def get_user_attempts(
    assessment_id: UUID,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AttemptService = Depends(get_attempt_service)
):
    """Get all attempts by the current user for a specific assessment"""
    return service.get_user_attempts(assessment_id, current_user.user_id)