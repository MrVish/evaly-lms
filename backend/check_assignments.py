"""
Check assignments in database
"""

from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.enrollment import ModuleAssignment
from app.models.user import User
from app.models.content import LearningModule

def check_assignments():
    """Check what assignments exist in the database"""
    db = SessionLocal()
    
    try:
        print("🔍 Checking Database Assignments")
        print("=" * 50)
        
        # Get all assignments
        assignments = db.query(ModuleAssignment).all()
        print(f"Total assignments in database: {len(assignments)}")
        
        # Get all users
        users = db.query(User).all()
        print(f"Total users in database: {len(users)}")
        
        # Get all modules
        modules = db.query(LearningModule).all()
        print(f"Total modules in database: {len(modules)}")
        
        print("\n📋 Assignment Details:")
        for assignment in assignments:
            user = db.query(User).filter(User.id == assignment.user_id).first()
            module = db.query(LearningModule).filter(LearningModule.id == assignment.module_id).first()
            
            print(f"Assignment ID: {assignment.id}")
            print(f"  User: {user.name if user else 'Unknown'} ({assignment.user_id})")
            print(f"  Module: {module.title if module else 'Unknown'} ({assignment.module_id})")
            print(f"  Status: {assignment.status}")
            print(f"  Type: {assignment.assignment_type}")
            print(f"  Due: {assignment.due_date}")
            print()
        
        # Check specific user (Sarah Johnson)
        sarah = db.query(User).filter(User.email == "sarah.johnson@bank.com").first()
        if sarah:
            print(f"\n👩 Sarah Johnson's assignments:")
            sarah_assignments = db.query(ModuleAssignment).filter(ModuleAssignment.user_id == sarah.id).all()
            print(f"Found {len(sarah_assignments)} assignments for Sarah")
            for assignment in sarah_assignments:
                module = db.query(LearningModule).filter(LearningModule.id == assignment.module_id).first()
                print(f"  - {module.title if module else 'Unknown Module'} ({assignment.status})")
        else:
            print("❌ Sarah Johnson not found in database")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_assignments()