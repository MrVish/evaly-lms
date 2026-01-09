from sqlalchemy import Column, String, DateTime, Enum, ForeignKey, Integer, JSON, Text, Boolean, Table
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
import uuid
from app.db.base import Base
from app.models.content import ContentStatus


# Association table for many-to-many relationship between assessments and question banks
assessment_question_banks = Table(
    'assessment_question_banks',
    Base.metadata,
    Column('assessment_id', String, ForeignKey('assessments.id'), primary_key=True),
    Column('question_bank_id', String, ForeignKey('question_banks.id'), primary_key=True),
    Column('questions_to_select', Integer, nullable=False, default=1)  # How many questions to select from this bank
)


class QuestionType(str, enum.Enum):
    MCQ_SINGLE = "mcq_single"
    MCQ_MULTIPLE = "mcq_multiple"
    TRUE_FALSE = "true_false"


class QuestionBank(Base):
    __tablename__ = "question_banks"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    team_id = Column(String, ForeignKey("teams.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    questions = relationship("Question", back_populates="bank")
    assessments = relationship("Assessment", secondary=assessment_question_banks, back_populates="question_banks")


class Question(Base):
    __tablename__ = "questions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    bank_id = Column(String, ForeignKey("question_banks.id"), nullable=False)
    type = Column(Enum(QuestionType), nullable=False)
    prompt = Column(Text, nullable=False)
    explanation = Column(Text, nullable=True)
    difficulty_tag = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    bank = relationship("QuestionBank", back_populates="questions")
    options = relationship("QuestionOption", back_populates="question")


class QuestionOption(Base):
    __tablename__ = "question_options"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    question_id = Column(String, ForeignKey("questions.id"), nullable=False)
    option_text = Column(Text, nullable=False)
    is_correct = Column(Boolean, nullable=False, default=False)
    order_index = Column(Integer, nullable=False)

    # Relationships
    question = relationship("Question", back_populates="options")


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    team_id = Column(String, ForeignKey("teams.id"), nullable=False)
    module_id = Column(String, ForeignKey("learning_modules.id"), nullable=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Enum(ContentStatus), default=ContentStatus.DRAFT)
    max_attempts = Column(Integer, nullable=False, default=3)
    pass_percentage = Column(Integer, nullable=False, default=70)
    time_limit_seconds = Column(Integer, nullable=True)
    randomization_config = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    attempts = relationship("AssessmentAttempt", back_populates="assessment")
    question_banks = relationship("QuestionBank", secondary=assessment_question_banks, back_populates="assessments")