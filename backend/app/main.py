from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
import asyncio
import logging
from app.core.config import settings
from app.api.api_v1.api import api_router
from app.db.init_db import init_db
from app.core.background_jobs import (
    daily_analytics_job, 
    weekly_question_analysis_job, 
    hourly_performance_alerts_job,
    daily_completion_analysis_job,
    daily_performance_metrics_job,
    run_all_analytics_jobs
)
from app.core.error_handlers import (
    LMSException,
    lms_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    sqlalchemy_exception_handler,
    general_exception_handler,
    health_check_handler
)
from app.core.health_monitor import health_monitor
from app.core.rate_limiting import RateLimitMiddleware, cleanup_rate_limiter
from app.core.security_headers import SecurityHeadersMiddleware, create_secure_cors_middleware

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="""
    ## Learning Management System API
    
    A comprehensive Learning Management System that enables teams to create, deliver, and track learning content with detailed analytics.
    
    ### Key Features
    - **Content Management**: Create and manage learning modules with rich text content
    - **Assessment System**: Build assessments with randomized questions from question banks
    - **Time Tracking**: Detailed tracking of learning engagement at page and question levels
    - **Analytics**: Comprehensive reporting on completion rates, performance, and engagement
    - **Team Management**: Role-based access control with team-scoped permissions
    - **Audit Logging**: Complete audit trail of all system activities
    
    ### Authentication
    This API uses JWT (JSON Web Token) authentication. Include the token in the Authorization header:
    ```
    Authorization: Bearer <your-jwt-token>
    ```
    
    ### Rate Limiting
    API endpoints are rate-limited to prevent abuse. Rate limit information is included in response headers:
    - `X-Rate-Limit-Remaining`: Number of requests remaining in current window
    - `X-Rate-Limit-Reset`: Time when the rate limit window resets
    
    ### Error Handling
    The API returns structured error responses with correlation IDs for tracking:
    ```json
    {
        "error_code": "VALIDATION_ERROR",
        "message": "Invalid input data",
        "details": {"field": "error description"},
        "correlation_id": "uuid",
        "timestamp": "2024-01-01T00:00:00Z"
    }
    ```
    """,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {
            "name": "Authentication",
            "description": "User authentication and authorization operations"
        },
        {
            "name": "Users",
            "description": "User management operations"
        },
        {
            "name": "Teams",
            "description": "Team and membership management"
        },
        {
            "name": "Content",
            "description": "Learning module and content management"
        },
        {
            "name": "Assessments",
            "description": "Assessment and question bank management"
        },
        {
            "name": "Learning",
            "description": "Learner-facing operations for taking courses and assessments"
        },
        {
            "name": "Time Tracking",
            "description": "Time tracking and session management"
        },
        {
            "name": "Analytics",
            "description": "Analytics and reporting operations"
        },
        {
            "name": "Audit",
            "description": "Audit logging and compliance operations"
        },
        {
            "name": "Admin",
            "description": "Administrative operations"
        },
        {
            "name": "Health",
            "description": "System health and monitoring"
        }
    ]
)

# Set up CORS with enhanced security
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=[
        "Accept",
        "Accept-Language", 
        "Content-Language",
        "Content-Type",
        "Authorization",
        "X-Requested-With",
        "X-CSRF-Token",
        "X-Session-Token"
    ],
    expose_headers=[
        "X-Total-Count",
        "X-Rate-Limit-Remaining", 
        "X-Rate-Limit-Reset"
    ],
    max_age=600
)

# Add security headers middleware
app.add_middleware(SecurityHeadersMiddleware)

# Add rate limiting middleware
app.add_middleware(RateLimitMiddleware)

# Add exception handlers
app.add_exception_handler(LMSException, lms_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Background task for analytics (simplified scheduler)
background_tasks_running = False

async def run_background_jobs():
    """Simple background job runner - in production, use a proper scheduler like Celery or APScheduler"""
    global background_tasks_running
    if background_tasks_running:
        return
    
    background_tasks_running = True
    logger.info("Starting comprehensive background analytics jobs")
    
    try:
        # Run comprehensive analytics jobs
        await run_all_analytics_jobs()
        logger.info("All background analytics jobs completed successfully")
        
        # In a real implementation, you would set up proper scheduling here
        # For now, we'll just run the jobs once on startup
        
    except Exception as e:
        logger.error(f"Error in background jobs: {str(e)}")
    finally:
        background_tasks_running = False

@app.on_event("startup")
async def startup_event():
    """Initialize database and start background jobs on startup"""
    init_db()
    
    # Start background jobs (non-blocking)
    asyncio.create_task(run_background_jobs())
    
    # Start rate limiter cleanup task
    asyncio.create_task(cleanup_rate_limiter())

@app.get("/")
async def root():
    return {"message": "Learning Management System API", "version": settings.VERSION}

@app.get("/health")
async def health_check():
    """Comprehensive health check endpoint"""
    return await health_monitor.get_comprehensive_health_status()


@app.get("/health/simple")
async def simple_health_check():
    """Simple health check for load balancers"""
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}