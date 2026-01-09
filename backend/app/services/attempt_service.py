from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, func, desc
from fastapi import HTTPException
from uuid import UUID
import uuid
import random
from datetime import datetime, timezone

from app.models.assessment import Assessment, Question, QuestionOption, QuestionBank, assessment_question_banks
from app.models.tracking import AssessmentAttempt, AttemptStatus
from app.models.answer import AttemptAnswer
from app.models.content import ContentStatus
from app.schemas.attempt import (
    AssessmentEligibility, AssessmentSession, SessionQuestion, SessionQuestionOption,
    AnswerSubmission, AnswerResult, AttemptResult, RandomizationConfig
)


class AttemptService:
    def __init__(self, db: Session):
        self.db = db

    def check_assessment_eligibility(self, assessment_id: UUID, user_id: UUID) -> AssessmentEligibility:
        """Check if a user is eligible to start a new assessment attempt"""
        # Get assessment
        assessment = self.db.query(Assessment).filter(Assessment.id == str(assessment_id)).first()
        if not assessment:
            raise HTTPException(status_code=404, detail="Assessment not found")
        
        if assessment.status != ContentStatus.PUBLISHED:
            return AssessmentEligibility(
                eligible=False,
                reason="Assessment is not published",
                attempts_used=0,
                max_attempts=assessment.max_attempts,
                has_in_progress=False
            )

        # Check existing attempts
        attempts = self.db.query(AssessmentAttempt).filter(
            and_(
                AssessmentAttempt.assessment_id == str(assessment_id),
                AssessmentAttempt.user_id == str(user_id)
            )
        ).order_by(desc(AssessmentAttempt.attempt_number)).all()

        attempts_used = len(attempts)
        
        # Check for in-progress attempt
        in_progress_attempt = None
        for attempt in attempts:
            if attempt.status == AttemptStatus.IN_PROGRESS:
                in_progress_attempt = attempt
                break

        if in_progress_attempt:
            return AssessmentEligibility(
                eligible=True,  # Can resume existing attempt
                reason="Resume existing attempt",
                attempts_used=attempts_used,
                max_attempts=assessment.max_attempts,
                has_in_progress=True,
                in_progress_attempt_id=UUID(in_progress_attempt.id)
            )

        # Check if max attempts reached
        if attempts_used >= assessment.max_attempts:
            return AssessmentEligibility(
                eligible=False,
                reason="Maximum attempts reached",
                attempts_used=attempts_used,
                max_attempts=assessment.max_attempts,
                has_in_progress=False
            )

        return AssessmentEligibility(
            eligible=True,
            reason="Can start new attempt",
            attempts_used=attempts_used,
            max_attempts=assessment.max_attempts,
            has_in_progress=False
        )

    def start_assessment_attempt(self, assessment_id: UUID, user_id: UUID) -> AssessmentSession:
        """Start a new assessment attempt or resume existing one"""
        eligibility = self.check_assessment_eligibility(assessment_id, user_id)
        
        if not eligibility.eligible:
            raise HTTPException(status_code=400, detail=eligibility.reason)

        # If there's an in-progress attempt, resume it
        if eligibility.has_in_progress:
            return self._resume_assessment_attempt(eligibility.in_progress_attempt_id, user_id)

        # Create new attempt
        return self._create_new_attempt(assessment_id, user_id, eligibility.attempts_used + 1)

    def _resume_assessment_attempt(self, attempt_id: UUID, user_id: UUID) -> AssessmentSession:
        """Resume an existing in-progress attempt"""
        attempt = self.db.query(AssessmentAttempt).filter(
            and_(
                AssessmentAttempt.id == str(attempt_id),
                AssessmentAttempt.user_id == str(user_id),
                AssessmentAttempt.status == AttemptStatus.IN_PROGRESS
            )
        ).first()

        if not attempt:
            raise HTTPException(status_code=404, detail="In-progress attempt not found")

        # Get assessment details
        assessment = self.db.query(Assessment).filter(Assessment.id == attempt.assessment_id).first()
        
        # Get existing answers
        existing_answers = self.db.query(AttemptAnswer).filter(
            AttemptAnswer.attempt_id == str(attempt_id)
        ).all()

        # Get the questions that were selected for this attempt
        question_ids = [answer.question_id for answer in existing_answers]
        questions = self.db.query(Question).filter(Question.id.in_(question_ids)).all()

        # Build session questions with existing answers
        session_questions = []
        answer_map = {answer.question_id: answer for answer in existing_answers}
        
        for question in questions:
            answer = answer_map.get(question.id)
            session_question = SessionQuestion(
                id=UUID(question.id),
                type=question.type.value,
                prompt=question.prompt,
                options=[
                    SessionQuestionOption(
                        id=UUID(option.id),
                        option_text=option.option_text,
                        order_index=option.order_index
                    )
                    for option in sorted(question.options, key=lambda x: x.order_index)
                ],
                answered=answer is not None,
                selected_options=[UUID(opt_id) for opt_id in answer.selected_options] if answer else []
            )
            session_questions.append(session_question)

        return AssessmentSession(
            attempt_id=UUID(attempt.id),
            assessment_id=UUID(assessment.id),
            assessment_title=assessment.title,
            max_attempts=assessment.max_attempts,
            attempt_number=attempt.attempt_number,
            time_limit_seconds=assessment.time_limit_seconds,
            pass_percentage=assessment.pass_percentage,
            questions=session_questions,
            status=attempt.status,
            started_at=attempt.started_at,
            total_time_seconds=attempt.total_time_seconds
        )

    def _create_new_attempt(self, assessment_id: UUID, user_id: UUID, attempt_number: int) -> AssessmentSession:
        """Create a new assessment attempt with randomized questions"""
        # Get assessment
        assessment = self.db.query(Assessment).filter(Assessment.id == str(assessment_id)).first()
        
        # Create attempt record
        attempt = AssessmentAttempt(
            assessment_id=str(assessment_id),
            user_id=str(user_id),
            attempt_number=attempt_number,
            status=AttemptStatus.IN_PROGRESS
        )
        self.db.add(attempt)
        self.db.flush()  # Get the attempt ID

        # Generate randomized questions
        questions = self._randomize_questions(assessment)
        
        # Create placeholder answers for all questions (to track which questions were selected)
        for question in questions:
            placeholder_answer = AttemptAnswer(
                attempt_id=attempt.id,
                question_id=question.id,
                selected_options=[],  # Empty initially
                is_correct=None
            )
            self.db.add(placeholder_answer)

        self.db.commit()
        self.db.refresh(attempt)

        # Build session questions
        session_questions = []
        for question in questions:
            # Shuffle options if configured
            options = list(question.options)
            randomization_config = assessment.randomization_config or {}
            if randomization_config.get('shuffle_options', True):
                random.shuffle(options)
            
            session_question = SessionQuestion(
                id=UUID(question.id),
                type=question.type.value,
                prompt=question.prompt,
                options=[
                    SessionQuestionOption(
                        id=UUID(option.id),
                        option_text=option.option_text,
                        order_index=i  # Use new shuffled order
                    )
                    for i, option in enumerate(options)
                ],
                answered=False,
                selected_options=[]
            )
            session_questions.append(session_question)

        return AssessmentSession(
            attempt_id=UUID(attempt.id),
            assessment_id=UUID(assessment.id),
            assessment_title=assessment.title,
            max_attempts=assessment.max_attempts,
            attempt_number=attempt.attempt_number,
            time_limit_seconds=assessment.time_limit_seconds,
            pass_percentage=assessment.pass_percentage,
            questions=session_questions,
            status=attempt.status,
            started_at=attempt.started_at,
            total_time_seconds=attempt.total_time_seconds
        )

    def _randomize_questions(self, assessment: Assessment) -> List[Question]:
        """Select and randomize questions from question banks"""
        selected_questions = []
        
        # Get question bank associations
        bank_associations = self.db.execute(
            assessment_question_banks.select().where(
                assessment_question_banks.c.assessment_id == assessment.id
            )
        ).fetchall()

        for association in bank_associations:
            bank_id = association.question_bank_id
            questions_to_select = association.questions_to_select
            
            # Get all questions from this bank
            available_questions = self.db.query(Question).filter(
                Question.bank_id == bank_id
            ).all()
            
            if len(available_questions) < questions_to_select:
                raise HTTPException(
                    status_code=400,
                    detail=f"Not enough questions in question bank. Need {questions_to_select}, have {len(available_questions)}"
                )
            
            # Randomly select questions
            selected_from_bank = random.sample(available_questions, questions_to_select)
            selected_questions.extend(selected_from_bank)

        # Shuffle the final question order if configured
        randomization_config = assessment.randomization_config or {}
        if randomization_config.get('shuffle_questions', True):
            random.shuffle(selected_questions)

        return selected_questions

    def submit_answer(self, attempt_id: UUID, user_id: UUID, answer_submission: AnswerSubmission) -> AnswerResult:
        """Submit an answer for a specific question in an attempt"""
        # Verify attempt exists and belongs to user
        attempt = self.db.query(AssessmentAttempt).filter(
            and_(
                AssessmentAttempt.id == str(attempt_id),
                AssessmentAttempt.user_id == str(user_id),
                AssessmentAttempt.status == AttemptStatus.IN_PROGRESS
            )
        ).first()

        if not attempt:
            raise HTTPException(status_code=404, detail="Active attempt not found")

        # Verify question belongs to this attempt
        existing_answer = self.db.query(AttemptAnswer).filter(
            and_(
                AttemptAnswer.attempt_id == str(attempt_id),
                AttemptAnswer.question_id == str(answer_submission.question_id)
            )
        ).first()

        if not existing_answer:
            raise HTTPException(status_code=400, detail="Question not part of this attempt")

        # Validate selected options exist for this question
        question = self.db.query(Question).filter(Question.id == str(answer_submission.question_id)).first()
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        valid_option_ids = {option.id for option in question.options}
        for selected_id in answer_submission.selected_options:
            if str(selected_id) not in valid_option_ids:
                raise HTTPException(status_code=400, detail=f"Invalid option ID: {selected_id}")

        # Update the answer
        existing_answer.selected_options = [str(opt_id) for opt_id in answer_submission.selected_options]
        existing_answer.answered_at = datetime.now(timezone.utc)
        
        self.db.commit()

        return AnswerResult(
            success=True,
            message="Answer submitted successfully"
        )

    def finalize_attempt(self, attempt_id: UUID, user_id: UUID) -> AttemptResult:
        """Finalize an attempt and calculate the score"""
        # Verify attempt exists and belongs to user
        attempt = self.db.query(AssessmentAttempt).filter(
            and_(
                AssessmentAttempt.id == str(attempt_id),
                AssessmentAttempt.user_id == str(user_id),
                AssessmentAttempt.status == AttemptStatus.IN_PROGRESS
            )
        ).first()

        if not attempt:
            raise HTTPException(status_code=404, detail="Active attempt not found")

        # Get assessment details
        assessment = self.db.query(Assessment).filter(Assessment.id == attempt.assessment_id).first()

        # Get all answers for this attempt
        answers = self.db.query(AttemptAnswer).filter(
            AttemptAnswer.attempt_id == str(attempt_id)
        ).all()

        # Grade each answer
        total_questions = len(answers)
        correct_answers = 0

        for answer in answers:
            if not answer.selected_options:  # Skip unanswered questions
                answer.is_correct = False
                continue

            # Get question and correct options
            question = self.db.query(Question).filter(Question.id == answer.question_id).first()
            correct_option_ids = {option.id for option in question.options if option.is_correct}
            selected_option_ids = set(answer.selected_options)

            # Check if answer is correct based on question type
            if question.type.value == "mcq_single":
                # Single choice: exactly one option selected and it must be correct
                if len(selected_option_ids) == 1:
                    selected_option_id = list(selected_option_ids)[0]
                    answer.is_correct = selected_option_id in correct_option_ids
                else:
                    answer.is_correct = False
            elif question.type.value == "mcq_multiple":
                # Multiple choice: all correct options selected, no incorrect ones
                answer.is_correct = selected_option_ids == correct_option_ids
            elif question.type.value == "true_false":
                # True/False: exactly one correct option selected
                answer.is_correct = (
                    len(selected_option_ids) == 1 and 
                    selected_option_ids == correct_option_ids
                )
            else:
                answer.is_correct = False

            if answer.is_correct:
                correct_answers += 1

        # Calculate score
        score_percentage = (correct_answers / total_questions * 100) if total_questions > 0 else 0
        passed = score_percentage >= assessment.pass_percentage

        # Update attempt
        attempt.status = AttemptStatus.SUBMITTED
        attempt.submitted_at = datetime.now(timezone.utc)
        attempt.score_percentage = score_percentage
        attempt.passed = passed

        self.db.commit()

        return AttemptResult(
            attempt_id=UUID(attempt.id),
            score_percentage=score_percentage,
            passed=passed,
            total_questions=total_questions,
            correct_answers=correct_answers,
            total_time_seconds=attempt.total_time_seconds,
            submitted_at=attempt.submitted_at
        )

    def get_assessment_session(self, attempt_id: UUID, user_id: UUID) -> AssessmentSession:
        """Get current assessment session details"""
        return self._resume_assessment_attempt(attempt_id, user_id)

    def get_user_attempts(self, assessment_id: UUID, user_id: UUID) -> List[AssessmentAttempt]:
        """Get all attempts by a user for a specific assessment"""
        attempts = self.db.query(AssessmentAttempt).filter(
            and_(
                AssessmentAttempt.assessment_id == str(assessment_id),
                AssessmentAttempt.user_id == str(user_id)
            )
        ).order_by(desc(AssessmentAttempt.attempt_number)).all()
        
        return attempts