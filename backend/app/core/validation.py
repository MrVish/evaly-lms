"""
Input validation and sanitization utilities for security hardening.
"""
import re
import html
import bleach
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, validator, Field
from fastapi import HTTPException, status


# Allowed HTML tags and attributes for rich text content
ALLOWED_TAGS = [
    'p', 'br', 'strong', 'em', 'u', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
    'ul', 'ol', 'li', 'blockquote', 'code', 'pre', 'a', 'img'
]

ALLOWED_ATTRIBUTES = {
    'a': ['href', 'title'],
    'img': ['src', 'alt', 'title', 'width', 'height'],
    '*': ['class', 'id']
}

ALLOWED_PROTOCOLS = ['http', 'https', 'mailto']


class ValidationError(Exception):
    """Custom validation error for security violations."""
    pass


def sanitize_html(content: str) -> str:
    """Sanitize HTML content to prevent XSS attacks."""
    if not content:
        return ""
    
    # Use bleach to clean HTML
    cleaned = bleach.clean(
        content,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        protocols=ALLOWED_PROTOCOLS,
        strip=True
    )
    
    return cleaned


def sanitize_text(text: str) -> str:
    """Sanitize plain text input."""
    if not text:
        return ""
    
    # HTML escape the text
    return html.escape(text.strip())


def validate_email(email: str) -> str:
    """Validate email format."""
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_pattern, email):
        raise ValidationError("Invalid email format")
    return email.lower().strip()


def validate_password_strength(password: str) -> str:
    """Validate password strength requirements."""
    if len(password) < 8:
        raise ValidationError("Password must be at least 8 characters long")
    
    if not re.search(r'[A-Z]', password):
        raise ValidationError("Password must contain at least one uppercase letter")
    
    if not re.search(r'[a-z]', password):
        raise ValidationError("Password must contain at least one lowercase letter")
    
    if not re.search(r'\d', password):
        raise ValidationError("Password must contain at least one digit")
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        raise ValidationError("Password must contain at least one special character")
    
    return password


def validate_username(username: str) -> str:
    """Validate username format."""
    if not username or len(username.strip()) < 2:
        raise ValidationError("Username must be at least 2 characters long")
    
    if len(username) > 50:
        raise ValidationError("Username must be less than 50 characters")
    
    # Allow alphanumeric, underscore, hyphen, and space
    if not re.match(r'^[a-zA-Z0-9_\-\s]+$', username):
        raise ValidationError("Username contains invalid characters")
    
    return username.strip()


def validate_content_title(title: str) -> str:
    """Validate content title."""
    if not title or len(title.strip()) < 1:
        raise ValidationError("Title is required")
    
    if len(title) > 200:
        raise ValidationError("Title must be less than 200 characters")
    
    return sanitize_text(title)


def validate_json_content(content: Dict[str, Any]) -> Dict[str, Any]:
    """Validate and sanitize JSON content for rich text editors."""
    if not isinstance(content, dict):
        raise ValidationError("Content must be a valid JSON object")
    
    # Recursively sanitize string values in the JSON
    def sanitize_json_values(obj):
        if isinstance(obj, dict):
            return {k: sanitize_json_values(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [sanitize_json_values(item) for item in obj]
        elif isinstance(obj, str):
            return sanitize_html(obj)
        else:
            return obj
    
    return sanitize_json_values(content)


def validate_team_name(name: str) -> str:
    """Validate team name."""
    if not name or len(name.strip()) < 2:
        raise ValidationError("Team name must be at least 2 characters long")
    
    if len(name) > 100:
        raise ValidationError("Team name must be less than 100 characters")
    
    return sanitize_text(name)


def validate_assessment_config(config: Dict[str, Any]) -> Dict[str, Any]:
    """Validate assessment configuration to prevent manipulation."""
    allowed_keys = {
        'randomize_questions', 'randomize_options', 'questions_per_bank',
        'time_limit_seconds', 'show_results_immediately', 'allow_review'
    }
    
    # Remove any unexpected keys
    validated_config = {k: v for k, v in config.items() if k in allowed_keys}
    
    # Validate specific values
    if 'time_limit_seconds' in validated_config:
        time_limit = validated_config['time_limit_seconds']
        if not isinstance(time_limit, int) or time_limit < 0 or time_limit > 86400:  # Max 24 hours
            raise ValidationError("Invalid time limit")
    
    if 'questions_per_bank' in validated_config:
        questions_per_bank = validated_config['questions_per_bank']
        if not isinstance(questions_per_bank, dict):
            raise ValidationError("questions_per_bank must be a dictionary")
        
        for bank_id, count in questions_per_bank.items():
            if not isinstance(count, int) or count < 1 or count > 100:
                raise ValidationError(f"Invalid question count for bank {bank_id}")
    
    return validated_config


def validate_file_upload(filename: str, content_type: str, file_size: int) -> None:
    """Validate file upload parameters."""
    # Check file size (max 10MB)
    max_size = 10 * 1024 * 1024
    if file_size > max_size:
        raise ValidationError("File size exceeds maximum limit of 10MB")
    
    # Check allowed file types
    allowed_types = {
        'image/jpeg', 'image/png', 'image/gif', 'image/webp',
        'application/pdf', 'text/plain', 'text/csv'
    }
    
    if content_type not in allowed_types:
        raise ValidationError("File type not allowed")
    
    # Check filename
    if not filename or len(filename) > 255:
        raise ValidationError("Invalid filename")
    
    # Check for dangerous file extensions
    dangerous_extensions = {'.exe', '.bat', '.cmd', '.scr', '.pif', '.com', '.js', '.vbs'}
    file_ext = '.' + filename.split('.')[-1].lower() if '.' in filename else ''
    
    if file_ext in dangerous_extensions:
        raise ValidationError("File type not allowed")


class SecureBaseModel(BaseModel):
    """Base model with built-in security validations."""
    
    class Config:
        # Prevent extra fields to avoid injection attacks
        extra = "forbid"
        # Validate assignment to prevent runtime manipulation
        validate_assignment = True
        # Use enum values for better validation
        use_enum_values = True


def create_length_validator(min_length: int = 0, max_length: int = 1000):
    """Create a length validator for string fields."""
    def length_validator(cls, v):
        if v is not None:
            if len(v) < min_length:
                raise ValueError(f'String must be at least {min_length} characters long')
            if len(v) > max_length:
                raise ValueError(f'String must be less than {max_length} characters long')
        return v
    return length_validator


def create_sanitized_string_validator():
    """Create a validator that sanitizes string input."""
    def sanitize_validator(cls, v):
        if v is not None:
            return sanitize_text(v)
        return v
    return sanitize_validator


def create_html_validator():
    """Create a validator that sanitizes HTML content."""
    def html_validator(cls, v):
        if v is not None:
            return sanitize_html(v)
        return v
    return html_validator


# Common field types with built-in validation
SecureString = Field(..., min_length=1, max_length=1000)
SecureEmail = Field(..., pattern=r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
SecureTitle = Field(..., min_length=1, max_length=200)
SecureDescription = Field(None, max_length=2000)