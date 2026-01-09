from typing import Optional, List
from pydantic import BaseModel, EmailStr
from datetime import datetime
from uuid import UUID
from app.models.user import TeamRole, UserStatus


# User info for team membership
class TeamMemberUser(BaseModel):
    id: UUID
    email: str
    name: str
    status: UserStatus
    
    class Config:
        from_attributes = True


# Team membership with user details
class TeamMembershipWithUser(BaseModel):
    id: UUID
    team_id: UUID
    user_id: UUID
    role: TeamRole
    created_at: datetime
    user: TeamMemberUser
    
    class Config:
        from_attributes = True


# Team membership management schemas
class TeamMembershipCreate(BaseModel):
    user_id: UUID
    role: TeamRole


class TeamMembershipUpdate(BaseModel):
    role: TeamRole


# User invitation schema
class UserInvitation(BaseModel):
    email: EmailStr
    name: str
    team_id: UUID
    role: TeamRole


# Admin dashboard statistics
class AdminDashboardStats(BaseModel):
    total_users: int
    active_users: int
    total_teams: int
    total_modules: int
    published_modules: int
    total_assessments: int
    recent_activity_count: int
    
    class Config:
        from_attributes = True


# Content overview for admin dashboard
class ContentOverview(BaseModel):
    module_id: UUID
    module_title: str
    team_name: str
    status: str
    published_version: Optional[int] = None
    last_updated: datetime
    created_by_name: str
    total_pages: int
    has_assessment: bool
    
    class Config:
        from_attributes = True


# System configuration schemas
class SystemConfig(BaseModel):
    max_file_upload_size: int = 10485760  # 10MB default
    session_timeout_minutes: int = 480  # 8 hours default
    max_assessment_attempts: int = 3
    default_pass_percentage: int = 70
    enable_audit_logging: bool = True
    enable_time_tracking: bool = True
    maintenance_mode: bool = False
    
    class Config:
        from_attributes = True


class SystemConfigUpdate(BaseModel):
    max_file_upload_size: Optional[int] = None
    session_timeout_minutes: Optional[int] = None
    max_assessment_attempts: Optional[int] = None
    default_pass_percentage: Optional[int] = None
    enable_audit_logging: Optional[bool] = None
    enable_time_tracking: Optional[bool] = None
    maintenance_mode: Optional[bool] = None