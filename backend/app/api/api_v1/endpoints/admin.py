from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.core.auth import get_current_active_user, require_roles, is_platform_admin
from app.schemas.user import User, UserCreate, UserUpdate, Team, TeamCreate, TeamMembership
from app.schemas.admin import (
    TeamMembershipCreate, TeamMembershipUpdate, UserInvitation, 
    AdminDashboardStats, ContentOverview, SystemConfig, SystemConfigUpdate,
    TeamMembershipWithUser
)
from app.models.user import (
    User as UserModel, Team as TeamModel, TeamMembership as TeamMembershipModel, 
    TeamRole, UserStatus
)
from app.models.content import LearningModule, ModuleVersion
from app.models.assessment import Assessment
from app.core.security import get_password_hash
from app.services.admin_service import AdminService
from app.services.audit_service import AuditService

router = APIRouter()


@router.get("/dashboard/stats", response_model=AdminDashboardStats)
def get_admin_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN]))
):
    """Get admin dashboard statistics"""
    admin_service = AdminService(db)
    
    if is_platform_admin(current_user, db):
        # Platform admin sees all stats
        stats = admin_service.get_platform_stats()
    else:
        # Team admin sees only their team stats
        user_teams = [membership.team_id for membership in current_user.team_memberships 
                     if membership.role == TeamRole.TEAM_ADMIN]
        if not user_teams:
            raise HTTPException(status_code=403, detail="No team admin permissions found")
        stats = admin_service.get_team_stats(user_teams[0])
    
    return stats


@router.get("/teams/{team_id}/members", response_model=List[TeamMembershipWithUser])
def get_team_members_admin(
    team_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN]))
):
    """Get team members with admin privileges"""
    # Check if user has permission to manage this team
    if not is_platform_admin(current_user, db):
        team_membership = db.query(TeamMembershipModel).filter(
            TeamMembershipModel.user_id == current_user.id,
            TeamMembershipModel.team_id == team_id,
            TeamMembershipModel.role == TeamRole.TEAM_ADMIN
        ).first()
        
        if not team_membership:
            raise HTTPException(status_code=403, detail="Not authorized to manage this team")
    
    memberships = db.query(TeamMembershipModel).join(UserModel).filter(
        TeamMembershipModel.team_id == team_id
    ).all()
    
    return memberships


@router.post("/teams/{team_id}/members", response_model=TeamMembershipWithUser)
def add_team_member(
    team_id: str,
    membership_data: TeamMembershipCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN]))
):
    """Add a user to a team with specified role"""
    # Check if user has permission to manage this team
    if not is_platform_admin(current_user, db):
        team_membership = db.query(TeamMembershipModel).filter(
            TeamMembershipModel.user_id == current_user.id,
            TeamMembershipModel.team_id == team_id,
            TeamMembershipModel.role == TeamRole.TEAM_ADMIN
        ).first()
        
        if not team_membership:
            raise HTTPException(status_code=403, detail="Not authorized to manage this team")
    
    # Check if team exists
    team = db.query(TeamModel).filter(TeamModel.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    # Check if user exists
    user = db.query(UserModel).filter(UserModel.id == membership_data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if membership already exists
    existing_membership = db.query(TeamMembershipModel).filter(
        TeamMembershipModel.team_id == team_id,
        TeamMembershipModel.user_id == membership_data.user_id
    ).first()
    
    if existing_membership:
        raise HTTPException(status_code=400, detail="User is already a member of this team")
    
    # Create new membership
    new_membership = TeamMembershipModel(
        team_id=team_id,
        user_id=membership_data.user_id,
        role=membership_data.role
    )
    
    db.add(new_membership)
    db.commit()
    db.refresh(new_membership)
    
    # Audit log
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id,
        action="team_member_added",
        resource_type="team_membership",
        resource_id=str(new_membership.id),
        details={
            "team_id": team_id, 
            "user_id": str(membership_data.user_id), 
            "role": membership_data.role.value,
            "user_email": user.email
        }
    )
    
    return new_membership


@router.put("/teams/{team_id}/members/{membership_id}", response_model=TeamMembershipWithUser)
def update_team_member_role(
    team_id: str,
    membership_id: str,
    membership_update: TeamMembershipUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN]))
):
    """Update a team member's role"""
    # Check if user has permission to manage this team
    if not is_platform_admin(current_user, db):
        team_membership = db.query(TeamMembershipModel).filter(
            TeamMembershipModel.user_id == current_user.id,
            TeamMembershipModel.team_id == team_id,
            TeamMembershipModel.role == TeamRole.TEAM_ADMIN
        ).first()
        
        if not team_membership:
            raise HTTPException(status_code=403, detail="Not authorized to manage this team")
    
    # Get the membership to update
    membership = db.query(TeamMembershipModel).join(UserModel).filter(
        TeamMembershipModel.id == membership_id,
        TeamMembershipModel.team_id == team_id
    ).first()
    
    if not membership:
        raise HTTPException(status_code=404, detail="Team membership not found")
    
    old_role = membership.role
    membership.role = membership_update.role
    
    db.commit()
    db.refresh(membership)
    
    # Audit log
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id,
        action="team_member_role_updated",
        resource_type="team_membership",
        resource_id=str(membership.id),
        details={
            "team_id": team_id, 
            "membership_id": membership_id, 
            "old_role": old_role.value, 
            "new_role": membership_update.role.value
        }
    )
    
    return membership


@router.delete("/teams/{team_id}/members/{membership_id}")
def remove_team_member(
    team_id: str,
    membership_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN]))
):
    """Remove a user from a team"""
    # Check if user has permission to manage this team
    if not is_platform_admin(current_user, db):
        team_membership = db.query(TeamMembershipModel).filter(
            TeamMembershipModel.user_id == current_user.id,
            TeamMembershipModel.team_id == team_id,
            TeamMembershipModel.role == TeamRole.TEAM_ADMIN
        ).first()
        
        if not team_membership:
            raise HTTPException(status_code=403, detail="Not authorized to manage this team")
    
    # Get the membership to remove
    membership = db.query(TeamMembershipModel).filter(
        TeamMembershipModel.id == membership_id,
        TeamMembershipModel.team_id == team_id
    ).first()
    
    if not membership:
        raise HTTPException(status_code=404, detail="Team membership not found")
    
    # Don't allow removing the last team admin
    if membership.role == TeamRole.TEAM_ADMIN:
        admin_count = db.query(TeamMembershipModel).filter(
            TeamMembershipModel.team_id == team_id,
            TeamMembershipModel.role == TeamRole.TEAM_ADMIN
        ).count()
        
        if admin_count <= 1:
            raise HTTPException(status_code=400, detail="Cannot remove the last team admin")
    
    db.delete(membership)
    db.commit()
    
    # Audit log
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id,
        action="team_member_removed",
        resource_type="team_membership",
        resource_id=str(membership.id),
        details={
            "team_id": team_id, 
            "membership_id": membership_id, 
            "role": membership.role.value
        }
    )
    
    return {"message": "Team member removed successfully"}


@router.post("/users/invite", response_model=User)
def invite_user(
    invitation: UserInvitation,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN]))
):
    """Invite a new user and add them to a team"""
    # Check if user already exists
    existing_user = db.query(UserModel).filter(UserModel.email == invitation.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User with this email already exists")
    
    # Check if current user can add to the specified team
    if not is_platform_admin(current_user, db):
        team_membership = db.query(TeamMembershipModel).filter(
            TeamMembershipModel.user_id == current_user.id,
            TeamMembershipModel.team_id == invitation.team_id,
            TeamMembershipModel.role == TeamRole.TEAM_ADMIN
        ).first()
        
        if not team_membership:
            raise HTTPException(status_code=403, detail="Not authorized to invite users to this team")
    
    # Create new user with temporary password
    temp_password = "TempPass123!"  # In production, this would be generated and sent via email
    new_user = UserModel(
        email=invitation.email,
        name=invitation.name,
        hashed_password=get_password_hash(temp_password),
        status=UserStatus.ACTIVE
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Add user to team
    team_membership = TeamMembershipModel(
        team_id=invitation.team_id,
        user_id=new_user.id,
        role=invitation.role
    )
    
    db.add(team_membership)
    db.commit()
    
    # Audit log
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id,
        action="user_invited",
        resource_type="user",
        resource_id=str(new_user.id),
        details={
            "email": invitation.email, 
            "team_id": str(invitation.team_id), 
            "role": invitation.role.value
        }
    )
    
    return new_user


@router.get("/content/overview", response_model=List[ContentOverview])
def get_content_overview(
    team_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN]))
):
    """Get content overview for admin dashboard"""
    admin_service = AdminService(db)
    
    if is_platform_admin(current_user, db):
        # Platform admin can see all content or filter by team
        return admin_service.get_content_overview(team_id)
    else:
        # Team admin can only see their team's content
        user_teams = [membership.team_id for membership in current_user.team_memberships 
                     if membership.role == TeamRole.TEAM_ADMIN]
        if not user_teams:
            raise HTTPException(status_code=403, detail="No team admin permissions found")
        
        return admin_service.get_content_overview(user_teams[0])


@router.get("/system/config", response_model=SystemConfig)
def get_system_config(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_roles([TeamRole.PLATFORM_ADMIN]))
):
    """Get system configuration (platform admin only)"""
    admin_service = AdminService(db)
    return admin_service.get_system_config()


@router.put("/system/config", response_model=SystemConfig)
def update_system_config(
    config_update: SystemConfigUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_roles([TeamRole.PLATFORM_ADMIN]))
):
    """Update system configuration (platform admin only)"""
    admin_service = AdminService(db)
    updated_config = admin_service.update_system_config(config_update)
    
    # Audit log
    audit_service = AuditService(db)
    audit_service.log_action(
        user_id=current_user.id,
        action="system_config_updated",
        resource_type="system_config",
        resource_id="system",
        details=config_update.dict(exclude_unset=True)
    )
    
    return updated_config