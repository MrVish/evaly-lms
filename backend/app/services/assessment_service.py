from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_
from fastapi import HTTPException
from uuid import UUID
import uuid
import random

from app.models.assessment import (
    QuestionBank, Question, QuestionOption, Assessment, 
    QuestionType, assessment_question_banks
)
from app.models.content import ContentStatus
from app.schemas.assessment import (
    QuestionBankCreate, QuestionCreate, AssessmentCreate, AssessmentUpdate,
    QuestionBank as QuestionBankSchema,
    Question as QuestionSchema,
    Assessment as AssessmentSchema
)


class AssessmentService:
    def __init__(self, db: Session):
        self.db = db

    # Question Bank Management
    def create_question_bank(self, team_id: UUID, question_bank_data: QuestionBankCreate) -> QuestionBank:
        """Create a new question bank for a team"""
        db_question_bank = QuestionBank(
            team_id=str(team_id),
            name=question_bank_data.name,
            description=question_bank_data.description
        )
        self.db.add(db_question_bank)
        self.db.commit()
        self.db.refresh(db_question_bank)
        return db_question_bank

    def get_question_banks(self, team_id: UUID, skip: int = 0, limit: int = 100) -> List[QuestionBank]:
        """Get all question banks for a team"""
        return self.db.query(QuestionBank).filter(
            QuestionBank.team_id == str(team_id)
        ).offset(skip).limit(limit).all()

    def get_question_bank(self, bank_id: UUID, team_id: UUID) -> Optional[QuestionBank]:
        """Get a specific question bank by ID, ensuring team access"""
        return self.db.query(QuestionBank).filter(
            and_(
                QuestionBank.id == str(bank_id),
                QuestionBank.team_id == str(team_id)
            )
        ).first()

    def update_question_bank(self, bank_id: UUID, team_id: UUID, update_data: QuestionBankCreate) -> Optional[QuestionBank]:
        """Update a question bank"""
        db_bank = self.get_question_bank(bank_id, team_id)
        if not db_bank:
            return None
        
        db_bank.name = update_data.name
        db_bank.description = update_data.description
        self.db.commit()
        self.db.refresh(db_bank)
        return db_bank

    def delete_question_bank(self, bank_id: UUID, team_id: UUID) -> bool:
        """Delete a question bank if it has no questions"""
        db_bank = self.get_question_bank(bank_id, team_id)
        if not db_bank:
            return False
        
        # Check if bank has questions
        question_count = self.db.query(Question).filter(Question.bank_id == str(bank_id)).count()
        if question_count > 0:
            raise HTTPException(
                status_code=400, 
                detail="Cannot delete question bank that contains questions"
            )
        
        self.db.delete(db_bank)
        self.db.commit()
        return True

    # Question Management
    def create_question(self, bank_id: UUID, team_id: UUID, question_data: QuestionCreate) -> Question:
        """Create a new question in a question bank"""
        # Verify bank exists and belongs to team
        db_bank = self.get_question_bank(bank_id, team_id)
        if not db_bank:
            raise HTTPException(status_code=404, detail="Question bank not found")

        # Validate question options
        self._validate_question_options(question_data)

        db_question = Question(
            bank_id=str(bank_id),
            type=question_data.type,
            prompt=question_data.prompt,
            explanation=question_data.explanation,
            difficulty_tag=question_data.difficulty_tag
        )
        self.db.add(db_question)
        self.db.flush()  # Get the question ID

        # Create question options
        for option_data in question_data.options:
            db_option = QuestionOption(
                question_id=db_question.id,
                option_text=option_data.option_text,
                is_correct=option_data.is_correct,
                order_index=option_data.order_index
            )
            self.db.add(db_option)

        self.db.commit()
        self.db.refresh(db_question)
        return db_question

    def get_questions(self, bank_id: UUID, team_id: UUID, skip: int = 0, limit: int = 100) -> List[Question]:
        """Get all questions in a question bank"""
        # Verify bank exists and belongs to team
        db_bank = self.get_question_bank(bank_id, team_id)
        if not db_bank:
            raise HTTPException(status_code=404, detail="Question bank not found")

        return self.db.query(Question).filter(
            Question.bank_id == str(bank_id)
        ).offset(skip).limit(limit).all()

    def get_question(self, question_id: UUID, team_id: UUID) -> Optional[Question]:
        """Get a specific question, ensuring team access"""
        return self.db.query(Question).join(QuestionBank).filter(
            and_(
                Question.id == str(question_id),
                QuestionBank.team_id == str(team_id)
            )
        ).first()

    def update_question(self, question_id: UUID, team_id: UUID, question_data: QuestionCreate) -> Optional[Question]:
        """Update a question and its options"""
        db_question = self.get_question(question_id, team_id)
        if not db_question:
            return None

        # Validate question options
        self._validate_question_options(question_data)

        # Update question fields
        db_question.type = question_data.type
        db_question.prompt = question_data.prompt
        db_question.explanation = question_data.explanation
        db_question.difficulty_tag = question_data.difficulty_tag

        # Delete existing options
        self.db.query(QuestionOption).filter(
            QuestionOption.question_id == str(question_id)
        ).delete()

        # Create new options
        for option_data in question_data.options:
            db_option = QuestionOption(
                question_id=str(question_id),
                option_text=option_data.option_text,
                is_correct=option_data.is_correct,
                order_index=option_data.order_index
            )
            self.db.add(db_option)

        self.db.commit()
        self.db.refresh(db_question)
        return db_question

    def delete_question(self, question_id: UUID, team_id: UUID) -> bool:
        """Delete a question"""
        db_question = self.get_question(question_id, team_id)
        if not db_question:
            return False

        # Delete options first (cascade should handle this, but being explicit)
        self.db.query(QuestionOption).filter(
            QuestionOption.question_id == str(question_id)
        ).delete()

        self.db.delete(db_question)
        self.db.commit()
        return True

    # Assessment Management
    def create_assessment(self, team_id: UUID, assessment_data: AssessmentCreate) -> Assessment:
        """Create a new assessment"""
        db_assessment = Assessment(
            team_id=str(team_id),
            module_id=str(assessment_data.module_id) if assessment_data.module_id else None,
            title=assessment_data.title,
            description=assessment_data.description,
            max_attempts=assessment_data.max_attempts,
            pass_percentage=assessment_data.pass_percentage,
            time_limit_seconds=assessment_data.time_limit_seconds,
            randomization_config=assessment_data.randomization_config,
            status=ContentStatus.DRAFT
        )
        self.db.add(db_assessment)
        self.db.commit()
        self.db.refresh(db_assessment)
        return db_assessment

    def get_assessments(self, team_id: UUID, skip: int = 0, limit: int = 100) -> List[Assessment]:
        """Get all assessments for a team"""
        return self.db.query(Assessment).filter(
            Assessment.team_id == str(team_id)
        ).offset(skip).limit(limit).all()

    def get_assessment(self, assessment_id: UUID, team_id: UUID, include_question_banks: bool = False) -> Optional[Assessment]:
        """Get a specific assessment by ID, ensuring team access"""
        query = self.db.query(Assessment).filter(
            and_(
                Assessment.id == str(assessment_id),
                Assessment.team_id == str(team_id)
            )
        )
        
        if include_question_banks:
            from sqlalchemy.orm import joinedload
            query = query.options(joinedload(Assessment.question_banks))
        
        return query.first()

    def update_assessment(self, assessment_id: UUID, team_id: UUID, assessment_data: AssessmentUpdate) -> Optional[Assessment]:
        """Update an assessment"""
        db_assessment = self.get_assessment(assessment_id, team_id)
        if not db_assessment:
            return None

        # Warning: Allowing updates to published assessments
        # In production, consider creating a new draft version instead
        # if db_assessment.status != ContentStatus.DRAFT:
        #     raise HTTPException(
        #         status_code=400, 
        #         detail="Cannot update published assessment"
        #     )

        db_assessment.title = assessment_data.title
        db_assessment.description = assessment_data.description
        db_assessment.module_id = str(assessment_data.module_id) if assessment_data.module_id else None
        db_assessment.max_attempts = assessment_data.max_attempts
        db_assessment.pass_percentage = assessment_data.pass_percentage
        db_assessment.time_limit_seconds = assessment_data.time_limit_seconds
        db_assessment.randomization_config = assessment_data.randomization_config

        self.db.commit()
        self.db.refresh(db_assessment)
        return db_assessment

    def publish_assessment(self, assessment_id: UUID, team_id: UUID) -> Optional[Assessment]:
        """Publish an assessment, making it available for learners"""
        db_assessment = self.get_assessment(assessment_id, team_id, include_question_banks=True)
        if not db_assessment:
            return None

        # Validate assessment has question banks configured
        if not db_assessment.question_banks:
            raise HTTPException(
                status_code=400,
                detail="Assessment must have at least one question bank configured before publishing"
            )

        # Validate each question bank has questions
        for bank in db_assessment.question_banks:
            question_count = self.db.query(Question).filter(Question.bank_id == bank.id).count()
            if question_count == 0:
                raise HTTPException(
                    status_code=400,
                    detail=f"Question bank '{bank.name}' has no questions"
                )

        db_assessment.status = ContentStatus.PUBLISHED
        self.db.commit()
        self.db.refresh(db_assessment)
        return db_assessment

    def add_question_bank_to_assessment(self, assessment_id: UUID, team_id: UUID, 
                                      bank_id: UUID, questions_to_select: int = 1) -> bool:
        """Add a question bank to an assessment with configuration"""
        db_assessment = self.get_assessment(assessment_id, team_id)
        if not db_assessment:
            raise HTTPException(status_code=404, detail="Assessment not found")

        if db_assessment.status != ContentStatus.DRAFT:
            raise HTTPException(
                status_code=400, 
                detail="Cannot modify published assessment"
            )

        db_bank = self.get_question_bank(bank_id, team_id)
        if not db_bank:
            raise HTTPException(status_code=404, detail="Question bank not found")

        # Check if bank is already associated
        existing = self.db.execute(
            assessment_question_banks.select().where(
                and_(
                    assessment_question_banks.c.assessment_id == str(assessment_id),
                    assessment_question_banks.c.question_bank_id == str(bank_id)
                )
            )
        ).first()

        if existing:
            # Update questions_to_select
            self.db.execute(
                assessment_question_banks.update().where(
                    and_(
                        assessment_question_banks.c.assessment_id == str(assessment_id),
                        assessment_question_banks.c.question_bank_id == str(bank_id)
                    )
                ).values(questions_to_select=questions_to_select)
            )
        else:
            # Add new association
            self.db.execute(
                assessment_question_banks.insert().values(
                    assessment_id=str(assessment_id),
                    question_bank_id=str(bank_id),
                    questions_to_select=questions_to_select
                )
            )

        self.db.commit()
        return True

    def remove_question_bank_from_assessment(self, assessment_id: UUID, team_id: UUID, bank_id: UUID) -> bool:
        """Remove a question bank from an assessment"""
        db_assessment = self.get_assessment(assessment_id, team_id)
        if not db_assessment:
            return False

        if db_assessment.status != ContentStatus.DRAFT:
            raise HTTPException(
                status_code=400, 
                detail="Cannot modify published assessment"
            )

        result = self.db.execute(
            assessment_question_banks.delete().where(
                and_(
                    assessment_question_banks.c.assessment_id == str(assessment_id),
                    assessment_question_banks.c.question_bank_id == str(bank_id)
                )
            )
        )
        self.db.commit()
        return result.rowcount > 0

    def _validate_question_options(self, question_data: QuestionCreate) -> None:
        """Validate question options based on question type"""
        if not question_data.options:
            raise HTTPException(status_code=400, detail="Question must have at least one option")

        correct_count = sum(1 for opt in question_data.options if opt.is_correct)

        if question_data.type == QuestionType.MCQ_SINGLE:
            if correct_count != 1:
                raise HTTPException(
                    status_code=400, 
                    detail="Single choice questions must have exactly one correct answer"
                )
        elif question_data.type == QuestionType.MCQ_MULTIPLE:
            if correct_count < 1:
                raise HTTPException(
                    status_code=400, 
                    detail="Multiple choice questions must have at least one correct answer"
                )
        elif question_data.type == QuestionType.TRUE_FALSE:
            if len(question_data.options) != 2 or correct_count != 1:
                raise HTTPException(
                    status_code=400, 
                    detail="True/False questions must have exactly two options with one correct answer"
                )

        # Validate order indices are unique and sequential
        order_indices = [opt.order_index for opt in question_data.options]
        if len(set(order_indices)) != len(order_indices):
            raise HTTPException(status_code=400, detail="Option order indices must be unique")

    def generate_randomized_assessment(
        self, 
        assessment_id: UUID, 
        user_id: str,
        randomize_questions: bool = True,
        randomize_options: bool = True,
        seed: Optional[int] = None
    ) -> Dict[str, Any]:
        """Generate a randomized version of an assessment for a specific user"""
        
        # Get the assessment
        assessment = self.db.query(Assessment).filter(Assessment.id == str(assessment_id)).first()
        if not assessment:
            raise HTTPException(status_code=404, detail="Assessment not found")
        
        # Get randomization config from assessment
        config = assessment.randomization_config or {}
        randomize_questions = config.get('randomize_questions', randomize_questions)
        randomize_options = config.get('randomize_options', randomize_options)
        
        # Use user ID as seed for consistent randomization per user
        if seed is None:
            seed = hash(f"{assessment_id}_{user_id}") % (2**32)
        
        random.seed(seed)
        
        # Get all question banks associated with this assessment
        bank_associations = self.db.execute(
            assessment_question_banks.select().where(
                assessment_question_banks.c.assessment_id == str(assessment_id)
            )
        ).fetchall()
        
        all_questions = []
        
        # For each question bank, select and randomize questions
        for association in bank_associations:
            bank_id = association.question_bank_id
            questions_to_select = association.questions_to_select
            
            # Get all questions from this bank
            bank_questions = self.db.query(Question).filter(
                Question.bank_id == bank_id
            ).all()
            
            # Select random questions if needed
            if questions_to_select and questions_to_select < len(bank_questions):
                selected_questions = random.sample(bank_questions, questions_to_select)
            else:
                selected_questions = bank_questions
            
            all_questions.extend(selected_questions)
        
        # Randomize question order if enabled
        if randomize_questions:
            random.shuffle(all_questions)
        
        # Process each question and randomize options if enabled
        processed_questions = []
        for i, question in enumerate(all_questions):
            question_data = {
                'id': question.id,
                'type': question.type,
                'prompt': question.prompt,
                'explanation': question.explanation,
                'difficulty_tag': question.difficulty_tag,
                'order_index': i + 1,
                'options': []
            }
            
            # Get question options
            options = self.db.query(QuestionOption).filter(
                QuestionOption.question_id == question.id
            ).order_by(QuestionOption.order_index).all()
            
            # Randomize options if enabled
            if randomize_options:
                random.shuffle(options)
            
            # Process options
            for j, option in enumerate(options):
                option_data = {
                    'id': option.id,
                    'option_text': option.option_text,
                    'is_correct': option.is_correct,
                    'order_index': j + 1
                }
                question_data['options'].append(option_data)
            
            processed_questions.append(question_data)
        
        return {
            'assessment_id': str(assessment_id),
            'user_id': user_id,
            'randomization_seed': seed,
            'questions': processed_questions,
            'total_questions': len(processed_questions),
            'randomized': {
                'questions': randomize_questions,
                'options': randomize_options
            }
        }

    def shuffle_questions(self, questions: List[Dict[str, Any]], seed: Optional[int] = None) -> List[Dict[str, Any]]:
        """Shuffle a list of questions"""
        if seed is not None:
            random.seed(seed)
        
        shuffled = questions.copy()
        random.shuffle(shuffled)
        
        # Update order indices
        for i, question in enumerate(shuffled):
            question['order_index'] = i + 1
        
        return shuffled

    def shuffle_question_options(self, question: Dict[str, Any], seed: Optional[int] = None) -> Dict[str, Any]:
        """Shuffle options within a question"""
        if seed is not None:
            random.seed(seed)
        
        question_copy = question.copy()
        options = question_copy.get('options', []).copy()
        random.shuffle(options)
        
        # Update order indices
        for i, option in enumerate(options):
            option['order_index'] = i + 1
        
        question_copy['options'] = options
        return question_copy

    def create_assessment_instance(
        self,
        assessment_id: UUID,
        user_id: str,
        attempt_number: int = 1
    ) -> Dict[str, Any]:
        """Create a specific assessment instance for a user attempt with randomization"""
        
        # Generate randomized assessment
        randomized_assessment = self.generate_randomized_assessment(
            assessment_id=assessment_id,
            user_id=user_id,
            seed=hash(f"{assessment_id}_{user_id}_{attempt_number}") % (2**32)
        )
        
        # Add attempt-specific metadata
        randomized_assessment.update({
            'attempt_number': attempt_number,
            'created_at': uuid.uuid4().hex,  # Use as instance ID
            'instance_type': 'randomized'
        })
        
        return randomized_assessment

    def validate_assessment_answers(
        self,
        assessment_instance: Dict[str, Any],
        user_answers: Dict[str, List[str]]
    ) -> Dict[str, Any]:
        """Validate user answers against the correct answers in the assessment instance"""
        
        results = {
            'total_questions': len(assessment_instance['questions']),
            'answered_questions': 0,
            'correct_answers': 0,
            'question_results': [],
            'score_percentage': 0.0
        }
        
        for question in assessment_instance['questions']:
            question_id = question['id']
            user_answer = user_answers.get(question_id, [])
            
            # Get correct option IDs
            correct_options = [
                opt['id'] for opt in question['options'] 
                if opt['is_correct']
            ]
            
            # Check if answer is correct
            is_correct = set(user_answer) == set(correct_options) if user_answer else False
            
            question_result = {
                'question_id': question_id,
                'user_answer': user_answer,
                'correct_answer': correct_options,
                'is_correct': is_correct,
                'answered': len(user_answer) > 0
            }
            
            results['question_results'].append(question_result)
            
            if question_result['answered']:
                results['answered_questions'] += 1
                
            if is_correct:
                results['correct_answers'] += 1
        
        # Calculate score percentage
        if results['total_questions'] > 0:
            results['score_percentage'] = (results['correct_answers'] / results['total_questions']) * 100
        
        return results