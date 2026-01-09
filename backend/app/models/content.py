from sqlalchemy import Column, String, DateTime, Enum, ForeignKey, Integer, JSON, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
import uuid
from app.db.base import Base


class ContentStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class LearningModule(Base):
    __tablename__ = "learning_modules"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    team_id = Column(String, ForeignKey("teams.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Enum(ContentStatus), default=ContentStatus.DRAFT)
    published_version_id = Column(String, ForeignKey("module_versions.id"), nullable=True)
    created_by = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    team = relationship("Team", back_populates="learning_modules")
    versions = relationship("ModuleVersion", back_populates="module", foreign_keys="ModuleVersion.module_id")
    published_version = relationship("ModuleVersion", foreign_keys=[published_version_id])
    pages = relationship("ModulePage", back_populates="module")
    completion_rules = relationship("CompletionRule", back_populates="module")
    attachments = relationship("FileAttachment", back_populates="module")


class ModuleVersion(Base):
    __tablename__ = "module_versions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    module_id = Column(String, ForeignKey("learning_modules.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    published_at = Column(DateTime(timezone=True), server_default=func.now())
    published_by = Column(String, ForeignKey("users.id"), nullable=False)
    content_hash = Column(String, nullable=False)

    # Relationships
    module = relationship("LearningModule", back_populates="versions", foreign_keys=[module_id])


class ModulePage(Base):
    __tablename__ = "module_pages"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    module_id = Column(String, ForeignKey("learning_modules.id"), nullable=False)
    order_index = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    content_json = Column(JSON, nullable=False)  # TipTap/ProseMirror JSON format
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Relationships
    module = relationship("LearningModule", back_populates="pages")