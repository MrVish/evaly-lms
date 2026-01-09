from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User, Team, TeamMembership, UserStatus, TeamRole
from app.models.content import LearningModule, ModuleVersion, ModulePage, ContentStatus
from app.models.assessment import QuestionBank, Question, QuestionOption, Assessment, QuestionType
from app.core.security import get_password_hash
import uuid
from datetime import datetime


def create_seed_data() -> None:
    """Create seed data for development and testing"""
    db = SessionLocal()
    
    try:
        # Check if seed data already exists
        if db.query(User).first():
            print("Seed data already exists, skipping...")
            return
        
        # Create teams
        team1 = Team(
            id=str(uuid.uuid4()),
            name="Engineering Team"
        )
        team2 = Team(
            id=str(uuid.uuid4()),
            name="Marketing Team"
        )
        db.add_all([team1, team2])
        db.flush()
        
        # Create users
        admin_user = User(
            id=str(uuid.uuid4()),
            email="admin@example.com",
            name="System Administrator",
            hashed_password=get_password_hash("admin123"),
            status=UserStatus.ACTIVE
        )
        
        author_user = User(
            id=str(uuid.uuid4()),
            email="author@example.com",
            name="Content Author",
            hashed_password=get_password_hash("author123"),
            status=UserStatus.ACTIVE
        )
        
        learner_user = User(
            id=str(uuid.uuid4()),
            email="learner@example.com",
            name="John Learner",
            hashed_password=get_password_hash("learner123"),
            status=UserStatus.ACTIVE
        )
        
        manager_user = User(
            id=str(uuid.uuid4()),
            email="manager@example.com",
            name="Team Manager",
            hashed_password=get_password_hash("manager123"),
            status=UserStatus.ACTIVE
        )
        
        db.add_all([admin_user, author_user, learner_user, manager_user])
        db.flush()
        
        # Create team memberships
        memberships = [
            TeamMembership(
                team_id=team1.id,
                user_id=admin_user.id,
                role=TeamRole.PLATFORM_ADMIN
            ),
            TeamMembership(
                team_id=team1.id,
                user_id=author_user.id,
                role=TeamRole.CONTENT_AUTHOR
            ),
            TeamMembership(
                team_id=team1.id,
                user_id=learner_user.id,
                role=TeamRole.LEARNER
            ),
            TeamMembership(
                team_id=team1.id,
                user_id=manager_user.id,
                role=TeamRole.MANAGER
            ),
        ]
        db.add_all(memberships)
        db.flush()
        
        # Create a sample learning module
        module = LearningModule(
            id=str(uuid.uuid4()),
            team_id=team1.id,
            title="Introduction to Python Programming",
            description="A comprehensive introduction to Python programming concepts",
            status=ContentStatus.DRAFT,
            created_by=author_user.id
        )
        db.add(module)
        db.flush()
        
        # Create module pages
        pages = [
            ModulePage(
                id=str(uuid.uuid4()),
                module_id=module.id,
                order_index=1,
                title="Getting Started with Python",
                content_json={
                    "type": "doc",
                    "content": [
                        {
                            "type": "heading",
                            "attrs": {"level": 1},
                            "content": [{"type": "text", "text": "Getting Started with Python"}]
                        },
                        {
                            "type": "paragraph",
                            "content": [{"type": "text", "text": "Python is a powerful, easy-to-learn programming language."}]
                        }
                    ]
                }
            ),
            ModulePage(
                id=str(uuid.uuid4()),
                module_id=module.id,
                order_index=2,
                title="Variables and Data Types",
                content_json={
                    "type": "doc",
                    "content": [
                        {
                            "type": "heading",
                            "attrs": {"level": 1},
                            "content": [{"type": "text", "text": "Variables and Data Types"}]
                        },
                        {
                            "type": "paragraph",
                            "content": [{"type": "text", "text": "Learn about Python's basic data types and how to work with variables."}]
                        }
                    ]
                }
            )
        ]
        db.add_all(pages)
        db.flush()
        
        # Create a question bank
        question_bank = QuestionBank(
            id=str(uuid.uuid4()),
            team_id=team1.id,
            name="Python Basics Questions",
            description="Questions covering basic Python concepts"
        )
        db.add(question_bank)
        db.flush()
        
        # Create sample questions
        question1 = Question(
            id=str(uuid.uuid4()),
            bank_id=question_bank.id,
            type=QuestionType.MCQ_SINGLE,
            prompt="What is the correct way to create a variable in Python?",
            explanation="In Python, you simply assign a value to a variable name without declaring its type.",
            difficulty_tag="beginner"
        )
        
        question2 = Question(
            id=str(uuid.uuid4()),
            bank_id=question_bank.id,
            type=QuestionType.MCQ_SINGLE,
            prompt="Which of the following is a valid Python data type?",
            explanation="All of these are valid Python data types.",
            difficulty_tag="beginner"
        )
        
        db.add_all([question1, question2])
        db.flush()
        
        # Create question options
        q1_options = [
            QuestionOption(
                question_id=question1.id,
                option_text="var x = 5",
                is_correct=False,
                order_index=1
            ),
            QuestionOption(
                question_id=question1.id,
                option_text="x = 5",
                is_correct=True,
                order_index=2
            ),
            QuestionOption(
                question_id=question1.id,
                option_text="int x = 5",
                is_correct=False,
                order_index=3
            ),
            QuestionOption(
                question_id=question1.id,
                option_text="declare x = 5",
                is_correct=False,
                order_index=4
            )
        ]
        
        q2_options = [
            QuestionOption(
                question_id=question2.id,
                option_text="string",
                is_correct=True,
                order_index=1
            ),
            QuestionOption(
                question_id=question2.id,
                option_text="integer",
                is_correct=True,
                order_index=2
            ),
            QuestionOption(
                question_id=question2.id,
                option_text="list",
                is_correct=True,
                order_index=3
            ),
            QuestionOption(
                question_id=question2.id,
                option_text="All of the above",
                is_correct=True,
                order_index=4
            )
        ]
        
        db.add_all(q1_options + q2_options)
        db.flush()
        
        # Create a sample assessment
        assessment = Assessment(
            id=str(uuid.uuid4()),
            team_id=team1.id,
            module_id=module.id,
            title="Python Basics Quiz",
            description="Test your knowledge of Python basics",
            status=ContentStatus.DRAFT,
            max_attempts=3,
            pass_percentage=70,
            time_limit_seconds=1800,  # 30 minutes
            randomization_config={
                "randomize_questions": True,
                "randomize_options": True
            }
        )
        db.add(assessment)
        
        db.commit()
        print("Seed data created successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"Error creating seed data: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    create_seed_data()