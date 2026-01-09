from typing import Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime
from uuid import UUID
from app.models.user import UserStatus, TeamRole


# User schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str
    status: UserStatus = UserStatus.ACTIVE


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    status: Optional[UserStatus] = None


class User(UserBase):
    id: UUID
    created_at: datetime
    last_login_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Team schemas
class TeamBase(BaseModel):
    name: str


class TeamCreate(TeamBase):
    pass


class Team(TeamBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


# Team membership schemas
class TeamMembershipBase(BaseModel):
    role: TeamRole


class TeamMembership(TeamMembershipBase):
    id: UUID
    team_id: UUID
    user_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True