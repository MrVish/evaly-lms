from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID

from app.db.session import get_db
from app.core.auth import get_current_user, get_current_team_user, TeamUser
from app.services.assessment_service import AssessmentService
from app.schemas.assessment import (
    # Question Bank schemas
    QuestionBank, QuestionBankCreate, QuestionBankUpdate, QuestionBankWithQuestions,
    # Question schemas  
    Question, QuestionCreate, QuestionUpdate,
    # Assessment schemas
    Assessment, AssessmentCreate, AssessmentUpdate, AssessmentWithQuestionBanks,
    AssessmentQuestionBankAdd, AssessmentPublishResponse
)
from app.core.rate_limiting import create_endpoint_rate_limit
from app.core.assessment_security import security_manager
from app.core.validation import ValidationError

router = APIRouter()


def get_assessment_service(db: Session = Depends(get_db)) -> AssessmentService:
    return AssessmentService(db)


@router.post("/question-banks", response_model=QuestionBank, status_code=status.HTTP_201_CREATED)
def create_question_bank(
    question_bank: QuestionBankCreate,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Create a new question bank"""
    return service.create_question_bank(current_user.team_id, question_bank)


@router.get("/question-banks", response_model=List[QuestionBank])
def get_question_banks(
    skip: int = 0,
    limit: int = 100,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Get all question banks for the current team"""
    return service.get_question_banks(current_user.team_id, skip, limit)


@router.get("/question-banks/{bank_id}", response_model=QuestionBankWithQuestions)
def get_question_bank(
    bank_id: UUID,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Get a specific question bank with its questions"""
    bank = service.get_question_bank(bank_id, current_user.team_id)
    if not bank:
        raise HTTPException(status_code=404, detail="Question bank not found")
    return bank


@router.put("/question-banks/{bank_id}", response_model=QuestionBank)
def update_question_bank(
    bank_id: UUID,
    question_bank: QuestionBankUpdate,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Update a question bank"""
    updated_bank = service.update_question_bank(bank_id, current_user.team_id, question_bank)
    if not updated_bank:
        raise HTTPException(status_code=404, detail="Question bank not found")
    return updated_bank


@router.delete("/question-banks/{bank_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question_bank(
    bank_id: UUID,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Delete a question bank"""
    success = service.delete_question_bank(bank_id, current_user.team_id)
    if not success:
        raise HTTPException(status_code=404, detail="Question bank not found")


# Question endpoints
@router.post("/question-banks/{bank_id}/questions", response_model=Question, status_code=status.HTTP_201_CREATED)
def create_question(
    bank_id: UUID,
    question: QuestionCreate,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Create a new question in a question bank"""
    return service.create_question(bank_id, current_user.team_id, question)


@router.get("/question-banks/{bank_id}/questions", response_model=List[Question])
def get_questions(
    bank_id: UUID,
    skip: int = 0,
    limit: int = 100,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Get all questions in a question bank"""
    return service.get_questions(bank_id, current_user.team_id, skip, limit)


@router.get("/questions/{question_id}", response_model=Question)
def get_question(
    question_id: UUID,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Get a specific question"""
    question = service.get_question(question_id, current_user.team_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    return question


@router.put("/questions/{question_id}", response_model=Question)
def update_question(
    question_id: UUID,
    question: QuestionUpdate,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Update a question"""
    updated_question = service.update_question(question_id, current_user.team_id, question)
    if not updated_question:
        raise HTTPException(status_code=404, detail="Question not found")
    return updated_question


@router.delete("/questions/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_question(
    question_id: UUID,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Delete a question"""
    success = service.delete_question(question_id, current_user.team_id)
    if not success:
        raise HTTPException(status_code=404, detail="Question not found")


# Assessment endpoints
@router.post("/", response_model=Assessment, status_code=status.HTTP_201_CREATED)
@create_endpoint_rate_limit(max_requests=10, window_seconds=300)  # 10 assessments per 5 minutes
async def create_assessment(
    request: Request,
    assessment: AssessmentCreate,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Create a new assessment"""
    try:
        return service.create_assessment(current_user.team_id, assessment)
    except ValidationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=List[Assessment])
def get_assessments(
    skip: int = 0,
    limit: int = 100,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Get all assessments for the current team"""
    return service.get_assessments(current_user.team_id, skip, limit)


@router.get("/{assessment_id}", response_model=AssessmentWithQuestionBanks)
def get_assessment(
    assessment_id: UUID,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Get a specific assessment with its question banks"""
    assessment = service.get_assessment(assessment_id, current_user.team_id)
    if not assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return assessment


@router.put("/{assessment_id}", response_model=Assessment)
def update_assessment(
    assessment_id: UUID,
    assessment: AssessmentUpdate,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Update an assessment"""
    updated_assessment = service.update_assessment(assessment_id, current_user.team_id, assessment)
    if not updated_assessment:
        raise HTTPException(status_code=404, detail="Assessment not found")
    return updated_assessment


@router.post("/{assessment_id}/publish", response_model=AssessmentPublishResponse)
# @create_endpoint_rate_limit(max_requests=5, window_seconds=300)  # 5 publishes per 5 minutes - temporarily disabled
def publish_assessment(
    request: Request,
    assessment_id: str,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service),
    db: Session = Depends(get_db)
):
    """Publish an assessment, making it available for learners"""
    import logging
    logger = logging.getLogger(__name__)
    
    logger.info(f"Publishing assessment {assessment_id} for team {current_user.team_id}")
    
    # Convert string to UUID for service call
    try:
        assessment_uuid = UUID(assessment_id)
    except ValueError:
        logger.error(f"Invalid UUID format: {assessment_id}")
        raise HTTPException(status_code=400, detail="Invalid assessment ID format")
    
    # Additional security check - verify assessment belongs to team
    assessment = service.get_assessment(assessment_uuid, current_user.team_id, include_question_banks=True)
    if not assessment:
        logger.error(f"Assessment {assessment_id} not found for team {current_user.team_id}")
        raise HTTPException(status_code=404, detail="Assessment not found")
    
    logger.info(f"Assessment found: {assessment.title}, question_banks count: {len(assessment.question_banks) if assessment.question_banks else 0}")
    
    # Validate assessment has questions before publishing
    if not assessment.question_banks or not any(bank.questions for bank in assessment.question_banks):
        logger.error(f"Assessment {assessment_id} has no question banks or questions")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Cannot publish assessment without questions"
        )
    
    try:
        published_assessment = service.publish_assessment(assessment_uuid, current_user.team_id)
        if not published_assessment:
            logger.error(f"Failed to publish assessment {assessment_id}")
            raise HTTPException(status_code=404, detail="Assessment not found")
        
        logger.info(f"Successfully published assessment {assessment_id}")
        
        # Create response with explicit field mapping to avoid serialization issues
        response = AssessmentPublishResponse(
            success=True,
            message="Assessment published successfully",
            assessment=published_assessment
        )
        logger.info(f"Response created successfully for assessment {assessment_id}")
        return response
        
    except HTTPException:
        raise
    except ValidationError as e:
        logger.error(f"Validation error publishing assessment {assessment_id}: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Unexpected error publishing assessment {assessment_id}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/{assessment_id}/question-banks", status_code=status.HTTP_201_CREATED)
def add_question_bank_to_assessment(
    assessment_id: UUID,
    question_bank_config: AssessmentQuestionBankAdd,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Add a question bank to an assessment"""
    success = service.add_question_bank_to_assessment(
        assessment_id, 
        current_user.team_id, 
        question_bank_config.question_bank_id,
        question_bank_config.questions_to_select
    )
    return {"success": success, "message": "Question bank added to assessment"}


@router.delete("/{assessment_id}/question-banks/{bank_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_question_bank_from_assessment(
    assessment_id: UUID,
    bank_id: UUID,
    current_user: TeamUser = Depends(get_current_team_user),
    service: AssessmentService = Depends(get_assessment_service)
):
    """Remove a question bank from an assessment"""
    success = service.remove_question_bank_from_assessment(assessment_id, current_user.team_id, bank_id)
    if not success:
        raise HTTPException(status_code=404, detail="Question bank not associated with assessment")


# Learner-specific endpoints
@router.get("/module/{module_id}")
def get_module_assessment(
    module_id: str,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get assessment associated with a module (for learners)"""
    from app.services.learner_service import LearnerService
    learner_service = LearnerService(db)
    return learner_service.get_module_assessment(module_id, current_user)