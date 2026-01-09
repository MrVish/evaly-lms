"""
Progress tracking and completion service
Requirements: 8.1, 8.2, 8.4, 8.5
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, func, or_
from fastapi import HTTPException, status
from uuid import UUID
from datetime import datetime, timedelta

from app.models.user import User
from app.models.content import LearningModule, ModulePage
from app.models.assessment import Assessment
from app.models.tracking import AssessmentAttempt, AttemptStatus, LearningSession, PageTimeEvent
from app.models.progress import (
    CompletionRule, 
    ModuleProgress, 
    CompletionEvent, 
    CompletionNotification,
    CompletionRuleType,
    CompletionStatus
)
from app.schemas.progress import (
    CompletionRuleCreate,
    CompletionRuleUpdate,
    ModuleProgressResponse,
    CompletionNotificationResponse
)


class ProgressService:
    def __init__(self, db: Session):
        self.db = db

    # Completion Rules Management
    def create_completion_rule(self, module_id: str, rule_data: CompletionRuleCreate) -> CompletionRule:
        """Create a new completion rule for a module"""
        
        # Validate module exists
        module = self.db.query(LearningModule).filter(LearningModule.id == module_id).first()
        if not module:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Module not found"
            )
        
        # Validate rule configuration
        self._validate_rule_config(rule_data.rule_type, rule_data.rule_config)
        
        # Deactivate existing rules of the same type if replacing
        if rule_data.replace_existing:
            existing_rules = self.db.query(CompletionRule).filter(
                and_(
                    CompletionRule.module_id == module_id,
                    CompletionRule.rule_type == rule_data.rule_type,
                    CompletionRule.is_active == True
                )
            ).all()
            
            for rule in existing_rules:
                rule.is_active = False
        
        # Create new rule
        completion_rule = CompletionRule(
            module_id=module_id,
            rule_type=rule_data.rule_type,
            rule_config=rule_data.rule_config,
            is_active=True
        )
        
        self.db.add(completion_rule)
        self.db.commit()
        self.db.refresh(completion_rule)
        
        # Recalculate progress for all learners with this module
        self._recalculate_module_progress(module_id)
        
        return completion_rule

    def get_module_completion_rules(self, module_id: str) -> List[CompletionRule]:
        """Get all active completion rules for a module"""
        return self.db.query(CompletionRule).filter(
            and_(
                CompletionRule.module_id == module_id,
                CompletionRule.is_active == True
            )
        ).all()

    def update_completion_rule(self, rule_id: str, rule_data: CompletionRuleUpdate) -> CompletionRule:
        """Update an existing completion rule"""
        
        rule = self.db.query(CompletionRule).filter(CompletionRule.id == rule_id).first()
        if not rule:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Completion rule not found"
            )
        
        # Validate new configuration if provided
        if rule_data.rule_config is not None:
            self._validate_rule_config(rule.rule_type, rule_data.rule_config)
            rule.rule_config = rule_data.rule_config
        
        if rule_data.is_active is not None:
            rule.is_active = rule_data.is_active
        
        self.db.commit()
        self.db.refresh(rule)
        
        # Recalculate progress for affected module
        self._recalculate_module_progress(rule.module_id)
        
        return rule

    # Progress Calculation
    def calculate_user_module_progress(self, user_id: str, module_id: str) -> ModuleProgress:
        """Calculate and update progress for a user on a specific module"""
        
        # Get or create progress record
        progress = self.db.query(ModuleProgress).filter(
            and_(
                ModuleProgress.user_id == user_id,
                ModuleProgress.module_id == module_id
            )
        ).first()
        
        if not progress:
            progress = ModuleProgress(
                user_id=user_id,
                module_id=module_id
            )
            self.db.add(progress)
        
        # Calculate basic metrics
        self._calculate_basic_metrics(progress)
        
        # Apply completion rules
        self._apply_completion_rules(progress)
        
        # Update timestamps
        progress.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(progress)
        
        return progress

    def get_user_module_progress(self, user_id: str, module_id: str) -> Optional[ModuleProgress]:
        """Get existing progress record for a user and module"""
        return self.db.query(ModuleProgress).filter(
            and_(
                ModuleProgress.user_id == user_id,
                ModuleProgress.module_id == module_id
            )
        ).first()

    def get_user_all_progress(self, user_id: str) -> List[ModuleProgress]:
        """Get all progress records for a user"""
        return self.db.query(ModuleProgress).filter(
            ModuleProgress.user_id == user_id
        ).all()

    def update_progress_on_page_view(self, user_id: str, module_id: str, page_id: str):
        """Update progress when a user views a page"""
        
        progress = self.calculate_user_module_progress(user_id, module_id)
        
        # Create completion event
        event = CompletionEvent(
            progress_id=progress.id,
            event_type="page_viewed",
            event_data={"page_id": page_id}
        )
        self.db.add(event)
        
        # Check for notifications
        self._check_and_create_notifications(progress)
        
        self.db.commit()

    def update_progress_on_assessment_completion(self, user_id: str, module_id: str, attempt: AssessmentAttempt):
        """Update progress when a user completes an assessment"""
        
        progress = self.calculate_user_module_progress(user_id, module_id)
        
        # Update assessment-related fields
        progress.assessment_score = attempt.score_percentage
        progress.assessment_passed = attempt.passed
        
        # Create completion event
        event = CompletionEvent(
            progress_id=progress.id,
            event_type="assessment_completed",
            event_data={
                "attempt_id": attempt.id,
                "score": attempt.score_percentage,
                "passed": attempt.passed
            }
        )
        self.db.add(event)
        
        # Recalculate with new assessment data
        self._apply_completion_rules(progress)
        
        # Check for notifications
        self._check_and_create_notifications(progress)
        
        self.db.commit()

    # Notifications
    def get_user_notifications(self, user_id: str, unread_only: bool = False) -> List[CompletionNotification]:
        """Get completion notifications for a user"""
        
        query = self.db.query(CompletionNotification).filter(
            CompletionNotification.user_id == user_id
        )
        
        if unread_only:
            query = query.filter(CompletionNotification.is_read == False)
        
        return query.order_by(CompletionNotification.created_at.desc()).all()

    def mark_notification_read(self, notification_id: str, user_id: str):
        """Mark a notification as read"""
        
        notification = self.db.query(CompletionNotification).filter(
            and_(
                CompletionNotification.id == notification_id,
                CompletionNotification.user_id == user_id
            )
        ).first()
        
        if notification:
            notification.is_read = True
            self.db.commit()

    def mark_all_notifications_read(self, user_id: str):
        """Mark all notifications as read for a user"""
        
        self.db.query(CompletionNotification).filter(
            and_(
                CompletionNotification.user_id == user_id,
                CompletionNotification.is_read == False
            )
        ).update({"is_read": True})
        
        self.db.commit()

    # Private helper methods
    def _validate_rule_config(self, rule_type: CompletionRuleType, config: Dict[str, Any]):
        """Validate completion rule configuration"""
        
        if rule_type == CompletionRuleType.PAGES_VIEWED:
            if "percentage" not in config or not isinstance(config["percentage"], (int, float)):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Pages viewed rule requires 'percentage' field"
                )
            if not 0 <= config["percentage"] <= 100:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Percentage must be between 0 and 100"
                )
        
        elif rule_type == CompletionRuleType.TIME_SPENT:
            if "minimum_seconds" not in config or not isinstance(config["minimum_seconds"], int):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Time spent rule requires 'minimum_seconds' field"
                )
            if config["minimum_seconds"] < 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Minimum seconds must be non-negative"
                )
        
        elif rule_type == CompletionRuleType.ASSESSMENT_PASSED:
            if "required" not in config or not isinstance(config["required"], bool):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Assessment passed rule requires 'required' field"
                )
        
        elif rule_type == CompletionRuleType.COMBINED:
            if "rules" not in config or not isinstance(config["rules"], list):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Combined rule requires 'rules' array"
                )
            if "operator" not in config or config["operator"] not in ["AND", "OR"]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Combined rule requires 'operator' field with value 'AND' or 'OR'"
                )

    def _calculate_basic_metrics(self, progress: ModuleProgress):
        """Calculate basic progress metrics (pages, time, etc.)"""
        
        # Get total pages in module
        total_pages = self.db.query(func.count(ModulePage.id)).filter(
            ModulePage.module_id == progress.module_id
        ).scalar() or 0
        
        progress.total_pages = total_pages
        
        # Get completed pages (pages with time events)
        completed_pages_query = self.db.query(func.count(func.distinct(PageTimeEvent.page_version_id))).filter(
            PageTimeEvent.learning_session_id.in_(
                self.db.query(LearningSession.id).filter(
                    and_(
                        LearningSession.user_id == progress.user_id,
                        LearningSession.module_version_id.in_(
                            self.db.query(LearningModule.published_version_id).filter(
                                LearningModule.id == progress.module_id
                            )
                        )
                    )
                )
            )
        )
        
        progress.pages_completed = completed_pages_query.scalar() or 0
        
        # Get total time spent
        total_time = self.db.query(func.sum(LearningSession.total_time_seconds)).filter(
            and_(
                LearningSession.user_id == progress.user_id,
                LearningSession.module_version_id.in_(
                    self.db.query(LearningModule.published_version_id).filter(
                        LearningModule.id == progress.module_id
                    )
                )
            )
        ).scalar() or 0
        
        progress.time_spent_seconds = int(total_time)
        
        # Get last accessed time
        last_accessed = self.db.query(func.max(PageTimeEvent.exit_at)).filter(
            PageTimeEvent.learning_session_id.in_(
                self.db.query(LearningSession.id).filter(
                    and_(
                        LearningSession.user_id == progress.user_id,
                        LearningSession.module_version_id.in_(
                            self.db.query(LearningModule.published_version_id).filter(
                                LearningModule.id == progress.module_id
                            )
                        )
                    )
                )
            )
        ).scalar()
        
        progress.last_accessed_at = last_accessed
        
        # Calculate basic completion percentage
        if total_pages > 0:
            progress.completion_percentage = (progress.pages_completed / total_pages) * 100
        else:
            progress.completion_percentage = 0.0

    def _apply_completion_rules(self, progress: ModuleProgress):
        """Apply completion rules to determine final status"""
        
        # Get active completion rules for the module
        rules = self.get_module_completion_rules(progress.module_id)
        
        if not rules:
            # Default rule: complete when all pages viewed
            if progress.total_pages > 0 and progress.pages_completed >= progress.total_pages:
                progress.status = CompletionStatus.COMPLETED
                if not progress.completed_at:
                    progress.completed_at = datetime.utcnow()
            elif progress.pages_completed > 0:
                progress.status = CompletionStatus.IN_PROGRESS
            else:
                progress.status = CompletionStatus.NOT_STARTED
            return
        
        # Apply custom rules
        rule_results = []
        
        for rule in rules:
            result = self._evaluate_completion_rule(progress, rule)
            rule_results.append(result)
        
        # Determine overall completion based on rule results
        if any(rule_results):  # At least one rule is satisfied
            progress.status = CompletionStatus.COMPLETED
            if not progress.completed_at:
                progress.completed_at = datetime.utcnow()
        elif progress.pages_completed > 0 or progress.time_spent_seconds > 0:
            progress.status = CompletionStatus.IN_PROGRESS
        else:
            progress.status = CompletionStatus.NOT_STARTED

    def _evaluate_completion_rule(self, progress: ModuleProgress, rule: CompletionRule) -> bool:
        """Evaluate a single completion rule"""
        
        config = rule.rule_config
        
        if rule.rule_type == CompletionRuleType.PAGES_VIEWED:
            required_percentage = config.get("percentage", 100)
            if progress.total_pages > 0:
                actual_percentage = (progress.pages_completed / progress.total_pages) * 100
                return actual_percentage >= required_percentage
            return False
        
        elif rule.rule_type == CompletionRuleType.TIME_SPENT:
            minimum_seconds = config.get("minimum_seconds", 0)
            return progress.time_spent_seconds >= minimum_seconds
        
        elif rule.rule_type == CompletionRuleType.ASSESSMENT_PASSED:
            required = config.get("required", True)
            if required:
                return progress.assessment_passed is True
            return True  # If not required, always satisfied
        
        elif rule.rule_type == CompletionRuleType.COMBINED:
            sub_rules = config.get("rules", [])
            operator = config.get("operator", "AND")
            
            sub_results = []
            for sub_rule_config in sub_rules:
                # Create temporary rule object for evaluation
                temp_rule = CompletionRule(
                    rule_type=CompletionRuleType(sub_rule_config["type"]),
                    rule_config=sub_rule_config["config"]
                )
                sub_results.append(self._evaluate_completion_rule(progress, temp_rule))
            
            if operator == "AND":
                return all(sub_results)
            else:  # OR
                return any(sub_results)
        
        return False

    def _check_and_create_notifications(self, progress: ModuleProgress):
        """Check if notifications should be created for progress milestones"""
        
        # Check for module completion notification
        if progress.status == CompletionStatus.COMPLETED:
            # Check if notification already exists
            existing = self.db.query(CompletionNotification).filter(
                and_(
                    CompletionNotification.user_id == progress.user_id,
                    CompletionNotification.module_id == progress.module_id,
                    CompletionNotification.notification_type == "module_completed"
                )
            ).first()
            
            if not existing:
                module = self.db.query(LearningModule).filter(
                    LearningModule.id == progress.module_id
                ).first()
                
                notification = CompletionNotification(
                    user_id=progress.user_id,
                    module_id=progress.module_id,
                    notification_type="module_completed",
                    title="Module Completed!",
                    message=f"Congratulations! You have completed the module '{module.title}'."
                )
                self.db.add(notification)
        
        # Check for milestone notifications (e.g., 50% completion)
        milestones = [25, 50, 75]
        for milestone in milestones:
            if progress.completion_percentage >= milestone:
                # Check if milestone notification already exists
                existing = self.db.query(CompletionNotification).filter(
                    and_(
                        CompletionNotification.user_id == progress.user_id,
                        CompletionNotification.module_id == progress.module_id,
                        CompletionNotification.notification_type == f"milestone_{milestone}"
                    )
                ).first()
                
                if not existing:
                    module = self.db.query(LearningModule).filter(
                        LearningModule.id == progress.module_id
                    ).first()
                    
                    notification = CompletionNotification(
                        user_id=progress.user_id,
                        module_id=progress.module_id,
                        notification_type=f"milestone_{milestone}",
                        title=f"{milestone}% Progress Milestone",
                        message=f"Great progress! You're {milestone}% through '{module.title}'."
                    )
                    self.db.add(notification)

    def _recalculate_module_progress(self, module_id: str):
        """Recalculate progress for all users with progress on a module"""
        
        progress_records = self.db.query(ModuleProgress).filter(
            ModuleProgress.module_id == module_id
        ).all()
        
        for progress in progress_records:
            self._calculate_basic_metrics(progress)
            self._apply_completion_rules(progress)
            progress.updated_at = datetime.utcnow()
        
        self.db.commit()