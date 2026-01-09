"""
Pydantic schemas for enrollment and assignment management
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.models.enrollment import AssignmentStatus, AssignmentType


class ModuleAssignmentCreate(BaseModel):
    module_id: str = Field(..., description="ID of the module to assign")
    user_id: str = Field(..., description="ID of the user to assign to")
    assignment_type: AssignmentType = Field(default=AssignmentType.MANDATORY, description="Type of assignment")
    due_date: Optional[datetime] = Field(None, description="Due date for completion")
    notes: Optional[str] = Field(None, description="Additional notes for the assignment")


class BulkAssignmentCreate(BaseModel):
    module_id: str = Field(..., description="ID of the module to assign")
    user_ids: List[str] = Field(..., description="List of user IDs to assign to")
    assignment_type: AssignmentType = Field(default=AssignmentType.MANDATORY, description="Type of assignment")
    due_date: Optional[datetime] = Field(None, description="Due date for completion")
    notes: Optional[str] = Field(None, description="Additional notes for the assignment")


class ModuleAssignmentResponse(BaseModel):
    id: str
    module_id: str
    user_id: str
    assigned_by: str
    assignment_type: AssignmentType
    status: AssignmentStatus
    due_date: Optional[datetime]
    assigned_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    notes: Optional[str]

    class Config:
        from_attributes = True


class BulkAssignmentResponse(BaseModel):
    bulk_assignment_id: str
    total_users: int
    successful: int
    failed: int
    successful_assignments: List[Dict[str, str]]
    failed_assignments: List[Dict[str, str]]


class AssignmentStatusUpdate(BaseModel):
    status: AssignmentStatus = Field(..., description="New status for the assignment")


class EnrollmentGroupCreate(BaseModel):
    team_id: str = Field(..., description="ID of the team this group belongs to")
    name: str = Field(..., description="Name of the enrollment group")
    description: Optional[str] = Field(None, description="Description of the group")


class EnrollmentGroupResponse(BaseModel):
    id: str
    team_id: str
    name: str
    description: Optional[str]
    created_by: str
    created_at: datetime

    class Config:
        from_attributes = True


class GroupMembershipCreate(BaseModel):
    user_ids: List[str] = Field(..., description="List of user IDs to add to the group")


class GroupMembershipResponse(BaseModel):
    id: str
    group_id: str
    user_id: str
    added_by: str
    added_at: datetime

    class Config:
        from_attributes = True


class AssignmentSummary(BaseModel):
    """Summary statistics for assignments"""
    total_assignments: int
    assigned: int
    in_progress: int
    completed: int
    overdue: int
    completion_rate: float


class UserAssignmentSummary(BaseModel):
    """Assignment summary for a specific user"""
    user_id: str
    user_name: str
    user_email: str
    assignments: AssignmentSummary
    recent_assignments: List[ModuleAssignmentResponse]