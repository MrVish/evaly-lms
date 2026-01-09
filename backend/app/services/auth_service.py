from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime
from app.models.user import User, Team, TeamMembership, UserStatus, TeamRole
from app.core.security import verify_password, get_password_hash, create_access_token
from app.schemas.auth import LoginRequest, LoginResponse, UserRegistration, TeamInvitation


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        user = self.db.query(User).filter(User.email == email).first()
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    def login(self, login_request: LoginRequest) -> LoginResponse:
        """Login user and return JWT token"""
        user = self.authenticate_user(login_request.email, login_request.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        if user.status != UserStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Account is not active"
            )
        
        # Update last login time
        user.last_login_at = datetime.utcnow()
        self.db.commit()
        
        # Get user's team memberships
        team_memberships = self.db.query(TeamMembership).filter(
            TeamMembership.user_id == user.id
        ).all()
        
        # Create access token
        access_token = create_access_token(subject=user.id)
        
        return LoginResponse(
            access_token=access_token,
            user_id=user.id,
            email=user.email,
            name=user.name,
            team_memberships=[
                {
                    "team_id": str(membership.team_id),
                    "role": membership.role.value
                }
                for membership in team_memberships
            ]
        )

    def register_user(self, registration: UserRegistration) -> User:
        """Register a new user"""
        # Check if user already exists
        existing_user = self.db.query(User).filter(User.email == registration.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Create new user
        hashed_password = get_password_hash(registration.password)
        user = User(
            email=registration.email,
            name=registration.name,
            hashed_password=hashed_password,
            status=UserStatus.ACTIVE
        )
        
        self.db.add(user)
        self.db.flush()  # Get the user ID
        
        # Add team membership if team_id provided
        if registration.team_id:
            team = self.db.query(Team).filter(Team.id == registration.team_id).first()
            if not team:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Team not found"
                )
            
            membership = TeamMembership(
                user_id=user.id,
                team_id=registration.team_id,
                role=registration.role
            )
            self.db.add(membership)
        
        self.db.commit()
        self.db.refresh(user)
        return user

    def invite_user_to_team(self, invitation: TeamInvitation, inviter_user_id: str) -> TeamMembership:
        """Invite a user to join a team"""
        # Check if inviter has permission to invite users to this team
        inviter_membership = self.db.query(TeamMembership).filter(
            TeamMembership.user_id == inviter_user_id,
            TeamMembership.team_id == invitation.team_id,
            TeamMembership.role.in_([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN])
        ).first()
        
        if not inviter_membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to invite users to this team"
            )
        
        # Check if team exists
        team = self.db.query(Team).filter(Team.id == invitation.team_id).first()
        if not team:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Team not found"
            )
        
        # Check if user exists
        user = self.db.query(User).filter(User.email == invitation.email).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Check if user is already a member of this team
        existing_membership = self.db.query(TeamMembership).filter(
            TeamMembership.user_id == user.id,
            TeamMembership.team_id == invitation.team_id
        ).first()
        
        if existing_membership:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is already a member of this team"
            )
        
        # Create team membership
        membership = TeamMembership(
            user_id=user.id,
            team_id=invitation.team_id,
            role=invitation.role
        )
        
        self.db.add(membership)
        self.db.commit()
        self.db.refresh(membership)
        return membership

    def change_password(self, user_id: str, current_password: str, new_password: str) -> bool:
        """Change user password"""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        if not verify_password(current_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect"
            )
        
        user.hashed_password = get_password_hash(new_password)
        self.db.commit()
        return True

    def update_user_role(self, user_id: str, team_id: str, new_role: TeamRole, updater_user_id: str) -> TeamMembership:
        """Update user role in a team"""
        # Check if updater has permission
        updater_membership = self.db.query(TeamMembership).filter(
            TeamMembership.user_id == updater_user_id,
            TeamMembership.team_id == team_id,
            TeamMembership.role.in_([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN])
        ).first()
        
        if not updater_membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update user roles in this team"
            )
        
        # Get the membership to update
        membership = self.db.query(TeamMembership).filter(
            TeamMembership.user_id == user_id,
            TeamMembership.team_id == team_id
        ).first()
        
        if not membership:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User is not a member of this team"
            )
        
        membership.role = new_role
        self.db.commit()
        self.db.refresh(membership)
        return membership

    def remove_user_from_team(self, user_id: str, team_id: str, remover_user_id: str) -> bool:
        """Remove user from a team"""
        # Check if remover has permission
        remover_membership = self.db.query(TeamMembership).filter(
            TeamMembership.user_id == remover_user_id,
            TeamMembership.team_id == team_id,
            TeamMembership.role.in_([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN])
        ).first()
        
        if not remover_membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to remove users from this team"
            )
        
        # Get the membership to remove
        membership = self.db.query(TeamMembership).filter(
            TeamMembership.user_id == user_id,
            TeamMembership.team_id == team_id
        ).first()
        
        if not membership:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User is not a member of this team"
            )
        
        self.db.delete(membership)
        self.db.commit()
        return True