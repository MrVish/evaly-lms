"""
API endpoints for enrollment and assignment management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime

from app.db.session import get_db
from app.core.auth import get_current_active_user, require_roles
from app.models.user import User, TeamRole
from app.models.enrollment import ModuleAssignment, AssignmentStatus, AssignmentType
from app.services.enrollment_service import EnrollmentService
from app.schemas.enrollment import (
    ModuleAssignmentCreate,
    ModuleAssignmentResponse,
    BulkAssignmentCreate,
    BulkAssignmentResponse,
    EnrollmentGroupCreate,
    EnrollmentGroupResponse,
    GroupMembershipCreate,
    AssignmentStatusUpdate
)

router = APIRouter()


def get_enrollment_service(db: Session = Depends(get_db)) -> EnrollmentService:
    return EnrollmentService(db)


@router.post("/assignments", response_model=ModuleAssignmentResponse)
def assign_module_to_user(
    assignment_data: ModuleAssignmentCreate,
    current_user: User = Depends(require_roles([TeamRole.TEAM_ADMIN, TeamRole.MANAGER, TeamRole.PLATFORM_ADMIN])),
    service: EnrollmentService = Depends(get_enrollment_service)
):
    """Assign a learning module to a specific user"""
    return service.assign_module_to_user(
        module_id=assignment_data.module_id,
        user_id=assignment_data.user_id,
        assigned_by=current_user,
        assignment_type=assignment_data.assignment_type,
        due_date=assignment_data.due_date,
        notes=assignment_data.notes
    )


@router.post("/assignments/bulk", response_model=BulkAssignmentResponse)
def bulk_assign_module(
    assignment_data: BulkAssignmentCreate,
    current_user: User = Depends(require_roles([TeamRole.TEAM_ADMIN, TeamRole.MANAGER, TeamRole.PLATFORM_ADMIN])),
    service: EnrollmentService = Depends(get_enrollment_service)
):
    """Assign a learning module to multiple users"""
    return service.bulk_assign_module(
        module_id=assignment_data.module_id,
        user_ids=assignment_data.user_ids,
        assigned_by=current_user,
        assignment_type=assignment_data.assignment_type,
        due_date=assignment_data.due_date,
        notes=assignment_data.notes
    )


@router.get("/assignments/user/{user_id}", response_model=List[ModuleAssignmentResponse])
def get_user_assignments(
    user_id: str,
    status_filter: Optional[AssignmentStatus] = None,
    current_user: User = Depends(require_roles([TeamRole.TEAM_ADMIN, TeamRole.MANAGER, TeamRole.PLATFORM_ADMIN])),
    service: EnrollmentService = Depends(get_enrollment_service)
):
    """Get all assignments for a specific user"""
    return service.get_user_assignments(user_id, status_filter)


@router.get("/assignments/module/{module_id}", response_model=List[ModuleAssignmentResponse])
def get_module_assignments(
    module_id: str,
    status_filter: Optional[AssignmentStatus] = None,
    current_user: User = Depends(require_roles([TeamRole.TEAM_ADMIN, TeamRole.MANAGER, TeamRole.PLATFORM_ADMIN])),
    service: EnrollmentService = Depends(get_enrollment_service)
):
    """Get all assignments for a specific module"""
    return service.get_module_assignments(module_id, status_filter)


@router.put("/assignments/{assignment_id}/status", response_model=ModuleAssignmentResponse)
def update_assignment_status(
    assignment_id: str,
    status_update: AssignmentStatusUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update the status of an assignment (learners can update their own assignments)"""
    
    # Get the assignment
    assignment = db.query(ModuleAssignment).filter(
        ModuleAssignment.id == assignment_id
    ).first()
    
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    
    # Allow learners to update their own assignments, or admins to update any
    if assignment.user_id != current_user.id:
        # Check if user has admin permissions
        from app.core.auth import get_user_teams
        user_teams = get_user_teams(current_user, db)
        is_admin = any(
            membership.role in [TeamRole.TEAM_ADMIN, TeamRole.MANAGER, TeamRole.PLATFORM_ADMIN]
            for membership in user_teams
        )
        
        if not is_admin:
            raise HTTPException(status_code=403, detail="Not enough permissions")
    
    # Update the assignment status
    assignment.status = status_update.status
    
    # Update timestamps based on status
    if status_update.status == AssignmentStatus.IN_PROGRESS and not assignment.started_at:
        assignment.started_at = datetime.utcnow()
    elif status_update.status == AssignmentStatus.COMPLETED and not assignment.completed_at:
        assignment.completed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(assignment)
    
    return assignment


@router.post("/groups", response_model=EnrollmentGroupResponse)
def create_enrollment_group(
    group_data: EnrollmentGroupCreate,
    current_user: User = Depends(require_roles([TeamRole.TEAM_ADMIN, TeamRole.MANAGER, TeamRole.PLATFORM_ADMIN])),
    service: EnrollmentService = Depends(get_enrollment_service)
):
    """Create an enrollment group for bulk management"""
    return service.create_enrollment_group(
        team_id=group_data.team_id,
        name=group_data.name,
        description=group_data.description,
        created_by=current_user
    )


@router.post("/groups/{group_id}/members")
def add_users_to_group(
    group_id: str,
    membership_data: GroupMembershipCreate,
    current_user: User = Depends(require_roles([TeamRole.TEAM_ADMIN, TeamRole.MANAGER, TeamRole.PLATFORM_ADMIN])),
    service: EnrollmentService = Depends(get_enrollment_service)
):
    """Add users to an enrollment group"""
    return service.add_users_to_group(
        group_id=group_id,
        user_ids=membership_data.user_ids,
        added_by=current_user
    )


@router.post("/groups/{group_id}/assign-module")
def assign_module_to_group(
    group_id: str,
    assignment_data: ModuleAssignmentCreate,
    current_user: User = Depends(require_roles([TeamRole.TEAM_ADMIN, TeamRole.MANAGER, TeamRole.PLATFORM_ADMIN])),
    service: EnrollmentService = Depends(get_enrollment_service)
):
    """Assign a module to all users in an enrollment group"""
    return service.assign_module_to_group(
        module_id=assignment_data.module_id,
        group_id=group_id,
        assigned_by=current_user,
        assignment_type=assignment_data.assignment_type,
        due_date=assignment_data.due_date,
        notes=assignment_data.notes
    )


@router.get("/assignments/overdue")
def get_overdue_assignments(
    team_id: Optional[str] = None,
    current_user: User = Depends(require_roles([TeamRole.TEAM_ADMIN, TeamRole.MANAGER, TeamRole.PLATFORM_ADMIN])),
    service: EnrollmentService = Depends(get_enrollment_service)
):
    """Get assignments that are overdue"""
    return service.get_overdue_assignments(team_id)


@router.get("/my-assignments", response_model=List[ModuleAssignmentResponse])
def get_my_assignments(
    status_filter: Optional[AssignmentStatus] = None,
    current_user: User = Depends(get_current_active_user),
    service: EnrollmentService = Depends(get_enrollment_service)
):
    """Get assignments for the current user (learner endpoint)"""
    return service.get_user_assignments(current_user.id, status_filter)