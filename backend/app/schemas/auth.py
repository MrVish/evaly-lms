from typing import Optional, List
from pydantic import BaseModel, EmailStr, validator, Field
from app.models.user import TeamRole
from app.core.validation import (
    SecureBaseModel, 
    validate_password_strength, 
    validate_username,
    sanitize_text,
    SecureString
)


class LoginRequest(SecureBaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)
    
    @validator('email')
    def validate_email_format(cls, v):
        return v.lower().strip()


class TeamMembershipInfo(BaseModel):
    team_id: str
    role: str

    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    name: str
    team_memberships: List[TeamMembershipInfo] = []


class TokenData(BaseModel):
    user_id: Optional[str] = None


class UserRegistration(SecureBaseModel):
    email: EmailStr
    name: str = Field(..., min_length=2, max_length=100)
    password: str = Field(..., min_length=8, max_length=128)
    team_id: Optional[str] = None
    role: TeamRole = TeamRole.LEARNER
    
    @validator('email')
    def validate_email_format(cls, v):
        return v.lower().strip()
    
    @validator('name')
    def validate_name_format(cls, v):
        return validate_username(v)
    
    @validator('password')
    def validate_password_strength(cls, v):
        return validate_password_strength(v)


class TeamInvitation(SecureBaseModel):
    email: EmailStr
    team_id: str = Field(..., min_length=1)
    role: TeamRole
    
    @validator('email')
    def validate_email_format(cls, v):
        return v.lower().strip()


class PasswordChange(SecureBaseModel):
    current_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)
    
    @validator('new_password')
    def validate_new_password_strength(cls, v):
        return validate_password_strength(v)


class PasswordReset(SecureBaseModel):
    email: EmailStr
    
    @validator('email')
    def validate_email_format(cls, v):
        return v.lower().strip()


class PasswordResetConfirm(SecureBaseModel):
    token: str = Field(..., min_length=1, max_length=256)
    new_password: str = Field(..., min_length=8, max_length=128)
    
    @validator('new_password')
    def validate_new_password_strength(cls, v):
        return validate_password_strength(v)