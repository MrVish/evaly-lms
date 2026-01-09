"""
Assessment security measures to prevent cheating and ensure integrity.
"""
import hashlib
import hmac
import time
import secrets
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
import logging

from app.models.tracking import AssessmentAttempt
from app.models.answer import AttemptAnswer
from app.models.assessment import Assessment, Question
from app.core.config import settings

logger = logging.getLogger(__name__)


class AssessmentSecurityManager:
    """Manages security measures for assessments to prevent cheating."""
    
    def __init__(self):
        self.secret_key = settings.SECRET_KEY.encode()
    
    def generate_session_token(self, attempt_id: str, user_id: str) -> str:
        """Generate a secure session token for an assessment attempt."""
        timestamp = str(int(time.time()))
        data = f"{attempt_id}:{user_id}:{timestamp}"
        
        signature = hmac.new(
            self.secret_key,
            data.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return f"{data}:{signature}"
    
    def verify_session_token(self, token: str, attempt_id: str, user_id: str) -> bool:
        """Verify the session token for an assessment attempt."""
        try:
            parts = token.split(":")
            if len(parts) != 4:
                return False
            
            token_attempt_id, token_user_id, timestamp, signature = parts
            
            # Verify IDs match
            if token_attempt_id != attempt_id or token_user_id != user_id:
                return False
            
            # Verify signature
            data = f"{token_attempt_id}:{token_user_id}:{timestamp}"
            expected_signature = hmac.new(
                self.secret_key,
                data.encode(),
                hashlib.sha256
            ).hexdigest()
            
            if not hmac.compare_digest(signature, expected_signature):
                return False
            
            # Check if token is not too old (24 hours max)
            token_time = int(timestamp)
            if time.time() - token_time > 86400:
                return False
            
            return True
            
        except (ValueError, TypeError):
            return False
    
    def generate_question_hash(self, question_id: str, attempt_id: str) -> str:
        """Generate a hash for question integrity verification."""
        data = f"{question_id}:{attempt_id}:{settings.SECRET_KEY}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]
    
    def verify_question_hash(self, question_id: str, attempt_id: str, provided_hash: str) -> bool:
        """Verify question hash to ensure question integrity."""
        expected_hash = self.generate_question_hash(question_id, attempt_id)
        return hmac.compare_digest(expected_hash, provided_hash)
    
    def detect_suspicious_timing(
        self, 
        attempt: AssessmentAttempt, 
        question_times: List[Tuple[str, int]]
    ) -> List[str]:
        """Detect suspicious timing patterns that might indicate cheating."""
        warnings = []
        
        # Check for extremely fast answers (less than 5 seconds per question)
        fast_answers = [
            q_id for q_id, time_spent in question_times 
            if time_spent < 5
        ]
        
        if len(fast_answers) > len(question_times) * 0.3:  # More than 30% fast answers
            warnings.append("Unusually fast answer pattern detected")
        
        # Check for uniform timing (might indicate automated responses)
        if len(question_times) > 3:
            times = [time_spent for _, time_spent in question_times]
            avg_time = sum(times) / len(times)
            variance = sum((t - avg_time) ** 2 for t in times) / len(times)
            
            if variance < 2:  # Very low variance in timing
                warnings.append("Uniform timing pattern detected")
        
        # Check total time vs expected time
        total_time = sum(time_spent for _, time_spent in question_times)
        expected_min_time = len(question_times) * 10  # 10 seconds per question minimum
        
        if total_time < expected_min_time:
            warnings.append("Total time significantly below expected minimum")
        
        return warnings
    
    def validate_answer_submission(
        self,
        db: Session,
        attempt_id: str,
        question_id: str,
        answer_data: Dict[str, Any],
        session_token: str,
        user_id: str
    ) -> Dict[str, Any]:
        """Validate answer submission with security checks."""
        
        # Verify session token
        if not self.verify_session_token(session_token, attempt_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid session token"
            )
        
        # Get attempt and verify it's active
        attempt = db.query(AssessmentAttempt).filter(
            AssessmentAttempt.id == attempt_id,
            AssessmentAttempt.user_id == user_id
        ).first()
        
        if not attempt:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assessment attempt not found"
            )
        
        if attempt.status != "in_progress":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assessment attempt is not active"
            )
        
        # Check if attempt has expired
        if attempt.expires_at and datetime.utcnow() > attempt.expires_at:
            attempt.status = "expired"
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assessment attempt has expired"
            )
        
        # Verify question belongs to this assessment
        assessment = db.query(Assessment).filter(
            Assessment.id == attempt.assessment_id
        ).first()
        
        question = db.query(Question).filter(
            Question.id == question_id
        ).first()
        
        if not question or question.bank_id not in [
            bank.id for bank in assessment.question_banks
        ]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Question not found in this assessment"
            )
        
        # Check if answer was already submitted for this question
        existing_answer = db.query(AttemptAnswer).filter(
            AttemptAnswer.attempt_id == attempt_id,
            AttemptAnswer.question_id == question_id
        ).first()
        
        if existing_answer:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Answer already submitted for this question"
            )
        
        # Validate answer format based on question type
        self._validate_answer_format(question, answer_data)
        
        return {
            "attempt": attempt,
            "question": question,
            "assessment": assessment
        }
    
    def _validate_answer_format(self, question: Question, answer_data: Dict[str, Any]):
        """Validate answer format based on question type."""
        question_type = question.type
        
        if question_type == "mcq_single":
            if "selected_option" not in answer_data:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Selected option is required for single choice questions"
                )
            
            # Verify the selected option exists for this question
            valid_options = [opt.id for opt in question.options]
            if answer_data["selected_option"] not in valid_options:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid option selected"
                )
        
        elif question_type == "mcq_multiple":
            if "selected_options" not in answer_data or not isinstance(answer_data["selected_options"], list):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Selected options list is required for multiple choice questions"
                )
            
            # Verify all selected options exist for this question
            valid_options = [opt.id for opt in question.options]
            for option_id in answer_data["selected_options"]:
                if option_id not in valid_options:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Invalid option selected"
                    )
        
        elif question_type == "true_false":
            if "answer" not in answer_data or answer_data["answer"] not in [True, False]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="True/False answer is required"
                )
    
    def log_security_event(
        self,
        db: Session,
        event_type: str,
        attempt_id: str,
        user_id: str,
        details: Dict[str, Any]
    ):
        """Log security events for audit purposes."""
        logger.warning(
            f"Security event: {event_type} for attempt {attempt_id} by user {user_id}. "
            f"Details: {details}"
        )
        
        # In a production system, you might want to store these in a dedicated security log table
        # For now, we'll rely on application logging
    
    def check_concurrent_attempts(self, db: Session, user_id: str, assessment_id: str) -> bool:
        """Check if user has concurrent attempts on the same assessment."""
        from app.models.tracking import AttemptStatus
        active_attempts = db.query(AssessmentAttempt).filter(
            AssessmentAttempt.user_id == user_id,
            AssessmentAttempt.assessment_id == assessment_id,
            AssessmentAttempt.status == AttemptStatus.IN_PROGRESS
        ).count()
        
        return active_attempts > 1
    
    def validate_attempt_eligibility(
        self,
        db: Session,
        user_id: str,
        assessment_id: str
    ) -> Dict[str, Any]:
        """Validate if user is eligible to start a new attempt."""
        
        # Get assessment details
        assessment = db.query(Assessment).filter(
            Assessment.id == assessment_id
        ).first()
        
        if not assessment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Assessment not found"
            )
        
        # Check if assessment is published
        from app.models.content import ContentStatus
        if assessment.status != ContentStatus.PUBLISHED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assessment is not available"
            )
        
        # Check existing attempts
        existing_attempts = db.query(AssessmentAttempt).filter(
            AssessmentAttempt.user_id == user_id,
            AssessmentAttempt.assessment_id == assessment_id
        ).all()
        
        # Check for active attempts
        from app.models.tracking import AttemptStatus
        active_attempts = [
            attempt for attempt in existing_attempts 
            if attempt.status == AttemptStatus.IN_PROGRESS
        ]
        
        if active_attempts:
            # Return the existing active attempt
            return {
                "can_start": False,
                "existing_attempt": active_attempts[0],
                "message": "You have an active attempt. Please complete or abandon it first."
            }
        
        # Check attempt limits
        completed_attempts = [
            attempt for attempt in existing_attempts 
            if attempt.status in [AttemptStatus.SUBMITTED, AttemptStatus.EXPIRED]
        ]
        
        if len(completed_attempts) >= assessment.max_attempts:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum number of attempts reached"
            )
        
        return {
            "can_start": True,
            "attempts_used": len(completed_attempts),
            "max_attempts": assessment.max_attempts
        }


# Global security manager instance
security_manager = AssessmentSecurityManager()


def require_valid_session(attempt_id: str, user_id: str):
    """Dependency to require valid assessment session."""
    def session_validator(session_token: str = None):
        if not session_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session token required"
            )
        
        if not security_manager.verify_session_token(session_token, attempt_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired session token"
            )
        
        return session_token
    
    return session_validator