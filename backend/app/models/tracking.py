from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Float, Boolean, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
import uuid
from app.db.base import Base


class AttemptStatus(str, enum.Enum):
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    EXPIRED = "expired"


class SessionStatus(str, enum.Enum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    assessment_id = Column(String, ForeignKey("assessments.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    attempt_number = Column(Integer, nullable=False)
    status = Column(Enum(AttemptStatus), default=AttemptStatus.IN_PROGRESS)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    score_percentage = Column(Float, nullable=True)
    passed = Column(Boolean, nullable=True)
    total_time_seconds = Column(Integer, default=0)

    # Relationships
    assessment = relationship("Assessment", back_populates="attempts")
    question_time_events = relationship("QuestionTimeEvent", back_populates="attempt")
    answers = relationship("AttemptAnswer", back_populates="attempt")


class LearningSession(Base):
    __tablename__ = "learning_sessions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    module_version_id = Column(String, ForeignKey("module_versions.id"), nullable=False)
    status = Column(Enum(SessionStatus), default=SessionStatus.IN_PROGRESS)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    total_time_seconds = Column(Integer, default=0)

    # Relationships
    user = relationship("User")
    module_version = relationship("ModuleVersion")
    time_events = relationship("PageTimeEvent", back_populates="learning_session")


class PageTimeEvent(Base):
    __tablename__ = "page_time_events"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    learning_session_id = Column(String, ForeignKey("learning_sessions.id"), nullable=False)
    page_version_id = Column(String, nullable=False)  # Reference to specific page version
    enter_at = Column(DateTime(timezone=True), nullable=False)
    exit_at = Column(DateTime(timezone=True), nullable=False)
    active_time_seconds = Column(Integer, nullable=False)
    client_event_id = Column(String, nullable=False, unique=True)  # For idempotency

    # Relationships
    learning_session = relationship("LearningSession", back_populates="time_events")


class QuestionTimeEvent(Base):
    __tablename__ = "question_time_events"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    attempt_id = Column(String, ForeignKey("assessment_attempts.id"), nullable=False)
    question_id = Column(String, ForeignKey("questions.id"), nullable=False)
    enter_at = Column(DateTime(timezone=True), nullable=False)
    exit_at = Column(DateTime(timezone=True), nullable=False)
    active_time_seconds = Column(Integer, nullable=False)
    client_event_id = Column(String, nullable=False, unique=True)  # For idempotency

    # Relationships
    attempt = relationship("AssessmentAttempt", back_populates="question_time_events")
    question = relationship("Question")