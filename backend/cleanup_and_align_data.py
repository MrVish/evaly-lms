"""
Script to clean up and align all data in the LMS
This will ensure consistency across teams, users, modules, assessments, and assignments
"""

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User, Team, TeamMembership, TeamRole, UserStatus
from app.models.content import LearningModule, ModulePage, ContentStatus
from app.models.assessment import Assessment, QuestionBank, Question, QuestionOption
from app.models.enrollment import ModuleAssignment, AssignmentType, AssignmentStatus
from app.models.progress import ModuleProgress, CompletionStatus
from app.models.tracking import AssessmentAttempt
from app.models.audit import AuditLog
from datetime import datetime, timedelta


def cleanup_orphaned_data(db: Session):
    """Remove orphaned data that references non-existent teams"""
    print("🧹 Cleaning up orphaned data...")
    
    # Get valid team IDs
    valid_team_ids = [t.id for t in db.query(Team).all()]
    print(f"Valid teams: {len(valid_team_ids)}")
    
    # Remove modules with invalid team IDs
    orphaned_modules = db.query(LearningModule).filter(~LearningModule.team_id.in_(valid_team_ids)).all()
    print(f"Removing {len(orphaned_modules)} orphaned modules")
    for module in orphaned_modules:
        # Remove related data first (in correct order due to foreign keys)
        from app.models.content import ModuleVersion
        
        # Remove module versions first
        db.query(ModuleVersion).filter(ModuleVersion.module_id == module.id).delete()
        
        # Remove other related data
        db.query(ModulePage).filter(ModulePage.module_id == module.id).delete()
        db.query(Assessment).filter(Assessment.module_id == module.id).delete()
        db.query(ModuleAssignment).filter(ModuleAssignment.module_id == module.id).delete()
        db.query(ModuleProgress).filter(ModuleProgress.module_id == module.id).delete()
        
        # Now safe to delete the module
        db.delete(module)
    
    # Remove assessments with invalid team IDs
    orphaned_assessments = db.query(Assessment).filter(~Assessment.team_id.in_(valid_team_ids)).all()
    print(f"Removing {len(orphaned_assessments)} orphaned assessments")
    for assessment in orphaned_assessments:
        db.query(AssessmentAttempt).filter(AssessmentAttempt.assessment_id == assessment.id).delete()
        db.delete(assessment)
    
    db.commit()
    print("✅ Orphaned data cleaned up")


def consolidate_teams(db: Session):
    """Consolidate to a single primary team for the demo"""
    print("🏢 Consolidating teams...")
    
    # Keep only the Credit Risk Management Team
    credit_risk_team = db.query(Team).filter(Team.name == "Credit Risk Management Team").first()
    if not credit_risk_team:
        print("❌ Credit Risk Management Team not found!")
        return None
    
    # Remove other teams and move their data
    other_teams = db.query(Team).filter(Team.id != credit_risk_team.id).all()
    
    for team in other_teams:
        print(f"Consolidating {team.name} into Credit Risk Management Team")
        
        # Move team memberships
        memberships = db.query(TeamMembership).filter(TeamMembership.team_id == team.id).all()
        for membership in memberships:
            # Check if user already has membership in credit risk team
            existing = db.query(TeamMembership).filter(
                TeamMembership.user_id == membership.user_id,
                TeamMembership.team_id == credit_risk_team.id
            ).first()
            
            if not existing:
                membership.team_id = credit_risk_team.id
            else:
                db.delete(membership)
        
        # Move modules
        modules = db.query(LearningModule).filter(LearningModule.team_id == team.id).all()
        for module in modules:
            module.team_id = credit_risk_team.id
        
        # Move assessments
        assessments = db.query(Assessment).filter(Assessment.team_id == team.id).all()
        for assessment in assessments:
            assessment.team_id = credit_risk_team.id
        
        # Delete the team
        db.delete(team)
    
    db.commit()
    print(f"✅ All data consolidated into: {credit_risk_team.name}")
    return credit_risk_team


def standardize_user_roles(db: Session, team: Team):
    """Standardize user roles and ensure proper admin setup"""
    print("👥 Standardizing user roles...")
    
    # Make admin@creditrisk.com the primary admin
    admin_user = db.query(User).filter(User.email == "admin@creditrisk.com").first()
    if admin_user:
        admin_membership = db.query(TeamMembership).filter(
            TeamMembership.user_id == admin_user.id,
            TeamMembership.team_id == team.id
        ).first()
        if admin_membership:
            admin_membership.role = TeamRole.PLATFORM_ADMIN
        print(f"✅ Set {admin_user.email} as PLATFORM_ADMIN")
    
    # Set other example.com users as different roles for demo
    role_assignments = {
        "author@example.com": TeamRole.CONTENT_AUTHOR,
        "manager@example.com": TeamRole.MANAGER,
        "learner@example.com": TeamRole.LEARNER
    }
    
    for email, role in role_assignments.items():
        user = db.query(User).filter(User.email == email).first()
        if user:
            membership = db.query(TeamMembership).filter(
                TeamMembership.user_id == user.id,
                TeamMembership.team_id == team.id
            ).first()
            if membership:
                membership.role = role
                print(f"✅ Set {email} as {role}")
    
    # Ensure all bank.com users are learners
    bank_users = db.query(User).filter(User.email.like("%@bank.com")).all()
    for user in bank_users:
        membership = db.query(TeamMembership).filter(
            TeamMembership.user_id == user.id,
            TeamMembership.team_id == team.id
        ).first()
        if membership:
            membership.role = TeamRole.LEARNER
    
    db.commit()
    print("✅ User roles standardized")


def ensure_module_consistency(db: Session, team: Team):
    """Ensure all modules are properly set up and published"""
    print("📚 Ensuring module consistency...")
    
    modules = db.query(LearningModule).filter(LearningModule.team_id == team.id).all()
    
    for module in modules:
        # Ensure all credit risk modules are published
        if "Credit Risk" in module.title or "Financial Statement" in module.title or "Scoring" in module.title or "Regulatory" in module.title:
            module.status = ContentStatus.PUBLISHED
            print(f"✅ Published: {module.title}")
        
        # Ensure modules have pages
        page_count = db.query(ModulePage).filter(ModulePage.module_id == module.id).count()
        if page_count == 0:
            # Create a basic page for modules without content
            page = ModulePage(
                module_id=module.id,
                order_index=1,
                title="Introduction",
                content_json={
                    "type": "doc",
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {"type": "text", "text": f"Welcome to {module.title}. This module will cover important concepts and practical applications."}
                            ]
                        }
                    ]
                }
            )
            db.add(page)
            print(f"✅ Added basic content to: {module.title}")
    
    db.commit()
    print("✅ Module consistency ensured")


def realign_assignments(db: Session, team: Team):
    """Realign assignments to ensure they reference valid modules and users"""
    print("📋 Realigning assignments...")
    
    # Get valid module and user IDs
    valid_modules = db.query(LearningModule).filter(LearningModule.team_id == team.id).all()
    valid_users = db.query(User).join(TeamMembership).filter(TeamMembership.team_id == team.id).all()
    
    valid_module_ids = [m.id for m in valid_modules]
    valid_user_ids = [u.id for u in valid_users]
    
    # Remove invalid assignments
    invalid_assignments = db.query(ModuleAssignment).filter(
        ~ModuleAssignment.module_id.in_(valid_module_ids) |
        ~ModuleAssignment.user_id.in_(valid_user_ids)
    ).all()
    
    print(f"Removing {len(invalid_assignments)} invalid assignments")
    for assignment in invalid_assignments:
        db.delete(assignment)
    
    # Ensure all learners have assignments for credit risk modules
    credit_risk_modules = [m for m in valid_modules if "Credit Risk" in m.title or "Financial" in m.title]
    learners = [u for u in valid_users if any(m.role == TeamRole.LEARNER for m in u.team_memberships)]
    
    admin_user = db.query(User).filter(User.email == "admin@creditrisk.com").first()
    
    for learner in learners:
        for i, module in enumerate(credit_risk_modules[:2]):  # First 2 modules mandatory
            existing = db.query(ModuleAssignment).filter(
                ModuleAssignment.user_id == learner.id,
                ModuleAssignment.module_id == module.id
            ).first()
            
            if not existing:
                assignment = ModuleAssignment(
                    module_id=module.id,
                    user_id=learner.id,
                    assigned_by=admin_user.id if admin_user else learner.id,
                    assignment_type=AssignmentType.MANDATORY,
                    due_date=datetime.utcnow() + timedelta(days=30 + (i * 7)),
                    notes="Mandatory credit risk training"
                )
                db.add(assignment)
                
                # Create progress record
                progress = ModuleProgress(
                    user_id=learner.id,
                    module_id=module.id,
                    status=CompletionStatus.NOT_STARTED
                )
                db.add(progress)
    
    db.commit()
    print("✅ Assignments realigned")


def generate_summary_report(db: Session):
    """Generate a summary report of the cleaned data"""
    print("\n" + "="*60)
    print("📊 DATA ALIGNMENT SUMMARY REPORT")
    print("="*60)
    
    # Teams
    teams = db.query(Team).all()
    print(f"Teams: {len(teams)}")
    for team in teams:
        print(f"  - {team.name}")
    
    # Users by role
    print(f"\nUsers by Role:")
    for role in TeamRole:
        count = db.query(TeamMembership).filter(TeamMembership.role == role).count()
        print(f"  - {role}: {count}")
    
    # Modules
    modules = db.query(LearningModule).all()
    print(f"\nModules: {len(modules)}")
    for module in modules:
        print(f"  - {module.title} ({module.status})")
    
    # Assessments
    assessments = db.query(Assessment).all()
    print(f"\nAssessments: {len(assessments)}")
    for assessment in assessments:
        print(f"  - {assessment.title}")
    
    # Assignments
    assignments = db.query(ModuleAssignment).all()
    print(f"\nAssignments: {len(assignments)}")
    assignment_stats = {}
    for assignment in assignments:
        status = assignment.status
        assignment_stats[status] = assignment_stats.get(status, 0) + 1
    
    for status, count in assignment_stats.items():
        print(f"  - {status}: {count}")
    
    print("\n" + "="*60)
    print("✅ DATA ALIGNMENT COMPLETE!")
    print("="*60)


def main():
    """Main function to clean up and align all data"""
    print("🚀 Starting LMS Data Cleanup and Alignment")
    print("="*60)
    
    db = SessionLocal()
    
    try:
        # Step 1: Clean up orphaned data
        cleanup_orphaned_data(db)
        
        # Step 2: Consolidate teams
        primary_team = consolidate_teams(db)
        if not primary_team:
            return
        
        # Step 3: Standardize user roles
        standardize_user_roles(db, primary_team)
        
        # Step 4: Ensure module consistency
        ensure_module_consistency(db, primary_team)
        
        # Step 5: Realign assignments
        realign_assignments(db, primary_team)
        
        # Step 6: Generate summary report
        generate_summary_report(db)
        
    except Exception as e:
        print(f"❌ Error during cleanup: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()