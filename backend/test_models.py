#!/usr/bin/env python3
"""
Simple test script to verify that the models work correctly.
"""

import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.append(str(Path(__file__).parent / "app"))

from app.db.session import SessionLocal
from app.models.user import User, Team, TeamMembership, UserStatus, TeamRole
from app.models.content import LearningModule, ModulePage, ContentStatus
from app.models.assessment import QuestionBank, Question, QuestionType
import uuid

def test_models():
    """Test basic model creation and relationships"""
    db = SessionLocal()
    
    try:
        # Test creating a team
        team = Team(
            id=str(uuid.uuid4()),
            name="Test Team"
        )
        db.add(team)
        db.flush()
        
        # Test creating a user
        user = User(
            id=str(uuid.uuid4()),
            email="test@example.com",
            name="Test User",
            hashed_password="test_hash",
            status=UserStatus.ACTIVE
        )
        db.add(user)
        db.flush()
        
        # Test creating team membership
        membership = TeamMembership(
            id=str(uuid.uuid4()),
            team_id=team.id,
            user_id=user.id,
            role=TeamRole.LEARNER
        )
        db.add(membership)
        db.flush()
        
        # Test creating a learning module
        module = LearningModule(
            id=str(uuid.uuid4()),
            team_id=team.id,
            title="Test Module",
            description="A test module",
            status=ContentStatus.DRAFT,
            created_by=user.id
        )
        db.add(module)
        db.flush()
        
        # Test creating a module page
        page = ModulePage(
            id=str(uuid.uuid4()),
            module_id=module.id,
            order_index=1,
            title="Test Page",
            content_json={"type": "doc", "content": []}
        )
        db.add(page)
        db.flush()
        
        # Test creating a question bank
        bank = QuestionBank(
            id=str(uuid.uuid4()),
            team_id=team.id,
            name="Test Bank",
            description="A test question bank"
        )
        db.add(bank)
        db.flush()
        
        # Test creating a question
        question = Question(
            id=str(uuid.uuid4()),
            bank_id=bank.id,
            type=QuestionType.MCQ_SINGLE,
            prompt="What is 2+2?",
            explanation="Basic arithmetic",
            difficulty_tag="easy"
        )
        db.add(question)
        
        # Commit all changes
        db.commit()
        
        # Test relationships
        print("Testing relationships...")
        
        # Test user -> team memberships
        user_memberships = db.query(TeamMembership).filter(TeamMembership.user_id == user.id).all()
        print(f"User has {len(user_memberships)} team memberships")
        
        # Test team -> learning modules
        team_modules = db.query(LearningModule).filter(LearningModule.team_id == team.id).all()
        print(f"Team has {len(team_modules)} learning modules")
        
        # Test module -> pages
        module_pages = db.query(ModulePage).filter(ModulePage.module_id == module.id).all()
        print(f"Module has {len(module_pages)} pages")
        
        # Test question bank -> questions
        bank_questions = db.query(Question).filter(Question.bank_id == bank.id).all()
        print(f"Question bank has {len(bank_questions)} questions")
        
        print("All model tests passed successfully!")
        return True
        
    except Exception as e:
        db.rollback()
        print(f"Error testing models: {e}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    success = test_models()
    sys.exit(0 if success else 1)