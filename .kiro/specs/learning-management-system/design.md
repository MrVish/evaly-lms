# Learning Management System Design Document

## Overview

The Learning Management System (LMS) is designed as a modern web application with a React frontend and Python FastAPI backend, using SQLite for MVP deployment simplicity. The system follows a modular architecture with clear separation between content management, assessment delivery, time tracking, and analytics components.

The design emphasizes data integrity through immutable versioning, comprehensive audit trails, and robust time tracking mechanisms. Role-based access control ensures secure multi-team operations while maintaining team data isolation.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend (React + TypeScript)"
        LP[Learner Portal]
        AS[Authoring Studio]
        AD[Admin Dashboard]
        AN[Analytics Dashboard]
    end
    
    subgraph "Backend (FastAPI)"
        AG[API Gateway]
        AM[Auth Middleware]
        CS[Content Service]
        ATS[Assessment Service]
        TS[Time Tracking Service]
        ANS[Analytics Service]
        AS_SVC[Audit Service]
    end
    
    subgraph "Data Layer"
        DB[(SQLite Database)]
        FS[File System Storage]
    end
    
    subgraph "Background Processing"
        BW[Background Workers]
        AG_JOBS[Analytics Aggregation]
    end
    
    LP --> AG
    AS --> AG
    AD --> AG
    AN --> AG
    
    AG --> AM
    AM --> CS
    AM --> ATS
    AM --> TS
    AM --> ANS
    AM --> AS_SVC
    
    CS --> DB
    ATS --> DB
    TS --> DB
    ANS --> DB
    AS_SVC --> DB
    
    BW --> AG_JOBS
    AG_JOBS --> DB
```

### Technology Stack

- **Frontend**: React 18 + TypeScript + Vite + TailwindCSS + React Query
- **Backend**: Python 3.11 + FastAPI + SQLAlchemy + Pydantic
- **Database**: SQLite (MVP) with migration path to PostgreSQL
- **Authentication**: JWT-based with role-based access control
- **Background Jobs**: Python APScheduler for analytics aggregation
- **Development**: Docker for containerization, pytest for testing

## Components and Interfaces

### Frontend Components

#### Learner Portal
- **Module Browser**: Display assigned learning modules with progress indicators
- **Content Reader**: Rich text renderer with progress tracking and navigation
- **Assessment Runner**: Question display with timer, navigation, and submission
- **Progress Dashboard**: Personal learning history and completion status

#### Authoring Studio
- **Module Editor**: WYSIWYG editor for creating and editing learning content
- **Question Bank Manager**: CRUD interface for managing questions and banks
- **Assessment Builder**: Configuration interface for creating assessments
- **Preview Mode**: Real-time preview of learner experience

#### Admin Dashboard
- **Team Management**: User and role management interface
- **Content Oversight**: Published content review and version management
- **System Configuration**: Global settings and permissions

#### Analytics Dashboard
- **Performance Metrics**: Completion rates, scores, and engagement analytics
- **Time Analytics**: Detailed time tracking visualizations
- **Question Analysis**: Question effectiveness and difficulty metrics
- **Export Tools**: Data export functionality for reporting

### Backend Services

#### Content Service
```python
class ContentService:
    async def create_module(self, team_id: UUID, module_data: ModuleCreate) -> Module
    async def publish_module(self, module_id: UUID, user_id: UUID) -> ModuleVersion
    async def get_module_version(self, version_id: UUID) -> ModuleVersion
    async def update_module_content(self, module_id: UUID, content: ModuleUpdate) -> Module
```

#### Assessment Service
```python
class AssessmentService:
    async def create_assessment(self, team_id: UUID, assessment_data: AssessmentCreate) -> Assessment
    async def start_attempt(self, assessment_id: UUID, user_id: UUID) -> AttemptSession
    async def submit_answer(self, attempt_id: UUID, question_id: UUID, answer: Answer) -> AnswerResult
    async def finalize_attempt(self, attempt_id: UUID) -> AttemptResult
    async def randomize_questions(self, assessment_id: UUID) -> List[Question]
```

#### Time Tracking Service
```python
class TimeTrackingService:
    async def start_learning_session(self, user_id: UUID, module_version_id: UUID) -> LearningSession
    async def record_page_time(self, session_id: UUID, page_events: List[PageTimeEvent]) -> None
    async def record_question_time(self, attempt_id: UUID, question_events: List[QuestionTimeEvent]) -> None
    async def get_time_analytics(self, filters: TimeAnalyticsFilter) -> TimeAnalytics
```

#### Analytics Service
```python
class AnalyticsService:
    async def get_team_overview(self, team_id: UUID, date_range: DateRange) -> TeamAnalytics
    async def get_module_analytics(self, module_id: UUID, filters: AnalyticsFilter) -> ModuleAnalytics
    async def get_assessment_analytics(self, assessment_id: UUID) -> AssessmentAnalytics
    async def generate_report(self, report_config: ReportConfig) -> ReportResult
```

## Data Models

### Core Entities

#### User and Team Management
```python
class User(BaseModel):
    id: UUID
    email: str
    name: str
    status: UserStatus
    created_at: datetime
    last_login_at: Optional[datetime]

class Team(BaseModel):
    id: UUID
    name: str
    created_at: datetime

class TeamMembership(BaseModel):
    id: UUID
    team_id: UUID
    user_id: UUID
    role: TeamRole  # team_admin, content_author, learner, manager
```

#### Content Models
```python
class LearningModule(BaseModel):
    id: UUID
    team_id: UUID
    title: str
    description: str
    status: ContentStatus  # draft, published, archived
    published_version_id: Optional[UUID]
    created_by: UUID
    created_at: datetime

class ModuleVersion(BaseModel):
    id: UUID
    module_id: UUID
    version_number: int
    published_at: datetime
    published_by: UUID
    content_hash: str

class ModulePage(BaseModel):
    id: UUID
    module_id: UUID
    order_index: int
    title: str
    content_json: dict  # TipTap/ProseMirror JSON format
    updated_at: datetime
```

#### Assessment Models
```python
class QuestionBank(BaseModel):
    id: UUID
    team_id: UUID
    name: str
    description: str

class Question(BaseModel):
    id: UUID
    bank_id: UUID
    type: QuestionType  # mcq_single, mcq_multiple, true_false
    prompt: str
    explanation: Optional[str]
    difficulty_tag: Optional[str]

class QuestionOption(BaseModel):
    id: UUID
    question_id: UUID
    option_text: str
    is_correct: bool
    order_index: int

class Assessment(BaseModel):
    id: UUID
    team_id: UUID
    module_id: Optional[UUID]
    title: str
    status: ContentStatus
    max_attempts: int
    pass_percentage: int
    time_limit_seconds: Optional[int]
    randomization_config: dict
```

#### Tracking Models
```python
class AssessmentAttempt(BaseModel):
    id: UUID
    assessment_id: UUID
    user_id: UUID
    attempt_number: int
    status: AttemptStatus  # in_progress, submitted, expired
    started_at: datetime
    submitted_at: Optional[datetime]
    score_percentage: Optional[float]
    passed: Optional[bool]
    total_time_seconds: int

class LearningSession(BaseModel):
    id: UUID
    user_id: UUID
    module_version_id: UUID
    status: SessionStatus  # in_progress, completed
    started_at: datetime
    completed_at: Optional[datetime]
    total_time_seconds: int

class PageTimeEvent(BaseModel):
    id: UUID
    learning_session_id: UUID
    page_version_id: UUID
    enter_at: datetime
    exit_at: datetime
    active_time_seconds: int
    client_event_id: str  # for idempotency
```

## Error Handling

### Error Categories and Responses

#### Authentication Errors
- **401 Unauthorized**: Invalid or expired JWT token
- **403 Forbidden**: Insufficient permissions for requested action

#### Validation Errors
- **400 Bad Request**: Invalid input data with detailed field-level errors
- **422 Unprocessable Entity**: Business rule violations

#### Resource Errors
- **404 Not Found**: Requested resource does not exist
- **409 Conflict**: Resource state conflicts (e.g., attempt limit exceeded)

#### System Errors
- **500 Internal Server Error**: Unexpected system failures with correlation IDs

### Error Response Format
```python
class ErrorResponse(BaseModel):
    error_code: str
    message: str
    details: Optional[dict]
    correlation_id: str
    timestamp: datetime
```

### Retry and Recovery Strategies

#### Time Tracking Resilience
- Client-side buffering of time events with periodic sync
- Idempotency keys to prevent duplicate time recording
- Automatic retry with exponential backoff for failed submissions

#### Assessment Integrity
- Atomic attempt state transitions with database transactions
- Validation of attempt eligibility before question delivery
- Recovery mechanisms for interrupted assessment sessions

## Testing Strategy

### Unit Testing
- **Service Layer**: Comprehensive testing of business logic with mocked dependencies
- **Data Models**: Validation and serialization testing
- **Utilities**: Algorithm testing for randomization and scoring

### Integration Testing
- **API Endpoints**: Full request/response cycle testing with test database
- **Authentication**: RBAC enforcement across different user roles
- **Time Tracking**: End-to-end time recording and aggregation

### End-to-End Testing
- **Learning Workflows**: Complete learner journey from module access to completion
- **Assessment Flows**: Full assessment lifecycle including randomization and scoring
- **Admin Workflows**: Content creation, publishing, and analytics access

### Performance Testing
- **Concurrent Users**: Simulate multiple learners taking assessments simultaneously
- **Time Tracking Load**: High-frequency time event submission testing
- **Analytics Queries**: Performance testing of complex analytical queries

### Test Data Management
- **Fixtures**: Standardized test data for consistent testing scenarios
- **Factories**: Dynamic test data generation for various test cases
- **Cleanup**: Automated test data cleanup to maintain test isolation

## Security Considerations

### Authentication and Authorization
- JWT tokens with configurable expiration times
- Role-based permissions enforced at API gateway level
- Team-scoped data access with automatic filtering

### Data Protection
- Input validation and sanitization for all user inputs
- SQL injection prevention through parameterized queries
- XSS protection through content sanitization

### Assessment Security
- Question bank access restricted to authorized roles
- Correct answers never transmitted to client
- Attempt state validation to prevent manipulation

### Audit and Monitoring
- Comprehensive audit logging for all system actions
- Failed authentication attempt monitoring
- Suspicious activity detection (rapid submissions, unusual time patterns)

## Performance Optimization

### Database Optimization
- Strategic indexing on frequently queried columns
- Query optimization for analytics aggregations
- Connection pooling for concurrent access

### Caching Strategy
- In-memory caching of frequently accessed content
- Client-side caching of static resources
- Optimistic updates for improved user experience

### Frontend Performance
- Code splitting for reduced initial bundle size
- Lazy loading of non-critical components
- Optimized re-rendering through proper state management

## Deployment Architecture

### Development Environment
- Docker Compose setup with hot reloading
- SQLite database with sample data
- Local file storage for development

### Production Considerations
- Containerized deployment with health checks
- Database backup and recovery procedures
- Monitoring and alerting setup
- Horizontal scaling preparation for future growth