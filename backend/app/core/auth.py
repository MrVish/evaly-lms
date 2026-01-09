from typing import Optional, List
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.security import verify_token
from app.models.user import User, TeamMembership, TeamRole
from app.schemas.auth import TokenData

security = HTTPBearer()


class TeamUser:
    """Wrapper class to represent a user with their current team context"""
    def __init__(self, user: User, team_id: str, role: TeamRole):
        self.user = user
        self.team_id = team_id
        self.role = role
        # Delegate user attributes
        self.id = user.id
        self.email = user.email
        self.name = user.name
        self.status = user.status
        self.created_at = user.created_at
        self.last_login_at = user.last_login_at


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    user_id = verify_token(credentials.credentials)
    if user_id is None:
        raise credentials_exception
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    
    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Get current active user (not suspended/inactive)"""
    from app.models.user import UserStatus
    if current_user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Inactive user"
        )
    return current_user


def get_current_team_user(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> TeamUser:
    """Get current user with their primary team context"""
    # For now, we'll use the user's first team membership as their primary team
    # In a real implementation, this could be determined by a header, session, or user preference
    team_membership = db.query(TeamMembership).filter(
        TeamMembership.user_id == current_user.id
    ).first()
    
    if not team_membership:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not a member of any team"
        )
    
    return TeamUser(current_user, team_membership.team_id, team_membership.role)


def require_roles(allowed_roles: List[TeamRole]):
    """Dependency factory for role-based access control"""
    def role_checker(
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
    ) -> User:
        # Platform admins have access to everything
        platform_admin_membership = db.query(TeamMembership).filter(
            TeamMembership.user_id == current_user.id,
            TeamMembership.role == TeamRole.PLATFORM_ADMIN
        ).first()
        
        if platform_admin_membership:
            return current_user
        
        # Check if user has any of the required roles
        user_roles = db.query(TeamMembership).filter(
            TeamMembership.user_id == current_user.id,
            TeamMembership.role.in_(allowed_roles)
        ).all()
        
        if not user_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
        
        return current_user
    
    return role_checker


def require_team_access(team_id: str):
    """Dependency factory for team-scoped access control"""
    def team_access_checker(
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
    ) -> User:
        # Platform admins have access to all teams
        platform_admin_membership = db.query(TeamMembership).filter(
            TeamMembership.user_id == current_user.id,
            TeamMembership.role == TeamRole.PLATFORM_ADMIN
        ).first()
        
        if platform_admin_membership:
            return current_user
        
        # Check if user is a member of the specified team
        team_membership = db.query(TeamMembership).filter(
            TeamMembership.user_id == current_user.id,
            TeamMembership.team_id == team_id
        ).first()
        
        if not team_membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to this team"
            )
        
        return current_user
    
    return team_access_checker


def require_team_role(team_id: str, allowed_roles: List[TeamRole]):
    """Dependency factory for team-scoped role-based access control"""
    def team_role_checker(
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
    ) -> User:
        # Platform admins have access to everything
        platform_admin_membership = db.query(TeamMembership).filter(
            TeamMembership.user_id == current_user.id,
            TeamMembership.role == TeamRole.PLATFORM_ADMIN
        ).first()
        
        if platform_admin_membership:
            return current_user
        
        # Check if user has required role in the specified team
        team_membership = db.query(TeamMembership).filter(
            TeamMembership.user_id == current_user.id,
            TeamMembership.team_id == team_id,
            TeamMembership.role.in_(allowed_roles)
        ).first()
        
        if not team_membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions for this team"
            )
        
        return current_user
    
    return team_role_checker


def get_user_teams(user: User, db: Session) -> List[TeamMembership]:
    """Get all team memberships for a user"""
    return db.query(TeamMembership).filter(
        TeamMembership.user_id == user.id
    ).all()


def is_platform_admin(user: User, db: Session) -> bool:
    """Check if user is a platform admin"""
    platform_admin_membership = db.query(TeamMembership).filter(
        TeamMembership.user_id == user.id,
        TeamMembership.role == TeamRole.PLATFORM_ADMIN
    ).first()
    return platform_admin_membership is not None


def is_team_admin(user: User, team_id: str, db: Session) -> bool:
    """Check if user is an admin of a specific team"""
    team_admin_membership = db.query(TeamMembership).filter(
        TeamMembership.user_id == user.id,
        TeamMembership.team_id == team_id,
        TeamMembership.role.in_([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN])
    ).first()
    return team_admin_membership is not None