from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.auth import (
    get_current_active_user, 
    require_roles, 
    require_team_role,
    get_user_teams
)
from app.models.user import User, TeamMembership, TeamRole
from app.schemas.auth import (
    LoginRequest, 
    LoginResponse, 
    UserRegistration, 
    TeamInvitation,
    PasswordChange
)
from app.schemas.user import User as UserSchema, TeamMembership as TeamMembershipSchema
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
def login(login_request: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate user and return JWT token"""
    auth_service = AuthService(db)
    return auth_service.login(login_request)


@router.post("/register", response_model=UserSchema)
def register(
    registration: UserRegistration, 
    db: Session = Depends(get_db)
):
    """Register a new user"""
    auth_service = AuthService(db)
    return auth_service.register_user(registration)


@router.get("/me", response_model=UserSchema)
def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """Get current user information"""
    return current_user


@router.get("/me/teams", response_model=List[TeamMembershipSchema])
def get_my_teams(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current user's team memberships"""
    return get_user_teams(current_user, db)


@router.post("/change-password")
def change_password(
    password_change: PasswordChange,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Change current user's password"""
    auth_service = AuthService(db)
    auth_service.change_password(
        current_user.id,
        password_change.current_password,
        password_change.new_password
    )
    return {"message": "Password changed successfully"}


@router.post("/invite-user", response_model=TeamMembershipSchema)
def invite_user_to_team(
    invitation: TeamInvitation,
    current_user: User = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN])),
    db: Session = Depends(get_db)
):
    """Invite a user to join a team (requires team admin or platform admin role)"""
    auth_service = AuthService(db)
    return auth_service.invite_user_to_team(invitation, current_user.id)


@router.put("/teams/{team_id}/users/{user_id}/role", response_model=TeamMembershipSchema)
def update_user_role(
    team_id: str,
    user_id: str,
    new_role: TeamRole,
    current_user: User = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN])),
    db: Session = Depends(get_db)
):
    """Update a user's role in a team"""
    auth_service = AuthService(db)
    return auth_service.update_user_role(user_id, team_id, new_role, current_user.id)


@router.delete("/teams/{team_id}/users/{user_id}")
def remove_user_from_team(
    team_id: str,
    user_id: str,
    current_user: User = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN])),
    db: Session = Depends(get_db)
):
    """Remove a user from a team"""
    auth_service = AuthService(db)
    auth_service.remove_user_from_team(user_id, team_id, current_user.id)
    return {"message": "User removed from team successfully"}


@router.post("/logout")
def logout():
    """Logout user (client should discard the token)"""
    return {"message": "Successfully logged out"}


# Admin endpoints for user management
@router.get("/users", response_model=List[UserSchema])
def list_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(require_roles([TeamRole.PLATFORM_ADMIN])),
    db: Session = Depends(get_db)
):
    """List all users (platform admin only)"""
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.put("/users/{user_id}/status")
def update_user_status(
    user_id: str,
    status: str,
    current_user: User = Depends(require_roles([TeamRole.PLATFORM_ADMIN])),
    db: Session = Depends(get_db)
):
    """Update user status (platform admin only)"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.status = status
    db.commit()
    return {"message": "User status updated successfully"}