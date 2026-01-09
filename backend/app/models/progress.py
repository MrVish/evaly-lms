"""
Progress tracking and completion models
Requirements: 8.1, 8.2, 8.4, 8.5
"""

from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Float, Boolean, Enum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
import uuid
from app.db.base import Base


class CompletionRuleType(str, enum.Enum):
    PAGES_VIEWED = "pages_viewed"
    TIME_SPENT = "time_spent"
    ASSESSMENT_PASSED = "assessment_passed"
    COMBINED = "combined"


class CompletionStatus(str, enum.Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class CompletionRule(Base):
    """Configurable completion rules for modules"""
    __tablename__ = "completion_rules"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    module_id = Column(String, ForeignKey("learning_modules.id"), nullable=False)
    rule_type = Column(Enum(CompletionRuleType), nullable=False)
    rule_config = Column(JSON, nullable=False)  # Configuration specific to rule type
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    module = relationship("LearningModule", back_populates="completion_rules")


class ModuleProgress(Base):
    """Calculated progress for learners on modules"""
    __tablename__ = "module_progress"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    module_id = Column(String, ForeignKey("learning_modules.id"), nullable=False)
    completion_percentage = Column(Float, default=0.0)
    pages_completed = Column(Integer, default=0)
    total_pages = Column(Integer, default=0)
    time_spent_seconds = Column(Integer, default=0)
    assessment_score = Column(Float, nullable=True)
    assessment_passed = Column(Boolean, nullable=True)
    status = Column(Enum(CompletionStatus), default=CompletionStatus.NOT_STARTED)
    last_accessed_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User")
    module = relationship("LearningModule")
    completion_events = relationship("CompletionEvent", back_populates="progress")


class CompletionEvent(Base):
    """Events that trigger completion status updates"""
    __tablename__ = "completion_events"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    progress_id = Column(String, ForeignKey("module_progress.id"), nullable=False)
    event_type = Column(String, nullable=False)  # page_viewed, time_milestone, assessment_completed
    event_data = Column(JSON, nullable=True)  # Additional event-specific data
    triggered_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    progress = relationship("ModuleProgress", back_populates="completion_events")


class CompletionNotification(Base):
    """Notifications for completion milestones"""
    __tablename__ = "completion_notifications"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    module_id = Column(String, ForeignKey("learning_modules.id"), nullable=False)
    notification_type = Column(String, nullable=False)  # module_completed, milestone_reached
    title = Column(String, nullable=False)
    message = Column(String, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User")
    module = relationship("LearningModule")