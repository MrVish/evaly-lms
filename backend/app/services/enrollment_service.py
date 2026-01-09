"""
Service for managing module assignments and enrollments
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from fastapi import HTTPException

from app.models.enrollment import (
    ModuleAssignment, BulkAssignment, EnrollmentGroup, GroupMembership,
    AssignmentStatus, AssignmentType
)
from app.models.user import User, TeamMembership, TeamRole
from app.models.content import LearningModule
from app.models.progress import ModuleProgress, CompletionStatus
from app.services.audit_service import AuditService


class EnrollmentService:
    def __init__(self, db: Session):
        self.db = db
        self.audit_service = AuditService(db)

    def assign_module_to_user(
        self,
        module_id: str,
        user_id: str,
        assigned_by: User,
        assignment_type: AssignmentType = AssignmentType.MANDATORY,
        due_date: Optional[datetime] = None,
        notes: Optional[str] = None
    ) -> ModuleAssignment:
        """Assign a learning module to a specific user"""
        
        # Verify module exists and assigner has permission
        module = self.db.query(LearningModule).filter(LearningModule.id == module_id).first()
        if not module:
            raise HTTPException(status_code=404, detail="Module not found")
        
        # Verify user exists
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Check if assignment already exists
        existing = self.db.query(ModuleAssignment).filter(
            and_(
                ModuleAssignment.module_id == module_id,
                ModuleAssignment.user_id == user_id
            )
        ).first()
        
        if existing:
            raise HTTPException(status_code=400, detail="User already assigned to this module")
        
        # Create assignment
        assignment = ModuleAssignment(
            module_id=module_id,
            user_id=user_id,
            assigned_by=assigned_by.id,
            assignment_type=assignment_type,
            due_date=due_date,
            notes=notes
        )
        
        self.db.add(assignment)
        self.db.commit()
        self.db.refresh(assignment)
        
        # Create initial progress record
        progress = ModuleProgress(
            user_id=user_id,
            module_id=module_id,
            status=CompletionStatus.NOT_STARTED
        )
        self.db.add(progress)
        self.db.commit()
        
        # Log assignment
        self.audit_service.log_activity(
            user_id=assigned_by.id,
            action="module_assigned",
            resource_type="module_assignment",
            resource_id=assignment.id,
            details={
                "module_id": module_id,
                "assigned_user_id": user_id,
                "assignment_type": assignment_type.value,
                "due_date": due_date.isoformat() if due_date else None
            }
        )
        
        return assignment

    def bulk_assign_module(
        self,
        module_id: str,
        user_ids: List[str],
        assigned_by: User,
        assignment_type: AssignmentType = AssignmentType.MANDATORY,
        due_date: Optional[datetime] = None,
        notes: Optional[str] = None
    ) -> Dict[str, Any]:
        """Assign a module to multiple users"""
        
        # Verify module exists
        module = self.db.query(LearningModule).filter(LearningModule.id == module_id).first()
        if not module:
            raise HTTPException(status_code=404, detail="Module not found")
        
        # Track bulk assignment
        bulk_assignment = BulkAssignment(
            module_id=module_id,
            assigned_by=assigned_by.id,
            assignment_type=assignment_type,
            due_date=due_date,
            user_count=str(len(user_ids)),
            notes=notes
        )
        self.db.add(bulk_assignment)
        
        successful_assignments = []
        failed_assignments = []
        
        for user_id in user_ids:
            try:
                assignment = self.assign_module_to_user(
                    module_id=module_id,
                    user_id=user_id,
                    assigned_by=assigned_by,
                    assignment_type=assignment_type,
                    due_date=due_date,
                    notes=notes
                )
                successful_assignments.append({
                    "user_id": user_id,
                    "assignment_id": assignment.id
                })
            except Exception as e:
                failed_assignments.append({
                    "user_id": user_id,
                    "error": str(e)
                })
        
        self.db.commit()
        
        return {
            "bulk_assignment_id": bulk_assignment.id,
            "total_users": len(user_ids),
            "successful": len(successful_assignments),
            "failed": len(failed_assignments),
            "successful_assignments": successful_assignments,
            "failed_assignments": failed_assignments
        }

    def get_user_assignments(
        self,
        user_id: str,
        status_filter: Optional[AssignmentStatus] = None
    ) -> List[ModuleAssignment]:
        """Get all assignments for a user"""
        
        query = self.db.query(ModuleAssignment).filter(ModuleAssignment.user_id == user_id)
        
        if status_filter:
            query = query.filter(ModuleAssignment.status == status_filter)
        
        return query.all()

    def get_module_assignments(
        self,
        module_id: str,
        status_filter: Optional[AssignmentStatus] = None
    ) -> List[ModuleAssignment]:
        """Get all assignments for a module"""
        
        query = self.db.query(ModuleAssignment).filter(ModuleAssignment.module_id == module_id)
        
        if status_filter:
            query = query.filter(ModuleAssignment.status == status_filter)
        
        return query.all()

    def update_assignment_status(
        self,
        assignment_id: str,
        new_status: AssignmentStatus,
        updated_by: User
    ) -> ModuleAssignment:
        """Update assignment status"""
        
        assignment = self.db.query(ModuleAssignment).filter(
            ModuleAssignment.id == assignment_id
        ).first()
        
        if not assignment:
            raise HTTPException(status_code=404, detail="Assignment not found")
        
        old_status = assignment.status
        assignment.status = new_status
        
        # Update timestamps based on status
        if new_status == AssignmentStatus.IN_PROGRESS and not assignment.started_at:
            assignment.started_at = datetime.utcnow()
        elif new_status == AssignmentStatus.COMPLETED and not assignment.completed_at:
            assignment.completed_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(assignment)
        
        # Log status change
        self.audit_service.log_activity(
            user_id=updated_by.id,
            action="assignment_status_updated",
            resource_type="module_assignment",
            resource_id=assignment_id,
            details={
                "old_status": old_status.value,
                "new_status": new_status.value,
                "user_id": assignment.user_id,
                "module_id": assignment.module_id
            }
        )
        
        return assignment

    def create_enrollment_group(
        self,
        team_id: str,
        name: str,
        description: Optional[str],
        created_by: User
    ) -> EnrollmentGroup:
        """Create an enrollment group for bulk management"""
        
        group = EnrollmentGroup(
            team_id=team_id,
            name=name,
            description=description,
            created_by=created_by.id
        )
        
        self.db.add(group)
        self.db.commit()
        self.db.refresh(group)
        
        return group

    def add_users_to_group(
        self,
        group_id: str,
        user_ids: List[str],
        added_by: User
    ) -> Dict[str, Any]:
        """Add users to an enrollment group"""
        
        group = self.db.query(EnrollmentGroup).filter(EnrollmentGroup.id == group_id).first()
        if not group:
            raise HTTPException(status_code=404, detail="Enrollment group not found")
        
        successful_additions = []
        failed_additions = []
        
        for user_id in user_ids:
            # Check if user already in group
            existing = self.db.query(GroupMembership).filter(
                and_(
                    GroupMembership.group_id == group_id,
                    GroupMembership.user_id == user_id
                )
            ).first()
            
            if existing:
                failed_additions.append({
                    "user_id": user_id,
                    "error": "User already in group"
                })
                continue
            
            # Verify user exists
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                failed_additions.append({
                    "user_id": user_id,
                    "error": "User not found"
                })
                continue
            
            membership = GroupMembership(
                group_id=group_id,
                user_id=user_id,
                added_by=added_by.id
            )
            
            self.db.add(membership)
            successful_additions.append({"user_id": user_id})
        
        self.db.commit()
        
        return {
            "group_id": group_id,
            "total_users": len(user_ids),
            "successful": len(successful_additions),
            "failed": len(failed_additions),
            "successful_additions": successful_additions,
            "failed_additions": failed_additions
        }

    def assign_module_to_group(
        self,
        module_id: str,
        group_id: str,
        assigned_by: User,
        assignment_type: AssignmentType = AssignmentType.MANDATORY,
        due_date: Optional[datetime] = None,
        notes: Optional[str] = None
    ) -> Dict[str, Any]:
        """Assign a module to all users in an enrollment group"""
        
        # Get all users in the group
        memberships = self.db.query(GroupMembership).filter(
            GroupMembership.group_id == group_id
        ).all()
        
        user_ids = [membership.user_id for membership in memberships]
        
        if not user_ids:
            raise HTTPException(status_code=400, detail="No users found in enrollment group")
        
        # Use bulk assignment
        return self.bulk_assign_module(
            module_id=module_id,
            user_ids=user_ids,
            assigned_by=assigned_by,
            assignment_type=assignment_type,
            due_date=due_date,
            notes=f"Assigned to enrollment group: {group_id}. {notes or ''}"
        )

    def get_overdue_assignments(self, team_id: Optional[str] = None) -> List[ModuleAssignment]:
        """Get assignments that are overdue"""
        
        query = self.db.query(ModuleAssignment).filter(
            and_(
                ModuleAssignment.due_date < datetime.utcnow(),
                ModuleAssignment.status.in_([AssignmentStatus.ASSIGNED, AssignmentStatus.IN_PROGRESS])
            )
        )
        
        if team_id:
            query = query.join(LearningModule).filter(LearningModule.team_id == team_id)
        
        return query.all()