"""
Reset database and create clean, aligned data for the LMS
This will create a single cohesive dataset with proper relationships
"""

import os
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.db.base import Base, engine
from app.models.user import User, Team, TeamMembership, TeamRole, UserStatus
from app.models.content import LearningModule, ModulePage, ContentStatus
from app.models.assessment import (
    Assessment, QuestionBank, Question, QuestionOption, QuestionType,
    assessment_question_banks
)
from app.models.enrollment import ModuleAssignment, AssignmentType, AssignmentStatus
from app.models.progress import ModuleProgress, CompletionStatus
from app.core.security import get_password_hash
from datetime import datetime, timedelta
import uuid


def reset_database():
    """Drop and recreate all tables"""
    print("🗑️  Resetting database...")
    
    # Drop all tables
    Base.metadata.drop_all(bind=engine)
    
    # Recreate all tables
    Base.metadata.create_all(bind=engine)
    
    print("✅ Database reset complete")


def create_team_and_users(db: Session):
    """Create a single team with all users"""
    print("🏢 Creating team and users...")
    
    # Create the main team
    team = Team(name="Credit Risk Management Team")
    db.add(team)
    db.commit()
    db.refresh(team)
    
    # Create users with different roles
    users_data = [
        # Admin users
        {
            "email": "admin@creditrisk.com",
            "name": "Credit Risk Admin",
            "password": "admin123",
            "role": TeamRole.PLATFORM_ADMIN
        },
        {
            "email": "manager@creditrisk.com", 
            "name": "Risk Manager",
            "password": "manager123",
            "role": TeamRole.MANAGER
        },
        {
            "email": "author@creditrisk.com",
            "name": "Content Author", 
            "password": "author123",
            "role": TeamRole.CONTENT_AUTHOR
        },
        
        # Learner users (credit risk professionals)
        {
            "email": "sarah.johnson@bank.com",
            "name": "Sarah Johnson",
            "password": "learner123", 
            "role": TeamRole.LEARNER
        },
        {
            "email": "michael.chen@bank.com",
            "name": "Michael Chen",
            "password": "learner123",
            "role": TeamRole.LEARNER
        },
        {
            "email": "emily.rodriguez@bank.com", 
            "name": "Emily Rodriguez",
            "password": "learner123",
            "role": TeamRole.LEARNER
        },
        {
            "email": "david.thompson@bank.com",
            "name": "David Thompson", 
            "password": "learner123",
            "role": TeamRole.LEARNER
        },
        {
            "email": "lisa.wang@bank.com",
            "name": "Lisa Wang",
            "password": "learner123",
            "role": TeamRole.LEARNER
        },
        {
            "email": "james.miller@bank.com",
            "name": "James Miller",
            "password": "learner123",
            "role": TeamRole.LEARNER
        },
        {
            "email": "maria.garcia@bank.com",
            "name": "Maria Garcia", 
            "password": "learner123",
            "role": TeamRole.LEARNER
        },
        {
            "email": "robert.davis@bank.com",
            "name": "Robert Davis",
            "password": "learner123",
            "role": TeamRole.LEARNER
        },
        {
            "email": "jennifer.brown@bank.com",
            "name": "Jennifer Brown",
            "password": "learner123", 
            "role": TeamRole.LEARNER
        },
        {
            "email": "kevin.lee@bank.com",
            "name": "Kevin Lee",
            "password": "learner123",
            "role": TeamRole.LEARNER
        }
    ]
    
    created_users = []
    for user_data in users_data:
        user = User(
            email=user_data["email"],
            name=user_data["name"], 
            hashed_password=get_password_hash(user_data["password"]),
            status=UserStatus.ACTIVE
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Add to team
        membership = TeamMembership(
            team_id=team.id,
            user_id=user.id,
            role=user_data["role"]
        )
        db.add(membership)
        created_users.append(user)
    
    db.commit()
    print(f"✅ Created team with {len(created_users)} users")
    return team, created_users


def create_learning_modules(db: Session, team: Team, admin_user: User):
    """Create credit risk learning modules"""
    print("📚 Creating learning modules...")
    
    modules_data = [
        {
            "title": "Fundamentals of Credit Risk",
            "description": "Introduction to credit risk concepts, types, and basic assessment techniques",
            "pages": [
                {
                    "title": "What is Credit Risk?",
                    "content": {
                        "type": "doc",
                        "content": [
                            {
                                "type": "heading",
                                "attrs": {"level": 1},
                                "content": [{"type": "text", "text": "Understanding Credit Risk"}]
                            },
                            {
                                "type": "paragraph", 
                                "content": [
                                    {"type": "text", "text": "Credit risk is the possibility of a loss resulting from a borrower's failure to repay a loan or meet contractual obligations. It represents one of the most significant risks faced by financial institutions."}
                                ]
                            },
                            {
                                "type": "heading",
                                "attrs": {"level": 2},
                                "content": [{"type": "text", "text": "Types of Credit Risk"}]
                            },
                            {
                                "type": "bulletList",
                                "content": [
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Default Risk - Risk that borrower will not repay"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Concentration Risk - Risk from lack of diversification"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Country Risk - Risk from lending in specific countries"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Downgrade Risk - Risk of credit rating deterioration"}]}]}
                                ]
                            }
                        ]
                    }
                },
                {
                    "title": "The 5 C's of Credit",
                    "content": {
                        "type": "doc",
                        "content": [
                            {
                                "type": "heading",
                                "attrs": {"level": 1},
                                "content": [{"type": "text", "text": "Credit Assessment Framework"}]
                            },
                            {
                                "type": "orderedList",
                                "content": [
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "marks": [{"type": "bold"}], "text": "Character"}, {"type": "text", "text": " - Borrower's reputation and credit history"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "marks": [{"type": "bold"}], "text": "Capacity"}, {"type": "text", "text": " - Ability to repay the debt"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "marks": [{"type": "bold"}], "text": "Capital"}, {"type": "text", "text": " - Borrower's net worth and financial strength"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "marks": [{"type": "bold"}], "text": "Collateral"}, {"type": "text", "text": " - Assets that secure the loan"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "marks": [{"type": "bold"}], "text": "Conditions"}, {"type": "text", "text": " - Economic and industry conditions"}]}]}
                                ]
                            }
                        ]
                    }
                }
            ]
        },
        {
            "title": "Financial Statement Analysis for Credit Risk",
            "description": "Learn to analyze financial statements to assess creditworthiness and identify red flags",
            "pages": [
                {
                    "title": "Balance Sheet Analysis",
                    "content": {
                        "type": "doc",
                        "content": [
                            {
                                "type": "heading",
                                "attrs": {"level": 1},
                                "content": [{"type": "text", "text": "Key Balance Sheet Ratios"}]
                            },
                            {
                                "type": "paragraph",
                                "content": [
                                    {"type": "text", "text": "Financial ratios help assess a borrower's financial health and repayment capacity."}
                                ]
                            },
                            {
                                "type": "heading",
                                "attrs": {"level": 2}, 
                                "content": [{"type": "text", "text": "Liquidity Ratios"}]
                            },
                            {
                                "type": "bulletList",
                                "content": [
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Current Ratio = Current Assets / Current Liabilities"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Quick Ratio = (Current Assets - Inventory) / Current Liabilities"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Cash Ratio = Cash + Marketable Securities / Current Liabilities"}]}]}
                                ]
                            }
                        ]
                    }
                }
            ]
        },
        {
            "title": "Credit Scoring and Rating Models", 
            "description": "Understanding credit scoring methodologies and rating systems used in credit risk assessment",
            "pages": [
                {
                    "title": "Introduction to Credit Scoring",
                    "content": {
                        "type": "doc",
                        "content": [
                            {
                                "type": "heading",
                                "attrs": {"level": 1},
                                "content": [{"type": "text", "text": "Credit Scoring Models"}]
                            },
                            {
                                "type": "paragraph",
                                "content": [
                                    {"type": "text", "text": "Credit scoring models use statistical techniques to predict the likelihood of default based on borrower characteristics and historical data."}
                                ]
                            }
                        ]
                    }
                }
            ]
        },
        {
            "title": "Regulatory Framework and Basel Accords",
            "description": "Overview of regulatory requirements and Basel framework for credit risk management", 
            "pages": [
                {
                    "title": "Basel III Framework",
                    "content": {
                        "type": "doc",
                        "content": [
                            {
                                "type": "heading",
                                "attrs": {"level": 1},
                                "content": [{"type": "text", "text": "Basel III Capital Requirements"}]
                            },
                            {
                                "type": "paragraph",
                                "content": [
                                    {"type": "text", "text": "Basel III introduced enhanced capital and liquidity requirements to strengthen bank resilience against financial stress."}
                                ]
                            }
                        ]
                    }
                }
            ]
        }
    ]
    
    created_modules = []
    for module_data in modules_data:
        # Create module
        module = LearningModule(
            team_id=team.id,
            title=module_data["title"],
            description=module_data["description"],
            status=ContentStatus.PUBLISHED,
            created_by=admin_user.id
        )
        db.add(module)
        db.commit()
        db.refresh(module)
        
        # Create pages
        for i, page_data in enumerate(module_data["pages"]):
            page = ModulePage(
                module_id=module.id,
                order_index=i + 1,
                title=page_data["title"],
                content_json=page_data["content"]
            )
            db.add(page)
        
        created_modules.append(module)
    
    db.commit()
    print(f"✅ Created {len(created_modules)} learning modules")
    return created_modules


def create_assessments(db: Session, team: Team, modules: list):
    """Create assessments for the modules"""
    print("📝 Creating assessments...")
    
    created_assessments = []
    
    # Create assessment for first module (Fundamentals)
    fundamentals_module = modules[0]
    
    # Create question bank
    question_bank = QuestionBank(
        team_id=team.id,
        name="Credit Risk Fundamentals Questions",
        description="Questions covering basic credit risk concepts"
    )
    db.add(question_bank)
    db.commit()
    db.refresh(question_bank)
    
    # Create questions
    questions_data = [
        {
            "prompt": "What is credit risk?",
            "type": QuestionType.MCQ_SINGLE,
            "options": [
                {"text": "The risk of interest rate changes", "correct": False},
                {"text": "The possibility of loss from borrower's failure to repay", "correct": True},
                {"text": "The risk of currency fluctuations", "correct": False},
                {"text": "The risk of market volatility", "correct": False}
            ],
            "explanation": "Credit risk is specifically the possibility of loss resulting from a borrower's failure to repay a loan or meet contractual obligations."
        },
        {
            "prompt": "Which of the following are part of the 5 C's of Credit? (Select all that apply)",
            "type": QuestionType.MCQ_MULTIPLE,
            "options": [
                {"text": "Character", "correct": True},
                {"text": "Capacity", "correct": True},
                {"text": "Creativity", "correct": False},
                {"text": "Collateral", "correct": True}
            ],
            "explanation": "The 5 C's of Credit are Character, Capacity, Capital, Collateral, and Conditions."
        }
    ]
    
    for q_data in questions_data:
        question = Question(
            bank_id=question_bank.id,
            type=q_data["type"],
            prompt=q_data["prompt"],
            explanation=q_data["explanation"],
            difficulty_tag="beginner"
        )
        db.add(question)
        db.commit()
        db.refresh(question)
        
        # Add options
        for i, option_data in enumerate(q_data["options"]):
            option = QuestionOption(
                question_id=question.id,
                option_text=option_data["text"],
                is_correct=option_data["correct"],
                order_index=i + 1
            )
            db.add(option)
    
    # Create assessment
    assessment = Assessment(
        team_id=team.id,
        module_id=fundamentals_module.id,
        title="Credit Risk Fundamentals Assessment",
        description="Test your understanding of basic credit risk concepts",
        status=ContentStatus.PUBLISHED,
        max_attempts=3,
        pass_percentage=75,
        time_limit_seconds=1800,  # 30 minutes
        randomization_config={"randomize_questions": True, "randomize_options": True}
    )
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    
    # Link question bank to assessment
    db.execute(
        assessment_question_banks.insert().values(
            assessment_id=assessment.id,
            question_bank_id=question_bank.id,
            questions_to_select=2
        )
    )
    
    created_assessments.append(assessment)
    
    # Create basic assessments for other modules
    for module in modules[1:]:
        assessment = Assessment(
            team_id=team.id,
            module_id=module.id,
            title=f"{module.title} Assessment",
            description=f"Assessment for {module.title}",
            status=ContentStatus.PUBLISHED,
            max_attempts=3,
            pass_percentage=70,
            time_limit_seconds=2400  # 40 minutes
        )
        db.add(assessment)
        created_assessments.append(assessment)
    
    db.commit()
    print(f"✅ Created {len(created_assessments)} assessments")
    return created_assessments


def create_assignments(db: Session, admin_user: User, learners: list, modules: list):
    """Create module assignments for learners"""
    print("📋 Creating assignments...")
    
    assignments_created = 0
    
    # Assign first two modules to all learners (mandatory)
    for i, module in enumerate(modules[:2]):
        due_date = datetime.utcnow() + timedelta(days=14 + (i * 7))  # 2-3 weeks
        
        for learner in learners:
            assignment = ModuleAssignment(
                module_id=module.id,
                user_id=learner.id,
                assigned_by=admin_user.id,
                assignment_type=AssignmentType.MANDATORY,
                due_date=due_date,
                notes="Mandatory training for all credit risk team members"
            )
            db.add(assignment)
            
            # Create progress record
            progress = ModuleProgress(
                user_id=learner.id,
                module_id=module.id,
                status=CompletionStatus.NOT_STARTED
            )
            db.add(progress)
            assignments_created += 1
    
    # Assign advanced modules to senior staff only (first 5 learners)
    senior_learners = learners[:5]
    for i, module in enumerate(modules[2:]):
        due_date = datetime.utcnow() + timedelta(days=30 + (i * 14))  # 4-6 weeks
        
        for learner in senior_learners:
            assignment = ModuleAssignment(
                module_id=module.id,
                user_id=learner.id,
                assigned_by=admin_user.id,
                assignment_type=AssignmentType.RECOMMENDED,
                due_date=due_date,
                notes="Advanced training for senior credit risk professionals"
            )
            db.add(assignment)
            
            # Create progress record
            progress = ModuleProgress(
                user_id=learner.id,
                module_id=module.id,
                status=CompletionStatus.NOT_STARTED
            )
            db.add(progress)
            assignments_created += 1
    
    db.commit()
    print(f"✅ Created {assignments_created} assignments")


def generate_final_report(db: Session):
    """Generate final report of created data"""
    print("\n" + "="*60)
    print("📊 CLEAN DATA CREATION SUMMARY")
    print("="*60)
    
    # Teams
    teams = db.query(Team).all()
    print(f"Teams: {len(teams)}")
    for team in teams:
        print(f"  - {team.name} (ID: {team.id})")
    
    # Users by role
    print(f"\nUsers by Role:")
    for role in TeamRole:
        count = db.query(TeamMembership).filter(TeamMembership.role == role).count()
        if count > 0:
            print(f"  - {role}: {count}")
    
    # Modules
    modules = db.query(LearningModule).all()
    print(f"\nModules: {len(modules)}")
    for module in modules:
        print(f"  - {module.title} (ID: {module.id})")
    
    # Assessments
    assessments = db.query(Assessment).all()
    print(f"\nAssessments: {len(assessments)}")
    
    # Assignments
    assignments = db.query(ModuleAssignment).all()
    print(f"\nAssignments: {len(assignments)}")
    
    print("\n" + "="*60)
    print("✅ CLEAN DATA CREATION COMPLETE!")
    print("="*60)
    
    print("\n🔑 LOGIN CREDENTIALS:")
    print("Admin: admin@creditrisk.com / admin123")
    print("Manager: manager@creditrisk.com / manager123") 
    print("Author: author@creditrisk.com / author123")
    print("Learners: sarah.johnson@bank.com / learner123 (and others)")


def main():
    """Main function to reset and create clean data"""
    print("🚀 Starting Clean Data Creation for Credit Risk LMS")
    print("="*60)
    
    # Reset database
    reset_database()
    
    db = SessionLocal()
    
    try:
        # Create team and users
        team, users = create_team_and_users(db)
        
        # Get admin user and learners
        admin_user = next(u for u in users if u.email == "admin@creditrisk.com")
        learners = [u for u in users if "@bank.com" in u.email]
        
        # Create learning modules
        modules = create_learning_modules(db, team, admin_user)
        
        # Create assessments
        assessments = create_assessments(db, team, modules)
        
        # Create assignments
        create_assignments(db, admin_user, learners, modules)
        
        # Generate final report
        generate_final_report(db)
        
    except Exception as e:
        print(f"❌ Error during data creation: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()