from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.db.base import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=True)  # Nullable for system actions
    team_id = Column(String, ForeignKey("teams.id"), nullable=True)  # For team-scoped actions
    action = Column(String, nullable=False)  # e.g., "create_module", "submit_assessment", "login"
    resource_type = Column(String, nullable=False)  # e.g., "learning_module", "assessment_attempt"
    resource_id = Column(String, nullable=True)  # ID of the affected resource
    details = Column(JSON, nullable=True)  # Additional action details
    ip_address = Column(String, nullable=True)
    user_agent = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user = relationship("User")
    team = relationship("Team")


class ContentChangeLog(Base):
    __tablename__ = "content_change_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    module_id = Column(String, ForeignKey("learning_modules.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    change_type = Column(String, nullable=False)  # e.g., "create", "update", "publish", "archive"
    field_changes = Column(JSON, nullable=True)  # Before/after values for changed fields
    version_created = Column(String, nullable=True)  # Version ID if a new version was created
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    module = relationship("LearningModule")
    user = relationship("User")