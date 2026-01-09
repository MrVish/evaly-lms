from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime


class AuditLogBase(BaseModel):
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class AuditLogCreate(AuditLogBase):
    user_id: Optional[str] = None
    team_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None


class AuditLogResponse(AuditLogBase):
    id: str
    user_id: Optional[str]
    team_id: Optional[str]
    ip_address: Optional[str]
    user_agent: Optional[str]
    timestamp: datetime
    
    # Related data
    user_name: Optional[str] = None
    team_name: Optional[str] = None

    class Config:
        from_attributes = True


class ContentChangeLogBase(BaseModel):
    change_type: str
    field_changes: Optional[Dict[str, Any]] = None
    version_created: Optional[str] = None


class ContentChangeLogCreate(ContentChangeLogBase):
    module_id: str
    user_id: str


class ContentChangeLogResponse(ContentChangeLogBase):
    id: str
    module_id: str
    user_id: str
    timestamp: datetime
    
    # Related data
    user_name: Optional[str] = None
    module_title: Optional[str] = None

    class Config:
        from_attributes = True


class AuditLogFilter(BaseModel):
    user_id: Optional[str] = None
    team_id: Optional[str] = None
    action: Optional[str] = None
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    ip_address: Optional[str] = None


class AuditLogSearchRequest(BaseModel):
    search_term: str
    team_id: Optional[str] = None
    skip: int = 0
    limit: int = 100


class AuditLogListResponse(BaseModel):
    logs: List[AuditLogResponse]
    total: int
    skip: int
    limit: int


class ContentChangeLogListResponse(BaseModel):
    logs: List[ContentChangeLogResponse]
    total: int
    skip: int
    limit: int


class UserActivitySummary(BaseModel):
    user_id: str
    period_days: int
    total_actions: int
    action_breakdown: Dict[str, int]
    first_activity: Optional[datetime]
    last_activity: Optional[datetime]


class TeamActivitySummary(BaseModel):
    team_id: str
    period_days: int
    total_actions: int
    active_users: int
    user_activity: Dict[str, int]
    action_breakdown: Dict[str, int]


# Common audit action types
class AuditActions:
    # Authentication
    LOGIN = "login"
    LOGOUT = "logout"
    LOGIN_FAILED = "login_failed"
    
    # Content Management
    CREATE_MODULE = "create_module"
    UPDATE_MODULE = "update_module"
    PUBLISH_MODULE = "publish_module"
    ARCHIVE_MODULE = "archive_module"
    DELETE_MODULE = "delete_module"
    
    # Assessment Management
    CREATE_ASSESSMENT = "create_assessment"
    UPDATE_ASSESSMENT = "update_assessment"
    PUBLISH_ASSESSMENT = "publish_assessment"
    DELETE_ASSESSMENT = "delete_assessment"
    
    # Question Bank Management
    CREATE_QUESTION_BANK = "create_question_bank"
    UPDATE_QUESTION_BANK = "update_question_bank"
    DELETE_QUESTION_BANK = "delete_question_bank"
    CREATE_QUESTION = "create_question"
    UPDATE_QUESTION = "update_question"
    DELETE_QUESTION = "delete_question"
    
    # Learning Activities
    START_MODULE = "start_module"
    COMPLETE_MODULE = "complete_module"
    START_ASSESSMENT = "start_assessment"
    SUBMIT_ASSESSMENT = "submit_assessment"
    COMPLETE_ASSESSMENT = "complete_assessment"
    
    # Administrative Actions
    CREATE_USER = "create_user"
    UPDATE_USER = "update_user"
    DEACTIVATE_USER = "deactivate_user"
    CREATE_TEAM = "create_team"
    UPDATE_TEAM = "update_team"
    ADD_TEAM_MEMBER = "add_team_member"
    REMOVE_TEAM_MEMBER = "remove_team_member"
    UPDATE_USER_ROLE = "update_user_role"
    RESET_ATTEMPT = "reset_attempt"
    
    # System Actions
    SYSTEM_BACKUP = "system_backup"
    SYSTEM_MAINTENANCE = "system_maintenance"


# Resource types for audit logging
class ResourceTypes:
    USER = "user"
    TEAM = "team"
    TEAM_MEMBERSHIP = "team_membership"
    LEARNING_MODULE = "learning_module"
    MODULE_VERSION = "module_version"
    MODULE_PAGE = "module_page"
    ASSESSMENT = "assessment"
    QUESTION_BANK = "question_bank"
    QUESTION = "question"
    ASSESSMENT_ATTEMPT = "assessment_attempt"
    LEARNING_SESSION = "learning_session"
    SYSTEM = "system"