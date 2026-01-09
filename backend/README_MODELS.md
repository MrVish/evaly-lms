# Learning Management System - Data Models

## Overview

This document describes the complete data model implementation for the Learning Management System (LMS). All models are implemented using SQLAlchemy ORM with SQLite database support.

## Implemented Models

### User Management Models (`app/models/user.py`)

- **User**: Core user entity with authentication and status tracking
- **Team**: Organization units for content and user management
- **TeamMembership**: Many-to-many relationship between users and teams with role-based access

### Content Models (`app/models/content.py`)

- **LearningModule**: Main content containers with versioning support
- **ModuleVersion**: Immutable snapshots of published content
- **ModulePage**: Individual pages within modules with rich text content

### Assessment Models (`app/models/assessment.py`)

- **QuestionBank**: Repositories for organizing questions by topic/team
- **Question**: Individual assessment questions with multiple types
- **QuestionOption**: Answer choices for multiple-choice questions
- **Assessment**: Quiz/test configurations with randomization settings

### Tracking Models (`app/models/tracking.py`)

- **AssessmentAttempt**: Individual assessment sessions with scoring
- **LearningSession**: Learning activity sessions for modules
- **PageTimeEvent**: Detailed time tracking for content pages
- **QuestionTimeEvent**: Time tracking for individual questions

### Audit Models (`app/models/audit.py`)

- **AuditLog**: Comprehensive system activity logging
- **ContentChangeLog**: Detailed content modification history

### Answer Models (`app/models/answer.py`)

- **AttemptAnswer**: User responses to assessment questions

## Key Features

### Database Schema
- **18 tables** created successfully
- **SQLite compatibility** with string-based UUIDs
- **Foreign key relationships** properly configured
- **Indexes** on frequently queried columns

### Data Integrity
- **Immutable versioning** for content
- **Audit trails** for all system activities
- **Referential integrity** through foreign keys
- **Enum constraints** for status fields

### Scalability Considerations
- **Team-scoped data isolation**
- **Efficient relationship mapping**
- **JSON storage** for flexible content
- **Time tracking optimization**

## Database Setup

### Initialize Database
```bash
cd backend
python -m app.db.migrate
```

### Verify Schema
```bash
python verify_db.py
```

### Test Models
```bash
python test_models.py
```

## Model Relationships

```
User ←→ TeamMembership ←→ Team
  ↓                        ↓
  └── LearningModule ←──────┘
        ├── ModulePage
        ├── ModuleVersion
        └── Assessment ←→ QuestionBank
              ↓              ↓
        AssessmentAttempt ← Question
              ├── AttemptAnswer
              └── QuestionTimeEvent

LearningSession → PageTimeEvent
AuditLog → User/Team
ContentChangeLog → LearningModule/User
```

## Requirements Coverage

This implementation satisfies the following requirements:

- **1.1, 1.3**: Learning module and content management
- **2.1**: Assessment and question bank systems
- **3.1**: Assessment attempt tracking and scoring
- **5.2**: Team-based access control structure
- **7.2**: Comprehensive audit logging
- **8.1**: Progress and completion tracking

## Next Steps

The data models are now ready for:
1. API endpoint implementation
2. Business logic services
3. Authentication middleware
4. Time tracking services
5. Analytics and reporting