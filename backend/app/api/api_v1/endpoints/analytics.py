from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
import os

from app.api.deps import get_current_user, get_db
from app.models.user import User, TeamRole
from app.services.analytics_service import AnalyticsService
from app.schemas.analytics import (
    AnalyticsFilter, DateRange, TeamAnalytics, ModuleAnalytics, 
    AssessmentAnalytics, QuestionEffectiveness, AnalyticsDashboardData,
    ReportConfig, ReportResult, ExportRequest, ScheduledReportConfig
)

router = APIRouter()


def get_analytics_service(db: Session = Depends(get_db)) -> AnalyticsService:
    return AnalyticsService(db)


def check_analytics_permission(current_user: User, team_id: Optional[str] = None):
    """Check if user has permission to view analytics"""
    # Platform admins can view all analytics
    if any(m.role == TeamRole.PLATFORM_ADMIN for m in current_user.team_memberships):
        return True
    
    # Team admins and managers can view their team's analytics
    if team_id:
        user_roles = [m.role for m in current_user.team_memberships if m.team_id == team_id]
        if TeamRole.TEAM_ADMIN in user_roles or TeamRole.MANAGER in user_roles:
            return True
    
    raise HTTPException(status_code=403, detail="Insufficient permissions to view analytics")


@router.get("/dashboard", response_model=AnalyticsDashboardData)
async def get_analytics_dashboard(
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    module_id: Optional[str] = Query(None, description="Filter by module ID"),
    assessment_id: Optional[str] = Query(None, description="Filter by assessment ID"),
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    start_date: Optional[datetime] = Query(None, description="Start date for filtering"),
    end_date: Optional[datetime] = Query(None, description="End date for filtering"),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get comprehensive analytics dashboard data
    Requirement 6.5: Implement analytics dashboard with filtering and visualization
    """
    check_analytics_permission(current_user, team_id)
    
    # If no team specified, use user's first team (for non-platform admins)
    if not team_id and not any(m.role == TeamRole.PLATFORM_ADMIN for m in current_user.team_memberships):
        if current_user.team_memberships:
            team_id = current_user.team_memberships[0].team_id
        else:
            raise HTTPException(status_code=400, detail="No team access available")

    date_range = None
    if start_date or end_date:
        date_range = DateRange(start_date=start_date, end_date=end_date)

    filters = AnalyticsFilter(
        team_id=team_id,
        module_id=module_id,
        assessment_id=assessment_id,
        user_id=user_id,
        date_range=date_range
    )

    return analytics_service.generate_analytics_dashboard_data(filters)


@router.get("/teams/{team_id}", response_model=TeamAnalytics)
async def get_team_analytics(
    team_id: str,
    start_date: Optional[datetime] = Query(None, description="Start date for filtering"),
    end_date: Optional[datetime] = Query(None, description="End date for filtering"),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get comprehensive analytics for a specific team
    Requirement 6.1: Display completion rates by module and team within specified time windows
    """
    check_analytics_permission(current_user, team_id)

    date_range = None
    if start_date or end_date:
        date_range = DateRange(start_date=start_date, end_date=end_date)

    try:
        return analytics_service.get_team_analytics(team_id, date_range)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/modules/{module_id}", response_model=ModuleAnalytics)
async def get_module_analytics(
    module_id: str,
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    start_date: Optional[datetime] = Query(None, description="Start date for filtering"),
    end_date: Optional[datetime] = Query(None, description="End date for filtering"),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get detailed analytics for a specific module
    Requirement 6.1: Display completion rates by module
    """
    check_analytics_permission(current_user, team_id)

    date_range = None
    if start_date or end_date:
        date_range = DateRange(start_date=start_date, end_date=end_date)

    filters = AnalyticsFilter(
        team_id=team_id,
        user_id=user_id,
        date_range=date_range
    )

    try:
        return analytics_service.get_module_analytics(module_id, filters)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/assessments/{assessment_id}", response_model=AssessmentAnalytics)
async def get_assessment_analytics(
    assessment_id: str,
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    start_date: Optional[datetime] = Query(None, description="Start date for filtering"),
    end_date: Optional[datetime] = Query(None, description="End date for filtering"),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get detailed analytics for a specific assessment
    Requirement 6.2: Show average scores, pass rates, and score distributions for assessments
    """
    check_analytics_permission(current_user, team_id)

    date_range = None
    if start_date or end_date:
        date_range = DateRange(start_date=start_date, end_date=end_date)

    filters = AnalyticsFilter(
        team_id=team_id,
        user_id=user_id,
        date_range=date_range
    )

    try:
        return analytics_service.get_assessment_analytics(assessment_id, filters)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/questions/effectiveness", response_model=List[QuestionEffectiveness])
async def get_question_effectiveness(
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    assessment_id: Optional[str] = Query(None, description="Filter by assessment ID"),
    start_date: Optional[datetime] = Query(None, description="Start date for filtering"),
    end_date: Optional[datetime] = Query(None, description="End date for filtering"),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get question effectiveness analysis
    Requirement 6.4: Show difficulty index and most-missed questions
    """
    check_analytics_permission(current_user, team_id)

    date_range = None
    if start_date or end_date:
        date_range = DateRange(start_date=start_date, end_date=end_date)

    filters = AnalyticsFilter(
        team_id=team_id,
        assessment_id=assessment_id,
        date_range=date_range
    )

    return analytics_service.get_question_effectiveness_analysis(filters)


@router.post("/reports/generate", response_model=ReportResult)
async def generate_report(
    config: ReportConfig,
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Generate analytics report based on configuration
    """
    check_analytics_permission(current_user, config.filters.team_id)

    try:
        return analytics_service.generate_report(config)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/time-metrics/summary")
async def get_time_metrics_summary(
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    module_id: Optional[str] = Query(None, description="Filter by module ID"),
    assessment_id: Optional[str] = Query(None, description="Filter by assessment ID"),
    start_date: Optional[datetime] = Query(None, description="Start date for filtering"),
    end_date: Optional[datetime] = Query(None, description="End date for filtering"),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get time metrics summary
    Requirement 6.3: Display time metrics including average time per module, page, and question
    """
    check_analytics_permission(current_user, team_id)

    date_range = None
    if start_date or end_date:
        date_range = DateRange(start_date=start_date, end_date=end_date)

    filters = AnalyticsFilter(
        team_id=team_id,
        module_id=module_id,
        assessment_id=assessment_id,
        date_range=date_range
    )

    dashboard_data = analytics_service.generate_analytics_dashboard_data(filters)
    
    # Extract time metrics from dashboard data
    time_summary = {
        "module_time_metrics": [m.time_metrics for m in dashboard_data.module_analytics],
        "assessment_time_metrics": [a.time_metrics for a in dashboard_data.assessment_analytics],
        "total_learning_time": dashboard_data.team_analytics.total_learning_time_seconds if dashboard_data.team_analytics else 0
    }

    return time_summary


@router.get("/completion-trends")
async def get_completion_trends(
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    days: int = Query(30, description="Number of days to analyze", ge=1, le=365),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get completion trends over time
    Requirement 6.1: Display completion rates by module and team within specified time windows
    """
    check_analytics_permission(current_user, team_id)
    
    # This would be implemented in the analytics service
    # For now, return a placeholder response
    return {
        "trends": [],
        "summary": {
            "total_completions": 0,
            "trend_direction": "stable",
            "period_days": days
        }
    }


@router.get("/performance-trends")
async def get_performance_trends(
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    days: int = Query(30, description="Number of days to analyze", ge=1, le=365),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get performance trends over time
    Requirement 6.2: Show average scores, pass rates, and score distributions for assessments
    """
    check_analytics_permission(current_user, team_id)
    
    # This would be implemented in the analytics service
    return {
        "trends": [],
        "summary": {
            "average_score_trend": "stable",
            "pass_rate_trend": "stable",
            "period_days": days
        }
    }


@router.get("/learner-insights")
async def get_learner_insights(
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get insights about learner performance and engagement
    """
    check_analytics_permission(current_user, team_id)
    
    # This would provide insights like struggling learners, top performers, etc.
    return {
        "struggling_learners": [],
        "top_performers": [],
        "engagement_metrics": {
            "high_engagement": 0,
            "medium_engagement": 0,
            "low_engagement": 0
        }
    }


@router.post("/reports/schedule")
async def schedule_report(
    config: ScheduledReportConfig,
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Schedule a recurring analytics report
    """
    check_analytics_permission(current_user, config.report_config.filters.team_id)
    
    try:
        scheduled_report = analytics_service.create_scheduled_report(config, current_user.id)
        return {
            "schedule_id": scheduled_report.id,
            "message": "Report scheduled successfully",
            "next_run": scheduled_report.next_run_at.isoformat() if scheduled_report.next_run_at else None
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/export", response_model=ReportResult)
async def export_analytics_data(
    request: ExportRequest,
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Export analytics data in specified format (CSV, Excel)
    """
    check_analytics_permission(current_user, request.filters.team_id)
    
    try:
        return analytics_service.export_data(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/reports/{report_id}/download")
async def download_report(
    report_id: str,
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Download a generated report file
    """
    file_path = analytics_service.get_report_file(report_id)
    
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Report file not found")
    
    filename = os.path.basename(file_path)
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='application/octet-stream'
    )


@router.get("/exports/{export_id}/download")
async def download_export(
    export_id: str,
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Download an exported data file
    """
    file_path = analytics_service.get_report_file(export_id)
    
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Export file not found")
    
    filename = os.path.basename(file_path)
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type='application/octet-stream'
    )


@router.get("/visualization-data")
async def get_visualization_data(
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    chart_type: str = Query(..., description="Type of chart data needed"),
    start_date: Optional[datetime] = Query(None, description="Start date for filtering"),
    end_date: Optional[datetime] = Query(None, description="End date for filtering"),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get data formatted for specific chart visualizations
    """
    check_analytics_permission(current_user, team_id)
    
    date_range = None
    if start_date or end_date:
        date_range = DateRange(start_date=start_date, end_date=end_date)

    filters = AnalyticsFilter(team_id=team_id, date_range=date_range)
    
    if chart_type == "completion_trends":
        # Return data for completion trends chart
        dashboard_data = analytics_service.generate_analytics_dashboard_data(filters)
        return {
            "chart_type": "completion_trends",
            "data": [
                {
                    "module": module.module_title,
                    "completion_rate": module.completion_metrics.completion_rate,
                    "total_learners": module.completion_metrics.total_learners,
                    "completed_learners": module.completion_metrics.completed_learners
                }
                for module in dashboard_data.module_analytics
            ]
        }
    
    elif chart_type == "performance_distribution":
        # Return data for performance distribution chart
        dashboard_data = analytics_service.generate_analytics_dashboard_data(filters)
        return {
            "chart_type": "performance_distribution",
            "data": [
                {
                    "assessment": assessment.assessment_title,
                    "score_distribution": assessment.performance_metrics.score_distribution,
                    "average_score": assessment.performance_metrics.average_score,
                    "pass_rate": assessment.performance_metrics.pass_rate
                }
                for assessment in dashboard_data.assessment_analytics
            ]
        }
    
    elif chart_type == "time_analytics":
        # Return data for time analytics charts
        dashboard_data = analytics_service.generate_analytics_dashboard_data(filters)
        return {
            "chart_type": "time_analytics",
            "data": {
                "modules": [
                    {
                        "title": module.module_title,
                        "average_time": module.time_metrics.average_time_seconds,
                        "total_time": module.time_metrics.total_time_seconds
                    }
                    for module in dashboard_data.module_analytics
                ],
                "assessments": [
                    {
                        "title": assessment.assessment_title,
                        "average_time": assessment.time_metrics.average_time_seconds,
                        "total_time": assessment.time_metrics.total_time_seconds
                    }
                    for assessment in dashboard_data.assessment_analytics
                ]
            }
        }
    
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported chart type: {chart_type}")


@router.get("/summary-stats")
async def get_summary_statistics(
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    current_user: User = Depends(get_current_user),
    analytics_service: AnalyticsService = Depends(get_analytics_service)
):
    """
    Get high-level summary statistics for dashboard cards
    """
    check_analytics_permission(current_user, team_id)
    
    filters = AnalyticsFilter(team_id=team_id)
    dashboard_data = analytics_service.generate_analytics_dashboard_data(filters)
    
    # Calculate summary statistics
    total_modules = len(dashboard_data.module_analytics)
    total_assessments = len(dashboard_data.assessment_analytics)
    
    avg_completion_rate = 0
    avg_pass_rate = 0
    total_learning_time = 0
    
    if dashboard_data.module_analytics:
        avg_completion_rate = sum(m.completion_metrics.completion_rate for m in dashboard_data.module_analytics) / total_modules
    
    if dashboard_data.assessment_analytics:
        avg_pass_rate = sum(a.performance_metrics.pass_rate for a in dashboard_data.assessment_analytics) / total_assessments
    
    if dashboard_data.team_analytics:
        total_learning_time = dashboard_data.team_analytics.total_learning_time_seconds
    
    return {
        "summary": {
            "total_modules": total_modules,
            "total_assessments": total_assessments,
            "average_completion_rate": round(avg_completion_rate, 3),
            "average_pass_rate": round(avg_pass_rate, 3),
            "total_learning_time_seconds": total_learning_time,
            "total_learners": dashboard_data.team_analytics.learner_count if dashboard_data.team_analytics else 0
        },
        "trends": {
            "completion_trend": "stable",  # Would calculate actual trends
            "performance_trend": "stable",
            "engagement_trend": "stable"
        }
    }