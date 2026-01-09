from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class DateRange(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class AnalyticsFilter(BaseModel):
    team_id: Optional[str] = None
    user_id: Optional[str] = None
    module_id: Optional[str] = None
    assessment_id: Optional[str] = None
    date_range: Optional[DateRange] = None


class CompletionMetrics(BaseModel):
    total_learners: int
    completed_learners: int
    completion_rate: float = Field(..., ge=0, le=1)
    in_progress_learners: int
    not_started_learners: int


class PerformanceMetrics(BaseModel):
    total_attempts: int
    passed_attempts: int
    failed_attempts: int
    pass_rate: float = Field(..., ge=0, le=1)
    average_score: float = Field(..., ge=0, le=100)
    score_distribution: Dict[str, int]  # Score ranges as keys


class TimeMetrics(BaseModel):
    total_time_seconds: int
    average_time_seconds: int
    median_time_seconds: int
    min_time_seconds: int
    max_time_seconds: int


class ModuleAnalytics(BaseModel):
    module_id: str
    module_title: str
    completion_metrics: CompletionMetrics
    time_metrics: TimeMetrics
    page_analytics: List[Dict[str, Any]]


class AssessmentAnalytics(BaseModel):
    assessment_id: str
    assessment_title: str
    performance_metrics: PerformanceMetrics
    time_metrics: TimeMetrics
    question_analytics: List[Dict[str, Any]]


class QuestionEffectiveness(BaseModel):
    question_id: str
    question_prompt: str
    difficulty_index: float = Field(..., ge=0, le=1)  # 0 = easy, 1 = hard
    discrimination_index: float = Field(..., ge=-1, le=1)  # How well it separates high/low performers
    total_attempts: int
    correct_attempts: int
    average_time_seconds: int
    is_effective: bool


class TeamAnalytics(BaseModel):
    team_id: str
    team_name: str
    date_range: DateRange
    learner_count: int
    module_analytics: List[ModuleAnalytics]
    assessment_analytics: List[AssessmentAnalytics]
    overall_completion_rate: float
    overall_pass_rate: float
    total_learning_time_seconds: int


class AnalyticsDashboardData(BaseModel):
    team_analytics: Optional[TeamAnalytics] = None
    module_analytics: List[ModuleAnalytics] = []
    assessment_analytics: List[AssessmentAnalytics] = []
    question_effectiveness: List[QuestionEffectiveness] = []
    filters_applied: AnalyticsFilter


class ReportType(str, Enum):
    COMPLETION_SUMMARY = "completion_summary"
    PERFORMANCE_SUMMARY = "performance_summary"
    TIME_ANALYTICS = "time_analytics"
    QUESTION_EFFECTIVENESS = "question_effectiveness"
    COMPREHENSIVE = "comprehensive"


class ReportFormat(str, Enum):
    JSON = "json"
    CSV = "csv"
    EXCEL = "excel"


class ReportConfig(BaseModel):
    report_type: ReportType
    filters: AnalyticsFilter
    include_charts: bool = True
    format: ReportFormat = ReportFormat.JSON
    title: Optional[str] = None
    description: Optional[str] = None


class ReportResult(BaseModel):
    report_id: str
    report_type: ReportType
    format: ReportFormat
    generated_at: datetime
    data: Optional[Dict[str, Any]] = None
    file_path: Optional[str] = None
    download_url: Optional[str] = None
    file_size_bytes: Optional[int] = None


class ScheduledReportConfig(BaseModel):
    name: str
    report_config: ReportConfig
    cron_expression: str
    recipients: List[str] = []
    enabled: bool = True


class ScheduledReport(BaseModel):
    id: str
    config: ScheduledReportConfig
    created_at: datetime
    created_by: str
    last_run_at: Optional[datetime] = None
    next_run_at: Optional[datetime] = None
    status: str = "active"  # active, paused, error


class ExportRequest(BaseModel):
    data_type: str  # "analytics", "completion", "performance", "time_metrics"
    filters: AnalyticsFilter
    format: ReportFormat = ReportFormat.CSV
    include_headers: bool = True
    flatten_nested: bool = True