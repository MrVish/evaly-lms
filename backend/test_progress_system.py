"""
Simple test script for the progress tracking system
Requirements: 8.1, 8.2, 8.4, 8.5
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.session import SessionLocal
from app.services.progress_service import ProgressService
from app.models.progress import CompletionRuleType
from app.schemas.progress import CompletionRuleCreate

def test_progress_system():
    """Test the progress tracking system"""
    
    db = SessionLocal()
    progress_service = ProgressService(db)
    
    try:
        print("🧪 Testing Progress Tracking System")
        print("=" * 50)
        
        # Test 1: Check if we can create a completion rule
        print("\n1. Testing completion rule creation...")
        
        # First, let's check if we have any modules
        from app.models.content import LearningModule
        modules = db.query(LearningModule).limit(1).all()
        
        if not modules:
            print("❌ No modules found in database. Please create a module first.")
            return
        
        module = modules[0]
        print(f"✅ Found module: {module.title}")
        
        # Create a simple completion rule
        rule_data = CompletionRuleCreate(
            rule_type=CompletionRuleType.PAGES_VIEWED,
            rule_config={"percentage": 80},
            replace_existing=True
        )
        
        try:
            completion_rule = progress_service.create_completion_rule(module.id, rule_data)
            print(f"✅ Created completion rule: {completion_rule.rule_type}")
        except Exception as e:
            print(f"❌ Failed to create completion rule: {e}")
            return
        
        # Test 2: Check if we can get completion rules
        print("\n2. Testing completion rule retrieval...")
        rules = progress_service.get_module_completion_rules(module.id)
        print(f"✅ Retrieved {len(rules)} completion rules")
        
        # Test 3: Test progress calculation for a user
        print("\n3. Testing progress calculation...")
        
        from app.models.user import User
        users = db.query(User).limit(1).all()
        
        if not users:
            print("❌ No users found in database. Please create a user first.")
            return
        
        user = users[0]
        print(f"✅ Found user: {user.email}")
        
        try:
            progress = progress_service.calculate_user_module_progress(user.id, module.id)
            print(f"✅ Calculated progress: {progress.completion_percentage}% complete")
            print(f"   Status: {progress.status}")
            print(f"   Pages completed: {progress.pages_completed}/{progress.total_pages}")
            print(f"   Time spent: {progress.time_spent_seconds} seconds")
        except Exception as e:
            print(f"❌ Failed to calculate progress: {e}")
            return
        
        # Test 4: Test notifications
        print("\n4. Testing notifications...")
        notifications = progress_service.get_user_notifications(user.id)
        print(f"✅ Retrieved {len(notifications)} notifications")
        
        print("\n🎉 All tests passed! Progress tracking system is working correctly.")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_progress_system()