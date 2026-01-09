"""
Enrollment and assignment models for learning management
"""

from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean, Enum, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
import uuid
from app.db.base import Base


class AssignmentStatus(str, enum.Enum):
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    OVERDUE = "overdue"


class AssignmentType(str, enum.Enum):
    MANDATORY = "mandatory"
    OPTIONAL = "optional"
    RECOMMENDED = "recommended"


class ModuleAssignment(Base):
    """Assigns learning modules to specific users"""
    __tablename__ = "module_assignments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    module_id = Column(String, ForeignKey("learning_modules.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    assigned_by = Column(String, ForeignKey("users.id"), nullable=False)
    assignment_type = Column(Enum(AssignmentType), default=AssignmentType.MANDATORY)
    status = Column(Enum(AssignmentStatus), default=AssignmentStatus.ASSIGNED)
    due_date = Column(DateTime(timezone=True), nullable=True)
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)

    # Relationships
    module = relationship("LearningModule")
    user = relationship("User", foreign_keys=[user_id])
    assigner = relationship("User", foreign_keys=[assigned_by])


class BulkAssignment(Base):
    """Tracks bulk assignment operations"""
    __tablename__ = "bulk_assignments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    module_id = Column(String, ForeignKey("learning_modules.id"), nullable=False)
    assigned_by = Column(String, ForeignKey("users.id"), nullable=False)
    assignment_type = Column(Enum(AssignmentType), default=AssignmentType.MANDATORY)
    due_date = Column(DateTime(timezone=True), nullable=True)
    user_count = Column(String, nullable=False)  # Number of users assigned
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    notes = Column(Text, nullable=True)

    # Relationships
    module = relationship("LearningModule")
    assigner = relationship("User")


class EnrollmentGroup(Base):
    """Groups for bulk enrollment management"""
    __tablename__ = "enrollment_groups"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    team_id = Column(String, ForeignKey("teams.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    created_by = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    team = relationship("Team")
    creator = relationship("User")
    memberships = relationship("GroupMembership", back_populates="group")


class GroupMembership(Base):
    """Users belonging to enrollment groups"""
    __tablename__ = "group_memberships"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    group_id = Column(String, ForeignKey("enrollment_groups.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    added_by = Column(String, ForeignKey("users.id"), nullable=False)
    added_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    group = relationship("EnrollmentGroup", back_populates="memberships")
    user = relationship("User", foreign_keys=[user_id])
    adder = relationship("User", foreign_keys=[added_by])