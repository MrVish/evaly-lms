from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.core.auth import (
    get_current_active_user, 
    require_roles, 
    require_team_access,
    get_user_teams,
    is_platform_admin
)
from app.schemas.user import Team, TeamCreate, TeamMembership
from app.models.user import Team as TeamModel, TeamMembership as TeamMembershipModel, User, TeamRole

router = APIRouter()


@router.get("/", response_model=List[Team])
def read_teams(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get teams accessible to current user"""
    if is_platform_admin(current_user, db):
        # Platform admins can see all teams
        teams = db.query(TeamModel).offset(skip).limit(limit).all()
    else:
        # Regular users can only see teams they're members of
        user_team_ids = [membership.team_id for membership in get_user_teams(current_user, db)]
        teams = db.query(TeamModel).filter(TeamModel.id.in_(user_team_ids)).offset(skip).limit(limit).all()
    
    return teams


@router.post("/", response_model=Team)
def create_team(
    team: TeamCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([TeamRole.PLATFORM_ADMIN]))
):
    """Create a new team (platform admin only)"""
    db_team = TeamModel(name=team.name)
    db.add(db_team)
    db.commit()
    db.refresh(db_team)
    return db_team


@router.get("/{team_id}", response_model=Team)
def read_team(
    team_id: str, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific team (requires team membership)"""
    team = db.query(TeamModel).filter(TeamModel.id == team_id).first()
    if team is None:
        raise HTTPException(status_code=404, detail="Team not found")
    
    # Check if user has access to this team
    if not is_platform_admin(current_user, db):
        team_membership = db.query(TeamMembershipModel).filter(
            TeamMembershipModel.user_id == current_user.id,
            TeamMembershipModel.team_id == team_id
        ).first()
        
        if not team_membership:
            raise HTTPException(status_code=403, detail="Access denied to this team")
    
    return team


@router.get("/{team_id}/members", response_model=List[TeamMembership])
def get_team_members(
    team_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all members of a team"""
    team = db.query(TeamModel).filter(TeamModel.id == team_id).first()
    if team is None:
        raise HTTPException(status_code=404, detail="Team not found")
    
    # Check if user has access to this team
    if not is_platform_admin(current_user, db):
        team_membership = db.query(TeamMembershipModel).filter(
            TeamMembershipModel.user_id == current_user.id,
            TeamMembershipModel.team_id == team_id
        ).first()
        
        if not team_membership:
            raise HTTPException(status_code=403, detail="Access denied to this team")
    
    memberships = db.query(TeamMembershipModel).filter(
        TeamMembershipModel.team_id == team_id
    ).all()
    
    return memberships


@router.put("/{team_id}", response_model=Team)
def update_team(
    team_id: str,
    team_update: TeamCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([TeamRole.PLATFORM_ADMIN, TeamRole.TEAM_ADMIN]))
):
    """Update a team (requires admin role)"""
    team = db.query(TeamModel).filter(TeamModel.id == team_id).first()
    if team is None:
        raise HTTPException(status_code=404, detail="Team not found")
    
    # Check if user has permission to update this specific team
    if not is_platform_admin(current_user, db):
        # Check if user is team admin for this team
        team_membership = db.query(TeamMembershipModel).filter(
            TeamMembershipModel.user_id == current_user.id,
            TeamMembershipModel.team_id == team_id,
            TeamMembershipModel.role == TeamRole.TEAM_ADMIN
        ).first()
        
        if not team_membership:
            raise HTTPException(status_code=403, detail="Not authorized to update this team")
    
    team.name = team_update.name
    db.commit()
    db.refresh(team)
    return team


@router.delete("/{team_id}")
def delete_team(
    team_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles([TeamRole.PLATFORM_ADMIN]))
):
    """Delete a team (platform admin only)"""
    team = db.query(TeamModel).filter(TeamModel.id == team_id).first()
    if team is None:
        raise HTTPException(status_code=404, detail="Team not found")
    
    # Delete all team memberships first
    db.query(TeamMembershipModel).filter(TeamMembershipModel.team_id == team_id).delete()
    
    # Delete the team
    db.delete(team)
    db.commit()
    
    return {"message": "Team deleted successfully"}