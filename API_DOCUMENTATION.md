# LMS API Documentation

## Overview

The Learning Management System (LMS) provides a comprehensive REST API for managing learning content, assessments, user progress, and analytics. The API is built with FastAPI and follows OpenAPI 3.0 specifications.

## Base URL

- **Development**: `http://localhost:8000`
- **Production**: `https://api.yourdomain.com`

## Authentication

### JWT Authentication

The API uses JWT (JSON Web Token) for authentication. All protected endpoints require a valid JWT token in the Authorization header.

```http
Authorization: Bearer <jwt-token>
```

### Obtaining a Token

```http
POST /api/v1/auth/login
Content-Type: application/json

{
    "email": "user@example.com",
    "password": "password"
}
```

**Response:**
```json
{
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "token_type": "bearer",
    "expires_in": 28800
}
```

### Token Refresh

```http
POST /api/v1/auth/refresh
Authorization: Bearer <current-token>
```

## Rate Limiting

The API implements rate limiting to prevent abuse:

- **Default**: 100 requests per minute per IP
- **Authentication endpoints**: 10 requests per minute per IP
- **File uploads**: 5 requests per minute per user

Rate limit information is included in response headers:
- `X-Rate-Limit-Remaining`: Requests remaining in current window
- `X-Rate-Limit-Reset`: Unix timestamp when window resets

## Error Handling

### Error Response Format

All errors follow a consistent format:

```json
{
    "error_code": "ERROR_TYPE",
    "message": "Human-readable error message",
    "details": {
        "field": "Specific field error details"
    },
    "correlation_id": "uuid-for-tracking",
    "timestamp": "2024-01-01T00:00:00Z"
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `VALIDATION_ERROR` | 400 | Invalid input data |
| `UNAUTHORIZED` | 401 | Authentication required |
| `FORBIDDEN` | 403 | Insufficient permissions |
| `NOT_FOUND` | 404 | Resource not found |
| `CONFLICT` | 409 | Resource conflict |
| `RATE_LIMITED` | 429 | Rate limit exceeded |
| `INTERNAL_ERROR` | 500 | Server error |

## API Endpoints

### Authentication

#### Login
```http
POST /api/v1/auth/login
```

Authenticate user and receive JWT token.

**Request Body:**
```json
{
    "email": "string",
    "password": "string"
}
```

**Response:**
```json
{
    "access_token": "string",
    "token_type": "bearer",
    "expires_in": 28800,
    "user": {
        "id": "uuid",
        "email": "string",
        "name": "string",
        "roles": ["string"]
    }
}
```

#### Logout
```http
POST /api/v1/auth/logout
Authorization: Bearer <token>
```

Invalidate current JWT token.

### Users

#### Get Current User
```http
GET /api/v1/users/me
Authorization: Bearer <token>
```

**Response:**
```json
{
    "id": "uuid",
    "email": "string",
    "name": "string",
    "status": "active",
    "created_at": "2024-01-01T00:00:00Z",
    "teams": [
        {
            "team_id": "uuid",
            "team_name": "string",
            "role": "learner"
        }
    ]
}
```

#### Update User Profile
```http
PUT /api/v1/users/me
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "name": "string",
    "email": "string"
}
```

### Teams

#### List Teams
```http
GET /api/v1/teams
Authorization: Bearer <token>
```

**Query Parameters:**
- `page`: Page number (default: 1)
- `size`: Page size (default: 20)

**Response:**
```json
{
    "items": [
        {
            "id": "uuid",
            "name": "string",
            "created_at": "2024-01-01T00:00:00Z",
            "member_count": 10
        }
    ],
    "total": 50,
    "page": 1,
    "size": 20,
    "pages": 3
}
```

#### Create Team
```http
POST /api/v1/teams
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "name": "string",
    "description": "string"
}
```

### Content Management

#### List Learning Modules
```http
GET /api/v1/content/modules
Authorization: Bearer <token>
```

**Query Parameters:**
- `team_id`: Filter by team (optional)
- `status`: Filter by status (draft, published, archived)
- `page`: Page number
- `size`: Page size

**Response:**
```json
{
    "items": [
        {
            "id": "uuid",
            "title": "string",
            "description": "string",
            "status": "published",
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
            "page_count": 5,
            "has_assessment": true
        }
    ],
    "total": 25,
    "page": 1,
    "size": 20
}
```

#### Create Learning Module
```http
POST /api/v1/content/modules
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "title": "string",
    "description": "string",
    "team_id": "uuid"
}
```

#### Get Module Details
```http
GET /api/v1/content/modules/{module_id}
Authorization: Bearer <token>
```

**Response:**
```json
{
    "id": "uuid",
    "title": "string",
    "description": "string",
    "status": "published",
    "pages": [
        {
            "id": "uuid",
            "title": "string",
            "content": "string",
            "order_index": 1
        }
    ],
    "assessment": {
        "id": "uuid",
        "title": "string",
        "max_attempts": 3,
        "pass_percentage": 80
    }
}
```

### Assessments

#### List Question Banks
```http
GET /api/v1/assessments/question-banks
Authorization: Bearer <token>
```

#### Create Question Bank
```http
POST /api/v1/assessments/question-banks
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "name": "string",
    "description": "string",
    "team_id": "uuid"
}
```

#### Add Question to Bank
```http
POST /api/v1/assessments/question-banks/{bank_id}/questions
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "type": "mcq_single",
    "prompt": "string",
    "explanation": "string",
    "options": [
        {
            "text": "string",
            "is_correct": true
        }
    ]
}
```

### Learning (Learner Operations)

#### Start Learning Session
```http
POST /api/v1/learning/modules/{module_id}/sessions
Authorization: Bearer <token>
```

**Response:**
```json
{
    "session_id": "uuid",
    "module_version_id": "uuid",
    "started_at": "2024-01-01T00:00:00Z",
    "pages": [
        {
            "id": "uuid",
            "title": "string",
            "order_index": 1
        }
    ]
}
```

#### Record Page Time
```http
POST /api/v1/learning/sessions/{session_id}/time
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "events": [
        {
            "page_id": "uuid",
            "enter_at": "2024-01-01T00:00:00Z",
            "exit_at": "2024-01-01T00:00:01Z",
            "active_time_seconds": 60,
            "client_event_id": "uuid"
        }
    ]
}
```

#### Start Assessment Attempt
```http
POST /api/v1/learning/assessments/{assessment_id}/attempts
Authorization: Bearer <token>
```

**Response:**
```json
{
    "attempt_id": "uuid",
    "questions": [
        {
            "id": "uuid",
            "prompt": "string",
            "options": [
                {
                    "id": "uuid",
                    "text": "string"
                }
            ]
        }
    ],
    "time_limit_seconds": 3600,
    "started_at": "2024-01-01T00:00:00Z"
}
```

#### Submit Answer
```http
POST /api/v1/learning/attempts/{attempt_id}/answers
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "question_id": "uuid",
    "selected_options": ["uuid"],
    "time_spent_seconds": 30
}
```

### Analytics

#### Get Team Analytics
```http
GET /api/v1/analytics/teams/{team_id}
Authorization: Bearer <token>
```

**Query Parameters:**
- `start_date`: Start date (ISO format)
- `end_date`: End date (ISO format)
- `module_ids`: Comma-separated module IDs (optional)

**Response:**
```json
{
    "completion_rate": 85.5,
    "average_score": 78.2,
    "total_learners": 50,
    "active_learners": 42,
    "modules": [
        {
            "module_id": "uuid",
            "title": "string",
            "completion_rate": 90.0,
            "average_score": 82.1,
            "average_time_minutes": 45
        }
    ]
}
```

#### Get Module Analytics
```http
GET /api/v1/analytics/modules/{module_id}
Authorization: Bearer <token>
```

**Response:**
```json
{
    "completion_rate": 88.0,
    "average_time_minutes": 42,
    "page_analytics": [
        {
            "page_id": "uuid",
            "title": "string",
            "average_time_seconds": 120,
            "completion_rate": 95.0
        }
    ],
    "assessment_analytics": {
        "average_score": 79.5,
        "pass_rate": 85.0,
        "question_effectiveness": [
            {
                "question_id": "uuid",
                "difficulty_index": 0.65,
                "discrimination_index": 0.42
            }
        ]
    }
}
```

### Audit Logging

#### Get Audit Logs
```http
GET /api/v1/audit/logs
Authorization: Bearer <token>
```

**Query Parameters:**
- `start_date`: Start date filter
- `end_date`: End date filter
- `user_id`: Filter by user
- `action_type`: Filter by action type
- `page`: Page number
- `size`: Page size

**Response:**
```json
{
    "items": [
        {
            "id": "uuid",
            "user_id": "uuid",
            "user_email": "string",
            "action_type": "MODULE_CREATED",
            "resource_type": "module",
            "resource_id": "uuid",
            "details": {},
            "timestamp": "2024-01-01T00:00:00Z",
            "ip_address": "192.168.1.1"
        }
    ],
    "total": 100,
    "page": 1,
    "size": 20
}
```

### Health Monitoring

#### Health Check
```http
GET /health
```

**Response:**
```json
{
    "status": "healthy",
    "timestamp": "2024-01-01T00:00:00Z",
    "version": "1.0.0",
    "checks": {
        "database": "healthy",
        "memory": "healthy",
        "disk": "healthy"
    }
}
```

#### Simple Health Check
```http
GET /health/simple
```

**Response:**
```json
{
    "status": "healthy",
    "timestamp": "2024-01-01T00:00:00Z"
}
```

## Data Models

### User
```json
{
    "id": "uuid",
    "email": "string",
    "name": "string",
    "status": "active|inactive|suspended",
    "created_at": "datetime",
    "last_login_at": "datetime"
}
```

### Team
```json
{
    "id": "uuid",
    "name": "string",
    "description": "string",
    "created_at": "datetime"
}
```

### Learning Module
```json
{
    "id": "uuid",
    "team_id": "uuid",
    "title": "string",
    "description": "string",
    "status": "draft|published|archived",
    "created_at": "datetime",
    "updated_at": "datetime"
}
```

### Assessment
```json
{
    "id": "uuid",
    "team_id": "uuid",
    "title": "string",
    "max_attempts": "integer",
    "pass_percentage": "integer",
    "time_limit_seconds": "integer",
    "randomization_config": "object"
}
```

## SDK Examples

### Python SDK Example

```python
import requests
from typing import Optional

class LMSClient:
    def __init__(self, base_url: str, token: Optional[str] = None):
        self.base_url = base_url
        self.token = token
        self.session = requests.Session()
        if token:
            self.session.headers.update({"Authorization": f"Bearer {token}"})
    
    def login(self, email: str, password: str) -> dict:
        response = self.session.post(
            f"{self.base_url}/api/v1/auth/login",
            json={"email": email, "password": password}
        )
        response.raise_for_status()
        data = response.json()
        self.token = data["access_token"]
        self.session.headers.update({"Authorization": f"Bearer {self.token}"})
        return data
    
    def get_modules(self, team_id: Optional[str] = None) -> dict:
        params = {"team_id": team_id} if team_id else {}
        response = self.session.get(
            f"{self.base_url}/api/v1/content/modules",
            params=params
        )
        response.raise_for_status()
        return response.json()
    
    def start_learning_session(self, module_id: str) -> dict:
        response = self.session.post(
            f"{self.base_url}/api/v1/learning/modules/{module_id}/sessions"
        )
        response.raise_for_status()
        return response.json()

# Usage
client = LMSClient("http://localhost:8000")
client.login("user@example.com", "password")
modules = client.get_modules()
```

### JavaScript SDK Example

```javascript
class LMSClient {
    constructor(baseUrl, token = null) {
        this.baseUrl = baseUrl;
        this.token = token;
    }
    
    async login(email, password) {
        const response = await fetch(`${this.baseUrl}/api/v1/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });
        
        if (!response.ok) {
            throw new Error(`Login failed: ${response.statusText}`);
        }
        
        const data = await response.json();
        this.token = data.access_token;
        return data;
    }
    
    async getModules(teamId = null) {
        const url = new URL(`${this.baseUrl}/api/v1/content/modules`);
        if (teamId) {
            url.searchParams.append('team_id', teamId);
        }
        
        const response = await fetch(url, {
            headers: {
                'Authorization': `Bearer ${this.token}`
            }
        });
        
        if (!response.ok) {
            throw new Error(`Failed to get modules: ${response.statusText}`);
        }
        
        return response.json();
    }
    
    async startLearningSession(moduleId) {
        const response = await fetch(
            `${this.baseUrl}/api/v1/learning/modules/${moduleId}/sessions`,
            {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${this.token}`
                }
            }
        );
        
        if (!response.ok) {
            throw new Error(`Failed to start session: ${response.statusText}`);
        }
        
        return response.json();
    }
}

// Usage
const client = new LMSClient('http://localhost:8000');
await client.login('user@example.com', 'password');
const modules = await client.getModules();
```

## Testing the API

### Using curl

```bash
# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'

# Get modules (replace TOKEN with actual token)
curl -X GET http://localhost:8000/api/v1/content/modules \
  -H "Authorization: Bearer TOKEN"

# Health check
curl -X GET http://localhost:8000/health
```

### Using Postman

1. Import the OpenAPI specification from `/api/v1/openapi.json`
2. Set up environment variables for base URL and token
3. Use the pre-request script to handle authentication

## Interactive Documentation

The API provides interactive documentation through Swagger UI and ReDoc:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **OpenAPI JSON**: `http://localhost:8000/api/v1/openapi.json`

These interfaces allow you to:
- Browse all available endpoints
- View request/response schemas
- Test API calls directly from the browser
- Download the OpenAPI specification

## Versioning

The API uses URL-based versioning:
- Current version: `/api/v1/`
- Future versions: `/api/v2/`, etc.

Breaking changes will result in a new API version. Non-breaking changes (additions) will be made to the current version.

## Support

For API support:
1. Check the interactive documentation at `/docs`
2. Review this documentation
3. Check the GitHub issues for known problems
4. Create a new issue with API-specific details

---

This documentation is automatically generated from the OpenAPI specification and updated with each release.