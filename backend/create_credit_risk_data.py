"""
Script to create dummy learner users and credit risk training content
"""

import asyncio
import uuid
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.models.user import User, Team, TeamMembership, TeamRole, UserStatus
from app.models.content import LearningModule, ModulePage, ContentStatus
from app.models.assessment import (
    Assessment, QuestionBank, Question, QuestionOption, QuestionType,
    assessment_question_banks
)
from app.models.enrollment import ModuleAssignment, AssignmentType, AssignmentStatus
from app.models.progress import ModuleProgress, CompletionStatus
from app.core.security import get_password_hash


def create_credit_risk_team(db: Session) -> Team:
    """Create a team for credit risk training"""
    team = Team(
        name="Credit Risk Management Team",
    )
    db.add(team)
    db.commit()
    db.refresh(team)
    return team


def create_admin_user(db: Session, team: Team) -> User:
    """Create an admin user for managing the system"""
    admin_user = User(
        email="admin@creditrisk.com",
        name="Credit Risk Admin",
        hashed_password=get_password_hash("admin123"),
        status=UserStatus.ACTIVE
    )
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    
    # Add admin to team
    membership = TeamMembership(
        team_id=team.id,
        user_id=admin_user.id,
        role=TeamRole.TEAM_ADMIN
    )
    db.add(membership)
    db.commit()
    
    return admin_user


def create_dummy_learners(db: Session, team: Team) -> list[User]:
    """Create dummy learner users with credit risk focus"""
    learners_data = [
        {
            "email": "sarah.johnson@bank.com",
            "name": "Sarah Johnson",
            "role": "Credit Analyst"
        },
        {
            "email": "michael.chen@bank.com", 
            "name": "Michael Chen",
            "role": "Senior Credit Officer"
        },
        {
            "email": "emily.rodriguez@bank.com",
            "name": "Emily Rodriguez", 
            "role": "Risk Assessment Specialist"
        },
        {
            "email": "david.thompson@bank.com",
            "name": "David Thompson",
            "role": "Commercial Lending Officer"
        },
        {
            "email": "lisa.wang@bank.com",
            "name": "Lisa Wang",
            "role": "Credit Risk Manager"
        },
        {
            "email": "james.miller@bank.com",
            "name": "James Miller",
            "role": "Loan Underwriter"
        },
        {
            "email": "maria.garcia@bank.com",
            "name": "Maria Garcia",
            "role": "Portfolio Risk Analyst"
        },
        {
            "email": "robert.davis@bank.com",
            "name": "Robert Davis",
            "role": "Credit Review Specialist"
        },
        {
            "email": "jennifer.brown@bank.com",
            "name": "Jennifer Brown",
            "role": "Risk Modeling Analyst"
        },
        {
            "email": "kevin.lee@bank.com",
            "name": "Kevin Lee",
            "role": "Credit Operations Manager"
        }
    ]
    
    learners = []
    for learner_data in learners_data:
        user = User(
            email=learner_data["email"],
            name=learner_data["name"],
            hashed_password=get_password_hash("learner123"),
            status=UserStatus.ACTIVE
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Add to team as learner
        membership = TeamMembership(
            team_id=team.id,
            user_id=user.id,
            role=TeamRole.LEARNER
        )
        db.add(membership)
        learners.append(user)
    
    db.commit()
    return learners


def create_credit_risk_modules(db: Session, team: Team, admin_user: User) -> list[LearningModule]:
    """Create credit risk training modules"""
    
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
                    "title": "Credit Risk Assessment Framework",
                    "content": {
                        "type": "doc",
                        "content": [
                            {
                                "type": "heading",
                                "attrs": {"level": 1},
                                "content": [{"type": "text", "text": "The 5 C's of Credit"}]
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
                },
                {
                    "title": "Cash Flow Analysis",
                    "content": {
                        "type": "doc",
                        "content": [
                            {
                                "type": "heading",
                                "attrs": {"level": 1},
                                "content": [{"type": "text", "text": "Understanding Cash Flow Statements"}]
                            },
                            {
                                "type": "paragraph",
                                "content": [
                                    {"type": "text", "text": "Cash flow analysis is crucial for understanding a borrower's ability to generate cash to service debt obligations."}
                                ]
                            },
                            {
                                "type": "heading",
                                "attrs": {"level": 2},
                                "content": [{"type": "text", "text": "Key Cash Flow Metrics"}]
                            },
                            {
                                "type": "bulletList",
                                "content": [
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Operating Cash Flow - Cash generated from core business operations"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Free Cash Flow - Operating cash flow minus capital expenditures"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Debt Service Coverage Ratio - Operating income / Total debt service"}]}]}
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
                            },
                            {
                                "type": "heading",
                                "attrs": {"level": 2},
                                "content": [{"type": "text", "text": "Common Scoring Models"}]
                            },
                            {
                                "type": "bulletList",
                                "content": [
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "FICO Score - Most widely used consumer credit score"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "VantageScore - Alternative consumer scoring model"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Custom Scorecards - Institution-specific models"}]}]}
                                ]
                            }
                        ]
                    }
                },
                {
                    "title": "Rating Agency Methodologies",
                    "content": {
                        "type": "doc",
                        "content": [
                            {
                                "type": "heading",
                                "attrs": {"level": 1},
                                "content": [{"type": "text", "text": "Understanding Credit Ratings"}]
                            },
                            {
                                "type": "paragraph",
                                "content": [
                                    {"type": "text", "text": "Credit rating agencies provide independent assessments of creditworthiness for corporations, governments, and structured products."}
                                ]
                            },
                            {
                                "type": "heading",
                                "attrs": {"level": 2},
                                "content": [{"type": "text", "text": "Major Rating Agencies"}]
                            },
                            {
                                "type": "bulletList",
                                "content": [
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Moody's - Uses Aaa to C rating scale"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "S&P Global - Uses AAA to D rating scale"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Fitch Ratings - Uses AAA to D rating scale"}]}]}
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
                            },
                            {
                                "type": "heading",
                                "attrs": {"level": 2},
                                "content": [{"type": "text", "text": "Key Components"}]
                            },
                            {
                                "type": "bulletList",
                                "content": [
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Common Equity Tier 1 (CET1) - Minimum 4.5% of risk-weighted assets"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Tier 1 Capital - Minimum 6% of risk-weighted assets"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Total Capital - Minimum 8% of risk-weighted assets"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Capital Conservation Buffer - Additional 2.5%"}]}]}
                                ]
                            }
                        ]
                    }
                },
                {
                    "title": "Credit Risk Mitigation",
                    "content": {
                        "type": "doc",
                        "content": [
                            {
                                "type": "heading",
                                "attrs": {"level": 1},
                                "content": [{"type": "text", "text": "Risk Mitigation Techniques"}]
                            },
                            {
                                "type": "paragraph",
                                "content": [
                                    {"type": "text", "text": "Banks employ various techniques to reduce credit risk exposure and potential losses."}
                                ]
                            },
                            {
                                "type": "heading",
                                "attrs": {"level": 2},
                                "content": [{"type": "text", "text": "Common Mitigation Methods"}]
                            },
                            {
                                "type": "bulletList",
                                "content": [
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Collateral - Physical or financial assets securing the loan"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Guarantees - Third-party promises to pay if borrower defaults"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Credit Derivatives - Financial instruments to transfer risk"}]}]},
                                    {"type": "listItem", "content": [{"type": "paragraph", "content": [{"type": "text", "text": "Netting Agreements - Offsetting exposures to reduce net risk"}]}]}
                                ]
                            }
                        ]
                    }
                }
            ]
        }
    ]
    
    modules = []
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
        
        modules.append(module)
    
    db.commit()
    return modules


def create_credit_risk_assessments(db: Session, team: Team, modules: list[LearningModule]) -> list[Assessment]:
    """Create assessments for credit risk modules"""
    
    assessments = []
    
    # Assessment for Fundamentals module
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
                {"text": "Collateral", "correct": True},
                {"text": "Competition", "correct": False}
            ],
            "explanation": "The 5 C's of Credit are Character, Capacity, Capital, Collateral, and Conditions."
        },
        {
            "prompt": "Default risk is the most common type of credit risk.",
            "type": QuestionType.TRUE_FALSE,
            "options": [
                {"text": "True", "correct": True},
                {"text": "False", "correct": False}
            ],
            "explanation": "Default risk, the risk that a borrower will not repay, is indeed the most fundamental and common type of credit risk."
        },
        {
            "prompt": "Which type of credit risk arises from lack of diversification?",
            "type": QuestionType.MCQ_SINGLE,
            "options": [
                {"text": "Default risk", "correct": False},
                {"text": "Concentration risk", "correct": True},
                {"text": "Country risk", "correct": False},
                {"text": "Downgrade risk", "correct": False}
            ],
            "explanation": "Concentration risk arises when a portfolio lacks diversification, creating vulnerability to specific sectors, regions, or borrower types."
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
            questions_to_select=4
        )
    )
    
    assessments.append(assessment)
    
    # Create similar assessments for other modules (simplified)
    for i, module in enumerate(modules[1:], 1):
        assessment = Assessment(
            team_id=team.id,
            module_id=module.id,
            title=f"{module.title} Assessment",
            description=f"Assessment for {module.title}",
            status=ContentStatus.PUBLISHED,
            max_attempts=3,
            pass_percentage=70,
            time_limit_seconds=2400,  # 40 minutes
            randomization_config={"randomize_questions": True}
        )
        db.add(assessment)
        assessments.append(assessment)
    
    db.commit()
    return assessments


def assign_modules_to_learners(db: Session, admin_user: User, learners: list[User], modules: list[LearningModule]):
    """Assign modules to learners with different due dates"""
    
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
                notes=f"Mandatory training for all credit risk team members"
            )
            db.add(assignment)
            
            # Create progress record
            progress = ModuleProgress(
                user_id=learner.id,
                module_id=module.id,
                status=CompletionStatus.NOT_STARTED
            )
            db.add(progress)
    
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
                notes=f"Advanced training for senior credit risk professionals"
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


def main():
    """Main function to create all credit risk data"""
    db = SessionLocal()
    
    try:
        print("Creating credit risk team...")
        team = create_credit_risk_team(db)
        
        print("Creating admin user...")
        admin_user = create_admin_user(db, team)
        
        print("Creating dummy learner users...")
        learners = create_dummy_learners(db, team)
        
        print("Creating credit risk training modules...")
        modules = create_credit_risk_modules(db, team, admin_user)
        
        print("Creating assessments...")
        assessments = create_credit_risk_assessments(db, team, modules)
        
        print("Assigning modules to learners...")
        assign_modules_to_learners(db, admin_user, learners, modules)
        
        print("\n" + "="*50)
        print("CREDIT RISK LMS DATA CREATED SUCCESSFULLY!")
        print("="*50)
        print(f"Team: {team.name}")
        print(f"Admin User: {admin_user.email} (password: admin123)")
        print(f"Learners Created: {len(learners)}")
        print(f"Modules Created: {len(modules)}")
        print(f"Assessments Created: {len(assessments)}")
        print("\nLearner Accounts:")
        for learner in learners:
            print(f"  - {learner.email} (password: learner123)")
        print("\nModules:")
        for module in modules:
            print(f"  - {module.title}")
        print("\nYou can now log in and start using the LMS!")
        
    except Exception as e:
        print(f"Error creating data: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()