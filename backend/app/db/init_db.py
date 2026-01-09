from app.db.base import Base, engine
from app.models import user, content, assessment, tracking, audit, answer, file_storage, enrollment, progress  # noqa


def init_db() -> None:
    """Create database tables"""
    Base.metadata.create_all(bind=engine)