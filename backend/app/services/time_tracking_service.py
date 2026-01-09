from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from sqlalchemy.exc import SQLAlchemyError
from uuid import UUID
import uuid
import logging

from app.models.tracking import (
    LearningSession, 
    PageTimeEvent, 
    QuestionTimeEvent, 
    AssessmentAttempt,
    SessionStatus,
    AttemptStatus
)
from app.models.content import ModuleVersion, ModulePage
from app.schemas.tracking import (
    LearningSessionCreate,
    PageTimeEventCreate,
    LearningSession as LearningSessionSchema,
    PageTimeEvent as PageTimeEventSchema
)
from app.core.exceptions import HTTPException
from app.core.error_handlers import TimeTrackingError, ResourceNotFoundError
from app.core.retry_utils import (
    with_retry,
    TIME_TRACKING_RETRY_CONFIG,
    DATABASE_RETRY_CONFIG,
    retry_async
)

logger = logging.getLogger(__name__)


class TimeTrackingService:
    def __init__(self, db: Session):
        self.db = db

    async def start_learning_session(
        self, 
        user_id: UUID, 
        module_version_id: UUID
    ) -> LearningSessionSchema:
        """
        Start a new learning session or return existing active session.
        Requirement 4.1: Track active time spent on training pages
        """
        # Check if there's already an active session for this user and module
        existing_session = self.db.query(LearningSession).filter(
            and_(
                LearningSession.user_id == str(user_id),
                LearningSession.module_version_id == str(module_version_id),
                LearningSession.status == SessionStatus.IN_PROGRESS
            )
        ).first()

        if existing_session:
            return LearningSessionSchema.from_orm(existing_session)

        # Create new learning session
        session = LearningSession(
            id=str(uuid.uuid4()),
            user_id=str(user_id),
            module_version_id=str(module_version_id),
            status=SessionStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            total_time_seconds=0
        )
        
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        
        return LearningSessionSchema.from_orm(session)

    @with_retry(TIME_TRACKING_RETRY_CONFIG)
    async def record_page_time_events(
        self, 
        session_id: UUID, 
        page_events: List[PageTimeEventCreate]
    ) -> List[PageTimeEventSchema]:
        """
        Record page time events with idempotency support and retry logic.
        Requirement 4.1: Track active time spent on training pages
        Requirement 4.4: Store time tracking data locally and sync when connection is restored
        """
        try:
            recorded_events = []
            
            for event_data in page_events:
                # Check if event already exists (idempotency)
                existing_event = self.db.query(PageTimeEvent).filter(
                    PageTimeEvent.client_event_id == event_data.client_event_id
                ).first()
                
                if existing_event:
                    recorded_events.append(PageTimeEventSchema.from_orm(existing_event))
                    continue
                
                # Validate session exists and belongs to user
                session = self.db.query(LearningSession).filter(
                    LearningSession.id == str(session_id)
                ).first()
                
                if not session:
                    raise ResourceNotFoundError("LearningSession", str(session_id))
                
                # Validate time data
                if event_data.active_time_seconds < 0:
                    raise TimeTrackingError(
                        "Active time cannot be negative",
                        details={"active_time_seconds": event_data.active_time_seconds}
                    )
                
                if event_data.active_time_seconds > 3600:  # More than 1 hour on a single page
                    logger.warning(
                        f"Unusually long page time recorded: {event_data.active_time_seconds}s",
                        extra={
                            "session_id": str(session_id),
                            "page_version_id": str(event_data.page_version_id),
                            "active_time_seconds": event_data.active_time_seconds
                        }
                    )
                
                # Create new page time event
                page_event = PageTimeEvent(
                    id=str(uuid.uuid4()),
                    learning_session_id=str(session_id),
                    page_version_id=str(event_data.page_version_id),
                    enter_at=event_data.enter_at,
                    exit_at=event_data.exit_at,
                    active_time_seconds=event_data.active_time_seconds,
                    client_event_id=event_data.client_event_id
                )
                
                self.db.add(page_event)
                recorded_events.append(PageTimeEventSchema.from_orm(page_event))
            
            # Update session total time
            if recorded_events:
                total_new_time = sum(event.active_time_seconds for event in page_events)
                session.total_time_seconds += total_new_time
            
            self.db.commit()
            
            logger.info(
                f"Successfully recorded {len(recorded_events)} page time events",
                extra={
                    "session_id": str(session_id),
                    "events_count": len(recorded_events)
                }
            )
            
            return recorded_events
            
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"Database error recording page time events: {str(e)}")
            raise TimeTrackingError(
                "Failed to record page time events due to database error",
                details={"database_error": str(e)}
            )
        except Exception as e:
            self.db.rollback()
            logger.error(f"Unexpected error recording page time events: {str(e)}")
            raise

    @with_retry(TIME_TRACKING_RETRY_CONFIG)
    async def record_question_time_events(
        self, 
        attempt_id: UUID, 
        question_events: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Record question-level time tracking during assessments with retry logic.
        Requirement 4.2: Track time spent per individual question
        """
        try:
            recorded_events = []
            
            for event_data in question_events:
                # Check if event already exists (idempotency)
                existing_event = self.db.query(QuestionTimeEvent).filter(
                    QuestionTimeEvent.client_event_id == event_data["client_event_id"]
                ).first()
                
                if existing_event:
                    recorded_events.append({
                        "id": existing_event.id,
                        "question_id": existing_event.question_id,
                        "active_time_seconds": existing_event.active_time_seconds
                    })
                    continue
                
                # Validate attempt exists
                attempt = self.db.query(AssessmentAttempt).filter(
                    AssessmentAttempt.id == str(attempt_id)
                ).first()
                
                if not attempt:
                    raise ResourceNotFoundError("AssessmentAttempt", str(attempt_id))
                
                # Validate time data
                active_time = event_data.get("active_time_seconds", 0)
                if active_time < 0:
                    raise TimeTrackingError(
                        "Active time cannot be negative",
                        details={"active_time_seconds": active_time}
                    )
                
                if active_time > 1800:  # More than 30 minutes on a single question
                    logger.warning(
                        f"Unusually long question time recorded: {active_time}s",
                        extra={
                            "attempt_id": str(attempt_id),
                            "question_id": event_data["question_id"],
                            "active_time_seconds": active_time
                        }
                    )
                
                # Create new question time event
                question_event = QuestionTimeEvent(
                    id=str(uuid.uuid4()),
                    attempt_id=str(attempt_id),
                    question_id=str(event_data["question_id"]),
                    enter_at=datetime.fromisoformat(event_data["enter_at"].replace('Z', '+00:00')),
                    exit_at=datetime.fromisoformat(event_data["exit_at"].replace('Z', '+00:00')),
                    active_time_seconds=active_time,
                    client_event_id=event_data["client_event_id"]
                )
                
                self.db.add(question_event)
                recorded_events.append({
                    "id": question_event.id,
                    "question_id": question_event.question_id,
                    "active_time_seconds": question_event.active_time_seconds
                })
            
            # Update attempt total time
            if recorded_events:
                total_new_time = sum(event["active_time_seconds"] for event in question_events)
                attempt.total_time_seconds += total_new_time
            
            self.db.commit()
            
            logger.info(
                f"Successfully recorded {len(recorded_events)} question time events",
                extra={
                    "attempt_id": str(attempt_id),
                    "events_count": len(recorded_events)
                }
            )
            
            return recorded_events
            
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"Database error recording question time events: {str(e)}")
            raise TimeTrackingError(
                "Failed to record question time events due to database error",
                details={"database_error": str(e)}
            )
        except Exception as e:
            self.db.rollback()
            logger.error(f"Unexpected error recording question time events: {str(e)}")
            raise

    async def complete_learning_session(self, session_id: UUID) -> LearningSessionSchema:
        """
        Mark a learning session as completed.
        """
        session = self.db.query(LearningSession).filter(
            LearningSession.id == str(session_id)
        ).first()
        
        if not session:
            raise HTTPException(status_code=404, detail="Learning session not found")
        
        session.status = SessionStatus.COMPLETED
        session.completed_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(session)
        
        return LearningSessionSchema.from_orm(session)

    async def get_session_analytics(
        self, 
        user_id: Optional[UUID] = None,
        module_version_id: Optional[UUID] = None,
        team_id: Optional[UUID] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get time analytics with aggregation.
        Requirement 4.5: Aggregate time tracking data to show total time per module, page, and question
        """
        query = self.db.query(LearningSession)
        
        # Apply filters
        if user_id:
            query = query.filter(LearningSession.user_id == str(user_id))
        if module_version_id:
            query = query.filter(LearningSession.module_version_id == str(module_version_id))
        if start_date:
            query = query.filter(LearningSession.started_at >= start_date)
        if end_date:
            query = query.filter(LearningSession.started_at <= end_date)
        
        sessions = query.all()
        
        # Calculate aggregated metrics
        total_sessions = len(sessions)
        total_time_seconds = sum(session.total_time_seconds for session in sessions)
        completed_sessions = len([s for s in sessions if s.status == SessionStatus.COMPLETED])
        
        # Page-level analytics
        page_analytics = self.db.query(
            PageTimeEvent.page_version_id,
            func.sum(PageTimeEvent.active_time_seconds).label('total_time'),
            func.count(PageTimeEvent.id).label('view_count'),
            func.avg(PageTimeEvent.active_time_seconds).label('avg_time')
        ).join(LearningSession).filter(
            LearningSession.id.in_([s.id for s in sessions])
        ).group_by(PageTimeEvent.page_version_id).all()
        
        return {
            "summary": {
                "total_sessions": total_sessions,
                "completed_sessions": completed_sessions,
                "completion_rate": completed_sessions / total_sessions if total_sessions > 0 else 0,
                "total_time_seconds": total_time_seconds,
                "average_session_time": total_time_seconds / total_sessions if total_sessions > 0 else 0
            },
            "page_analytics": [
                {
                    "page_version_id": analytics.page_version_id,
                    "total_time_seconds": analytics.total_time,
                    "view_count": analytics.view_count,
                    "average_time_seconds": float(analytics.avg_time) if analytics.avg_time else 0
                }
                for analytics in page_analytics
            ]
        }

    async def get_question_analytics(
        self,
        assessment_id: Optional[UUID] = None,
        question_id: Optional[UUID] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get question-level time analytics.
        Requirement 4.2: Track time spent per individual question
        """
        query = self.db.query(QuestionTimeEvent).join(AssessmentAttempt)
        
        # Apply filters
        if assessment_id:
            query = query.filter(AssessmentAttempt.assessment_id == str(assessment_id))
        if question_id:
            query = query.filter(QuestionTimeEvent.question_id == str(question_id))
        if start_date:
            query = query.filter(QuestionTimeEvent.enter_at >= start_date)
        if end_date:
            query = query.filter(QuestionTimeEvent.enter_at <= end_date)
        
        # Question-level analytics
        question_analytics = query.with_entities(
            QuestionTimeEvent.question_id,
            func.sum(QuestionTimeEvent.active_time_seconds).label('total_time'),
            func.count(QuestionTimeEvent.id).label('attempt_count'),
            func.avg(QuestionTimeEvent.active_time_seconds).label('avg_time'),
            func.min(QuestionTimeEvent.active_time_seconds).label('min_time'),
            func.max(QuestionTimeEvent.active_time_seconds).label('max_time')
        ).group_by(QuestionTimeEvent.question_id).all()
        
        return {
            "question_analytics": [
                {
                    "question_id": analytics.question_id,
                    "total_time_seconds": analytics.total_time,
                    "attempt_count": analytics.attempt_count,
                    "average_time_seconds": float(analytics.avg_time) if analytics.avg_time else 0,
                    "min_time_seconds": analytics.min_time,
                    "max_time_seconds": analytics.max_time
                }
                for analytics in question_analytics
            ]
        }

    async def get_user_time_summary(self, user_id: UUID) -> Dict[str, Any]:
        """
        Get comprehensive time summary for a specific user.
        """
        # Learning sessions summary
        sessions = self.db.query(LearningSession).filter(
            LearningSession.user_id == str(user_id)
        ).all()
        
        # Assessment attempts summary
        attempts = self.db.query(AssessmentAttempt).filter(
            AssessmentAttempt.user_id == str(user_id)
        ).all()
        
        total_learning_time = sum(session.total_time_seconds for session in sessions)
        total_assessment_time = sum(attempt.total_time_seconds for attempt in attempts)
        
        return {
            "user_id": str(user_id),
            "learning_summary": {
                "total_sessions": len(sessions),
                "completed_sessions": len([s for s in sessions if s.status == SessionStatus.COMPLETED]),
                "total_time_seconds": total_learning_time
            },
            "assessment_summary": {
                "total_attempts": len(attempts),
                "completed_attempts": len([a for a in attempts if a.status == AttemptStatus.SUBMITTED]),
                "total_time_seconds": total_assessment_time
            },
            "overall_time_seconds": total_learning_time + total_assessment_time
        }