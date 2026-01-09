from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import datetime, timedelta
from app.models.user import User, Team, TeamMembership, UserStatus
from app.models.content import LearningModule, ModuleVersion, ModulePage
from app.models.assessment import Assessment
from app.models.audit import AuditLog
from app.schemas.admin import AdminDashboardStats, ContentOverview, SystemConfig, SystemConfigUpdate


class AdminService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_platform_stats(self) -> AdminDashboardStats:
        """Get platform-wide statistics for platform admin"""
        # User statistics
        total_users = self.db.query(User).count()
        active_users = self.db.query(User).filter(User.status == UserStatus.ACTIVE).count()
        
        # Team statistics
        total_teams = self.db.query(Team).count()
        
        # Content statistics
        total_modules = self.db.query(LearningModule).count()
        published_modules = self.db.query(LearningModule).filter(
            LearningModule.published_version_id.isnot(None)
        ).count()
        
        # Assessment statistics
        total_assessments = self.db.query(Assessment).count()
        
        # Recent activity (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_activity_count = self.db.query(AuditLog).filter(
            AuditLog.timestamp >= week_ago
        ).count()
        
        return AdminDashboardStats(
            total_users=total_users,
            active_users=active_users,
            total_teams=total_teams,
            total_modules=total_modules,
            published_modules=published_modules,
            total_assessments=total_assessments,
            recent_activity_count=recent_activity_count
        )
    
    def get_team_stats(self, team_id: str) -> AdminDashboardStats:
        """Get team-specific statistics for team admin"""
        # Team member statistics
        total_users = self.db.query(TeamMembership).filter(
            TeamMembership.team_id == team_id
        ).count()
        
        active_users = self.db.query(TeamMembership).join(User).filter(
            TeamMembership.team_id == team_id,
            User.status == UserStatus.ACTIVE
        ).count()
        
        # Content statistics for this team
        total_modules = self.db.query(LearningModule).filter(
            LearningModule.team_id == team_id
        ).count()
        
        published_modules = self.db.query(LearningModule).filter(
            LearningModule.team_id == team_id,
            LearningModule.published_version_id.isnot(None)
        ).count()
        
        # Assessment statistics for this team
        total_assessments = self.db.query(Assessment).filter(
            Assessment.team_id == team_id
        ).count()
        
        # Recent activity for this team (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_activity_count = self.db.query(AuditLog).join(TeamMembership).filter(
            TeamMembership.team_id == team_id,
            AuditLog.timestamp >= week_ago
        ).count()
        
        return AdminDashboardStats(
            total_users=total_users,
            active_users=active_users,
            total_teams=1,  # Team admin only sees their own team
            total_modules=total_modules,
            published_modules=published_modules,
            total_assessments=total_assessments,
            recent_activity_count=recent_activity_count
        )
    
    def get_content_overview(self, team_id: Optional[str] = None) -> List[ContentOverview]:
        """Get content overview with optional team filtering"""
        query = self.db.query(
            LearningModule.id.label('module_id'),
            LearningModule.title.label('module_title'),
            Team.name.label('team_name'),
            LearningModule.status.label('status'),
            ModuleVersion.version_number.label('published_version'),
            LearningModule.updated_at.label('last_updated'),
            User.name.label('created_by_name')
        ).join(Team, LearningModule.team_id == Team.id)\
         .join(User, LearningModule.created_by == User.id)\
         .outerjoin(ModuleVersion, LearningModule.published_version_id == ModuleVersion.id)
        
        if team_id:
            query = query.filter(LearningModule.team_id == team_id)
        
        results = query.order_by(desc(LearningModule.updated_at)).all()
        
        content_overview = []
        for result in results:
            # Count pages for this module
            total_pages = self.db.query(ModulePage).filter(
                ModulePage.module_id == result.module_id
            ).count()
            
            # Check if module has assessment
            has_assessment = self.db.query(Assessment).filter(
                Assessment.module_id == result.module_id
            ).first() is not None
            
            content_overview.append(ContentOverview(
                module_id=result.module_id,
                module_title=result.module_title,
                team_name=result.team_name,
                status=result.status,
                published_version=result.published_version,
                last_updated=result.last_updated,
                created_by_name=result.created_by_name,
                total_pages=total_pages,
                has_assessment=has_assessment
            ))
        
        return content_overview
    
    def get_system_config(self) -> SystemConfig:
        """Get current system configuration"""
        # In a real implementation, this would read from a config table or environment
        # For now, return default values
        return SystemConfig()
    
    def update_system_config(self, config_update: SystemConfigUpdate) -> SystemConfig:
        """Update system configuration"""
        # In a real implementation, this would update a config table or environment
        # For now, return the updated values merged with defaults
        current_config = self.get_system_config()
        
        update_data = config_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(current_config, field, value)
        
        return current_config