from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, case, text
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import statistics
import uuid
import csv
import io
import json
import os
from pathlib import Path

from app.models.user import User, Team, TeamMembership, TeamRole
from app.models.content import LearningModule, ModuleVersion
from app.models.assessment import Assessment, Question, QuestionOption
from app.models.tracking import AssessmentAttempt, LearningSession, PageTimeEvent, QuestionTimeEvent, AttemptStatus, SessionStatus
from app.models.answer import AttemptAnswer
from app.schemas.analytics import (
    AnalyticsFilter, DateRange, CompletionMetrics, PerformanceMetrics, 
    TimeMetrics, ModuleAnalytics, AssessmentAnalytics, QuestionEffectiveness,
    TeamAnalytics, AnalyticsDashboardData, ReportConfig, ReportResult, ReportType,
    ReportFormat, ExportRequest, ScheduledReportConfig, ScheduledReport
)


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db
        self.reports_dir = Path("reports")
        self.reports_dir.mkdir(exist_ok=True)

    def get_team_analytics(self, team_id: str, date_range: Optional[DateRange] = None) -> TeamAnalytics:
        """
        Get comprehensive analytics for a team
        Requirement 6.1: Display completion rates by module and team within specified time windows
        """
        team = self.db.query(Team).filter(Team.id == team_id).first()
        if not team:
            raise ValueError(f"Team {team_id} not found")

        # Get team learners
        learner_count = self.db.query(TeamMembership).filter(
            TeamMembership.team_id == team_id,
            TeamMembership.role == TeamRole.LEARNER
        ).count()

        # Get module analytics for the team
        module_analytics = self._get_team_module_analytics(team_id, date_range)
        
        # Get assessment analytics for the team
        assessment_analytics = self._get_team_assessment_analytics(team_id, date_range)

        # Calculate overall metrics
        overall_completion_rate = self._calculate_overall_completion_rate(module_analytics)
        overall_pass_rate = self._calculate_overall_pass_rate(assessment_analytics)
        total_learning_time = self._calculate_total_learning_time(team_id, date_range)

        return TeamAnalytics(
            team_id=team_id,
            team_name=team.name,
            date_range=date_range or DateRange(),
            learner_count=learner_count,
            module_analytics=module_analytics,
            assessment_analytics=assessment_analytics,
            overall_completion_rate=overall_completion_rate,
            overall_pass_rate=overall_pass_rate,
            total_learning_time_seconds=total_learning_time
        )

    def get_module_analytics(self, module_id: str, filters: Optional[AnalyticsFilter] = None) -> ModuleAnalytics:
        """
        Get detailed analytics for a specific module
        Requirement 6.1: Display completion rates by module
        """
        module = self.db.query(LearningModule).filter(LearningModule.id == module_id).first()
        if not module:
            raise ValueError(f"Module {module_id} not found")

        # Apply filters
        base_query = self.db.query(LearningSession).filter(
            LearningSession.module_version_id.in_(
                self.db.query(ModuleVersion.id).filter(ModuleVersion.module_id == module_id)
            )
        )

        if filters:
            if filters.team_id:
                base_query = base_query.join(User).join(TeamMembership).filter(
                    TeamMembership.team_id == filters.team_id
                )
            if filters.user_id:
                base_query = base_query.filter(LearningSession.user_id == filters.user_id)
            if filters.date_range:
                if filters.date_range.start_date:
                    base_query = base_query.filter(LearningSession.started_at >= filters.date_range.start_date)
                if filters.date_range.end_date:
                    base_query = base_query.filter(LearningSession.started_at <= filters.date_range.end_date)

        # Calculate completion metrics
        total_sessions = base_query.count()
        completed_sessions = base_query.filter(LearningSession.status == SessionStatus.COMPLETED).count()
        
        # Get unique learners
        unique_learners = base_query.with_entities(LearningSession.user_id).distinct().count()
        completed_learners = base_query.filter(LearningSession.status == SessionStatus.COMPLETED)\
            .with_entities(LearningSession.user_id).distinct().count()

        completion_metrics = CompletionMetrics(
            total_learners=unique_learners,
            completed_learners=completed_learners,
            completion_rate=completed_learners / unique_learners if unique_learners > 0 else 0,
            in_progress_learners=unique_learners - completed_learners,
            not_started_learners=0  # Would need additional logic to calculate
        )

        # Calculate time metrics
        time_data = base_query.with_entities(LearningSession.total_time_seconds).all()
        time_values = [t[0] for t in time_data if t[0] is not None]
        
        time_metrics = TimeMetrics(
            total_time_seconds=sum(time_values),
            average_time_seconds=int(statistics.mean(time_values)) if time_values else 0,
            median_time_seconds=int(statistics.median(time_values)) if time_values else 0,
            min_time_seconds=min(time_values) if time_values else 0,
            max_time_seconds=max(time_values) if time_values else 0
        )

        # Get page analytics
        page_analytics = self._get_module_page_analytics(module_id, filters)

        return ModuleAnalytics(
            module_id=module_id,
            module_title=module.title,
            completion_metrics=completion_metrics,
            time_metrics=time_metrics,
            page_analytics=page_analytics
        )

    def get_assessment_analytics(self, assessment_id: str, filters: Optional[AnalyticsFilter] = None) -> AssessmentAnalytics:
        """
        Get detailed analytics for a specific assessment
        Requirement 6.2: Show average scores, pass rates, and score distributions
        """
        assessment = self.db.query(Assessment).filter(Assessment.id == assessment_id).first()
        if not assessment:
            raise ValueError(f"Assessment {assessment_id} not found")

        # Apply filters
        base_query = self.db.query(AssessmentAttempt).filter(
            AssessmentAttempt.assessment_id == assessment_id,
            AssessmentAttempt.status == AttemptStatus.SUBMITTED
        )

        if filters:
            if filters.team_id:
                base_query = base_query.join(User).join(TeamMembership).filter(
                    TeamMembership.team_id == filters.team_id
                )
            if filters.user_id:
                base_query = base_query.filter(AssessmentAttempt.user_id == filters.user_id)
            if filters.date_range:
                if filters.date_range.start_date:
                    base_query = base_query.filter(AssessmentAttempt.started_at >= filters.date_range.start_date)
                if filters.date_range.end_date:
                    base_query = base_query.filter(AssessmentAttempt.started_at <= filters.date_range.end_date)

        # Calculate performance metrics
        attempts = base_query.all()
        total_attempts = len(attempts)
        passed_attempts = len([a for a in attempts if a.passed])
        failed_attempts = total_attempts - passed_attempts
        
        scores = [a.score_percentage for a in attempts if a.score_percentage is not None]
        average_score = statistics.mean(scores) if scores else 0

        # Score distribution
        score_distribution = self._calculate_score_distribution(scores)

        performance_metrics = PerformanceMetrics(
            total_attempts=total_attempts,
            passed_attempts=passed_attempts,
            failed_attempts=failed_attempts,
            pass_rate=passed_attempts / total_attempts if total_attempts > 0 else 0,
            average_score=average_score,
            score_distribution=score_distribution
        )

        # Calculate time metrics
        time_values = [a.total_time_seconds for a in attempts if a.total_time_seconds is not None]
        
        time_metrics = TimeMetrics(
            total_time_seconds=sum(time_values),
            average_time_seconds=int(statistics.mean(time_values)) if time_values else 0,
            median_time_seconds=int(statistics.median(time_values)) if time_values else 0,
            min_time_seconds=min(time_values) if time_values else 0,
            max_time_seconds=max(time_values) if time_values else 0
        )

        # Get question analytics
        question_analytics = self._get_assessment_question_analytics(assessment_id, filters)

        return AssessmentAnalytics(
            assessment_id=assessment_id,
            assessment_title=assessment.title,
            performance_metrics=performance_metrics,
            time_metrics=time_metrics,
            question_analytics=question_analytics
        )

    def get_question_effectiveness_analysis(self, filters: Optional[AnalyticsFilter] = None) -> List[QuestionEffectiveness]:
        """
        Analyze question effectiveness across assessments
        Requirement 6.4: Show difficulty index and most-missed questions
        """
        # Base query for questions with attempts
        base_query = self.db.query(Question).join(AttemptAnswer).join(AssessmentAttempt)

        if filters:
            if filters.team_id:
                base_query = base_query.join(Assessment).filter(Assessment.team_id == filters.team_id)
            if filters.assessment_id:
                base_query = base_query.join(Assessment).filter(Assessment.id == filters.assessment_id)
            if filters.date_range:
                if filters.date_range.start_date:
                    base_query = base_query.filter(AssessmentAttempt.started_at >= filters.date_range.start_date)
                if filters.date_range.end_date:
                    base_query = base_query.filter(AssessmentAttempt.started_at <= filters.date_range.end_date)

        questions = base_query.distinct().all()
        effectiveness_results = []

        for question in questions:
            # Get all answers for this question
            answers_query = self.db.query(AttemptAnswer).filter(
                AttemptAnswer.question_id == question.id
            ).join(AssessmentAttempt).filter(
                AssessmentAttempt.status == AttemptStatus.SUBMITTED
            )

            if filters:
                if filters.team_id:
                    answers_query = answers_query.join(Assessment).filter(Assessment.team_id == filters.team_id)
                if filters.date_range:
                    if filters.date_range.start_date:
                        answers_query = answers_query.filter(AssessmentAttempt.started_at >= filters.date_range.start_date)
                    if filters.date_range.end_date:
                        answers_query = answers_query.filter(AssessmentAttempt.started_at <= filters.date_range.end_date)

            answers = answers_query.all()
            
            if not answers:
                continue

            total_attempts = len(answers)
            correct_attempts = len([a for a in answers if a.is_correct])
            
            # Calculate difficulty index (proportion of correct answers)
            difficulty_index = 1 - (correct_attempts / total_attempts)  # 0 = easy, 1 = hard
            
            # Calculate discrimination index (simplified version)
            # This would ideally compare high vs low performers
            discrimination_index = self._calculate_discrimination_index(question.id, answers)
            
            # Get average time spent on this question
            time_events = self.db.query(QuestionTimeEvent).filter(
                QuestionTimeEvent.question_id == question.id
            ).all()
            
            avg_time = int(statistics.mean([e.active_time_seconds for e in time_events])) if time_events else 0
            
            # Determine if question is effective (basic criteria)
            is_effective = (
                0.2 <= difficulty_index <= 0.8 and  # Not too easy or too hard
                discrimination_index > 0.2 and      # Good discrimination
                total_attempts >= 5                 # Sufficient data
            )

            effectiveness_results.append(QuestionEffectiveness(
                question_id=question.id,
                question_prompt=question.prompt[:100] + "..." if len(question.prompt) > 100 else question.prompt,
                difficulty_index=difficulty_index,
                discrimination_index=discrimination_index,
                total_attempts=total_attempts,
                correct_attempts=correct_attempts,
                average_time_seconds=avg_time,
                is_effective=is_effective
            ))

        return effectiveness_results

    def generate_analytics_dashboard_data(self, filters: AnalyticsFilter) -> AnalyticsDashboardData:
        """
        Generate comprehensive dashboard data
        Requirement 6.5: Allow filtering analytics by team, date range, and specific modules or assessments
        """
        dashboard_data = AnalyticsDashboardData(filters_applied=filters)

        # Get team analytics if team_id is specified
        if filters.team_id:
            dashboard_data.team_analytics = self.get_team_analytics(filters.team_id, filters.date_range)

        # Get module analytics
        if filters.module_id:
            module_analytics = self.get_module_analytics(filters.module_id, filters)
            dashboard_data.module_analytics = [module_analytics]
        elif filters.team_id:
            # Get all modules for the team
            modules = self.db.query(LearningModule).filter(LearningModule.team_id == filters.team_id).all()
            dashboard_data.module_analytics = [
                self.get_module_analytics(module.id, filters) for module in modules
            ]

        # Get assessment analytics
        if filters.assessment_id:
            assessment_analytics = self.get_assessment_analytics(filters.assessment_id, filters)
            dashboard_data.assessment_analytics = [assessment_analytics]
        elif filters.team_id:
            # Get all assessments for the team
            assessments = self.db.query(Assessment).filter(Assessment.team_id == filters.team_id).all()
            dashboard_data.assessment_analytics = [
                self.get_assessment_analytics(assessment.id, filters) for assessment in assessments
            ]

        # Get question effectiveness analysis
        dashboard_data.question_effectiveness = self.get_question_effectiveness_analysis(filters)

        return dashboard_data

    def generate_report(self, config: ReportConfig) -> ReportResult:
        """
        Generate analytics report based on configuration with support for multiple formats
        """
        report_id = str(uuid.uuid4())
        
        # Generate data based on report type
        if config.report_type == ReportType.COMPREHENSIVE:
            data = self.generate_analytics_dashboard_data(config.filters).model_dump()
        elif config.report_type == ReportType.COMPLETION_SUMMARY:
            data = self._generate_completion_report(config.filters)
        elif config.report_type == ReportType.PERFORMANCE_SUMMARY:
            data = self._generate_performance_report(config.filters)
        elif config.report_type == ReportType.TIME_ANALYTICS:
            data = self._generate_time_report(config.filters)
        elif config.report_type == ReportType.QUESTION_EFFECTIVENESS:
            data = {"question_effectiveness": [q.model_dump() for q in self.get_question_effectiveness_analysis(config.filters)]}
        else:
            raise ValueError(f"Unsupported report type: {config.report_type}")

        # Handle different output formats
        if config.format == ReportFormat.JSON:
            return ReportResult(
                report_id=report_id,
                report_type=config.report_type,
                format=config.format,
                generated_at=datetime.utcnow(),
                data=data
            )
        elif config.format in [ReportFormat.CSV, ReportFormat.EXCEL]:
            file_path = self._export_to_file(data, config, report_id)
            file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
            
            return ReportResult(
                report_id=report_id,
                report_type=config.report_type,
                format=config.format,
                generated_at=datetime.utcnow(),
                file_path=file_path,
                download_url=f"/api/v1/analytics/reports/{report_id}/download",
                file_size_bytes=file_size
            )
        else:
            raise ValueError(f"Unsupported format: {config.format}")

    def export_data(self, request: ExportRequest) -> ReportResult:
        """
        Export analytics data in specified format
        """
        export_id = str(uuid.uuid4())
        
        # Generate data based on data type
        if request.data_type == "analytics":
            data = self.generate_analytics_dashboard_data(request.filters).model_dump()
        elif request.data_type == "completion":
            data = self._generate_completion_report(request.filters)
        elif request.data_type == "performance":
            data = self._generate_performance_report(request.filters)
        elif request.data_type == "time_metrics":
            data = self._generate_time_report(request.filters)
        else:
            raise ValueError(f"Unsupported data type: {request.data_type}")

        # Export to file
        config = ReportConfig(
            report_type=ReportType.COMPREHENSIVE,
            filters=request.filters,
            format=request.format
        )
        
        file_path = self._export_to_file(data, config, export_id)
        file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
        
        return ReportResult(
            report_id=export_id,
            report_type=ReportType.COMPREHENSIVE,
            format=request.format,
            generated_at=datetime.utcnow(),
            file_path=file_path,
            download_url=f"/api/v1/analytics/exports/{export_id}/download",
            file_size_bytes=file_size
        )

    def _export_to_file(self, data: Dict[str, Any], config: ReportConfig, file_id: str) -> str:
        """
        Export data to file in specified format
        """
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"{config.report_type.value}_{timestamp}_{file_id}"
        
        if config.format == ReportFormat.CSV:
            file_path = self.reports_dir / f"{filename}.csv"
            self._export_to_csv(data, file_path, config)
        elif config.format == ReportFormat.EXCEL:
            file_path = self.reports_dir / f"{filename}.xlsx"
            self._export_to_excel(data, file_path, config)
        else:
            raise ValueError(f"Unsupported export format: {config.format}")
        
        return str(file_path)

    def _export_to_csv(self, data: Dict[str, Any], file_path: Path, config: ReportConfig):
        """
        Export data to CSV format
        """
        with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
            if config.report_type == ReportType.QUESTION_EFFECTIVENESS:
                self._write_question_effectiveness_csv(data, csvfile)
            elif config.report_type == ReportType.COMPLETION_SUMMARY:
                self._write_completion_summary_csv(data, csvfile)
            elif config.report_type == ReportType.PERFORMANCE_SUMMARY:
                self._write_performance_summary_csv(data, csvfile)
            elif config.report_type == ReportType.TIME_ANALYTICS:
                self._write_time_analytics_csv(data, csvfile)
            else:
                self._write_comprehensive_csv(data, csvfile)

    def _write_question_effectiveness_csv(self, data: Dict[str, Any], csvfile):
        """Write question effectiveness data to CSV"""
        writer = csv.writer(csvfile)
        writer.writerow([
            'Question ID', 'Question Prompt', 'Difficulty Index', 'Discrimination Index',
            'Total Attempts', 'Correct Attempts', 'Success Rate', 'Average Time (seconds)', 'Is Effective'
        ])
        
        for question in data.get('question_effectiveness', []):
            success_rate = question['correct_attempts'] / question['total_attempts'] if question['total_attempts'] > 0 else 0
            writer.writerow([
                question['question_id'],
                question['question_prompt'][:100] + '...' if len(question['question_prompt']) > 100 else question['question_prompt'],
                round(question['difficulty_index'], 3),
                round(question['discrimination_index'], 3),
                question['total_attempts'],
                question['correct_attempts'],
                round(success_rate, 3),
                question['average_time_seconds'],
                'Yes' if question['is_effective'] else 'No'
            ])

    def _write_completion_summary_csv(self, data: Dict[str, Any], csvfile):
        """Write completion summary data to CSV"""
        writer = csv.writer(csvfile)
        
        # Team completion summary
        if 'team_completion' in data:
            team_data = data['team_completion']
            writer.writerow(['Team Completion Summary'])
            writer.writerow(['Team Name', 'Learner Count', 'Overall Completion Rate', 'Overall Pass Rate'])
            writer.writerow([
                team_data['team_name'],
                team_data['learner_count'],
                round(team_data['overall_completion_rate'], 3),
                round(team_data['overall_pass_rate'], 3)
            ])
            writer.writerow([])  # Empty row
        
        # Module completions
        if 'module_completions' in data:
            writer.writerow(['Module Completion Details'])
            writer.writerow([
                'Total Learners', 'Completed Learners', 'Completion Rate',
                'In Progress', 'Not Started'
            ])
            
            for module in data['module_completions']:
                writer.writerow([
                    module['total_learners'],
                    module['completed_learners'],
                    round(module['completion_rate'], 3),
                    module['in_progress_learners'],
                    module['not_started_learners']
                ])

    def _write_performance_summary_csv(self, data: Dict[str, Any], csvfile):
        """Write performance summary data to CSV"""
        writer = csv.writer(csvfile)
        
        if 'team_performance' in data:
            team_perf = data['team_performance']
            writer.writerow(['Team Performance Summary'])
            writer.writerow(['Overall Pass Rate'])
            writer.writerow([round(team_perf['overall_pass_rate'], 3)])
            writer.writerow([])
            
            writer.writerow(['Assessment Performance Details'])
            writer.writerow([
                'Total Attempts', 'Passed Attempts', 'Failed Attempts',
                'Pass Rate', 'Average Score'
            ])
            
            for assessment in team_perf['assessment_performance']:
                writer.writerow([
                    assessment['total_attempts'],
                    assessment['passed_attempts'],
                    assessment['failed_attempts'],
                    round(assessment['pass_rate'], 3),
                    round(assessment['average_score'], 2)
                ])

    def _write_time_analytics_csv(self, data: Dict[str, Any], csvfile):
        """Write time analytics data to CSV"""
        writer = csv.writer(csvfile)
        
        if 'team_time_analytics' in data:
            time_data = data['team_time_analytics']
            writer.writerow(['Team Time Analytics Summary'])
            writer.writerow(['Total Learning Time (seconds)'])
            writer.writerow([time_data['total_learning_time']])
            writer.writerow([])
            
            writer.writerow(['Module Time Metrics'])
            writer.writerow([
                'Total Time', 'Average Time', 'Median Time', 'Min Time', 'Max Time'
            ])
            
            for module_time in time_data['module_time_metrics']:
                writer.writerow([
                    module_time['total_time_seconds'],
                    module_time['average_time_seconds'],
                    module_time['median_time_seconds'],
                    module_time['min_time_seconds'],
                    module_time['max_time_seconds']
                ])

    def _write_comprehensive_csv(self, data: Dict[str, Any], csvfile):
        """Write comprehensive analytics data to CSV"""
        writer = csv.writer(csvfile)
        
        # Flatten the comprehensive data into multiple sheets/sections
        writer.writerow(['Comprehensive Analytics Report'])
        writer.writerow(['Generated at:', datetime.utcnow().isoformat()])
        writer.writerow([])
        
        # Team analytics section
        if 'team_analytics' in data and data['team_analytics']:
            team = data['team_analytics']
            writer.writerow(['Team Summary'])
            writer.writerow(['Team Name', 'Learner Count', 'Completion Rate', 'Pass Rate'])
            writer.writerow([
                team['team_name'],
                team['learner_count'],
                round(team['overall_completion_rate'], 3),
                round(team['overall_pass_rate'], 3)
            ])
            writer.writerow([])
        
        # Module analytics section
        if 'module_analytics' in data:
            writer.writerow(['Module Analytics'])
            writer.writerow([
                'Module ID', 'Module Title', 'Total Learners', 'Completed',
                'Completion Rate', 'Total Time', 'Average Time'
            ])
            
            for module in data['module_analytics']:
                completion = module['completion_metrics']
                time_metrics = module['time_metrics']
                writer.writerow([
                    module['module_id'],
                    module['module_title'],
                    completion['total_learners'],
                    completion['completed_learners'],
                    round(completion['completion_rate'], 3),
                    time_metrics['total_time_seconds'],
                    time_metrics['average_time_seconds']
                ])
            writer.writerow([])
        
        # Assessment analytics section
        if 'assessment_analytics' in data:
            writer.writerow(['Assessment Analytics'])
            writer.writerow([
                'Assessment ID', 'Assessment Title', 'Total Attempts', 'Pass Rate',
                'Average Score', 'Average Time'
            ])
            
            for assessment in data['assessment_analytics']:
                performance = assessment['performance_metrics']
                time_metrics = assessment['time_metrics']
                writer.writerow([
                    assessment['assessment_id'],
                    assessment['assessment_title'],
                    performance['total_attempts'],
                    round(performance['pass_rate'], 3),
                    round(performance['average_score'], 2),
                    time_metrics['average_time_seconds']
                ])

    def _export_to_excel(self, data: Dict[str, Any], file_path: Path, config: ReportConfig):
        """
        Export data to Excel format (placeholder - would require openpyxl)
        For now, export as CSV with .xlsx extension
        """
        # This would use openpyxl to create proper Excel files
        # For MVP, we'll create a CSV file with xlsx extension
        csv_path = file_path.with_suffix('.csv')
        self._export_to_csv(data, csv_path, config)
        
        # Rename to xlsx (in production, would create actual Excel file)
        if csv_path.exists():
            csv_path.rename(file_path)

    def get_report_file(self, report_id: str) -> Optional[str]:
        """
        Get the file path for a generated report
        """
        # Search for files with the report_id
        for file_path in self.reports_dir.glob(f"*{report_id}*"):
            return str(file_path)
        return None

    def create_scheduled_report(self, config: ScheduledReportConfig, created_by: str) -> ScheduledReport:
        """
        Create a scheduled report configuration
        """
        report_id = str(uuid.uuid4())
        
        # In a real implementation, this would be stored in the database
        # For now, return a placeholder
        return ScheduledReport(
            id=report_id,
            config=config,
            created_at=datetime.utcnow(),
            created_by=created_by,
            next_run_at=self._calculate_next_run(config.cron_expression)
        )

    def _calculate_next_run(self, cron_expression: str) -> datetime:
        """
        Calculate next run time from cron expression
        This is a simplified implementation - would use croniter in production
        """
        # Placeholder - return next hour
        return datetime.utcnow() + timedelta(hours=1)

    # Private helper methods

    def _get_team_module_analytics(self, team_id: str, date_range: Optional[DateRange]) -> List[ModuleAnalytics]:
        """Get module analytics for all modules in a team"""
        modules = self.db.query(LearningModule).filter(LearningModule.team_id == team_id).all()
        filters = AnalyticsFilter(team_id=team_id, date_range=date_range)
        return [self.get_module_analytics(module.id, filters) for module in modules]

    def _get_team_assessment_analytics(self, team_id: str, date_range: Optional[DateRange]) -> List[AssessmentAnalytics]:
        """Get assessment analytics for all assessments in a team"""
        assessments = self.db.query(Assessment).filter(Assessment.team_id == team_id).all()
        filters = AnalyticsFilter(team_id=team_id, date_range=date_range)
        return [self.get_assessment_analytics(assessment.id, filters) for assessment in assessments]

    def _calculate_overall_completion_rate(self, module_analytics: List[ModuleAnalytics]) -> float:
        """Calculate overall completion rate across modules"""
        if not module_analytics:
            return 0.0
        
        total_learners = sum(m.completion_metrics.total_learners for m in module_analytics)
        completed_learners = sum(m.completion_metrics.completed_learners for m in module_analytics)
        
        return completed_learners / total_learners if total_learners > 0 else 0.0

    def _calculate_overall_pass_rate(self, assessment_analytics: List[AssessmentAnalytics]) -> float:
        """Calculate overall pass rate across assessments"""
        if not assessment_analytics:
            return 0.0
        
        total_attempts = sum(a.performance_metrics.total_attempts for a in assessment_analytics)
        passed_attempts = sum(a.performance_metrics.passed_attempts for a in assessment_analytics)
        
        return passed_attempts / total_attempts if total_attempts > 0 else 0.0

    def _calculate_total_learning_time(self, team_id: str, date_range: Optional[DateRange]) -> int:
        """Calculate total learning time for a team"""
        query = self.db.query(func.sum(LearningSession.total_time_seconds)).join(User).join(TeamMembership).filter(
            TeamMembership.team_id == team_id
        )
        
        if date_range:
            if date_range.start_date:
                query = query.filter(LearningSession.started_at >= date_range.start_date)
            if date_range.end_date:
                query = query.filter(LearningSession.started_at <= date_range.end_date)
        
        result = query.scalar()
        return result or 0

    def _get_module_page_analytics(self, module_id: str, filters: Optional[AnalyticsFilter]) -> List[Dict[str, Any]]:
        """Get page-level analytics for a module"""
        # This would require page version tracking - simplified for now
        return []

    def _get_assessment_question_analytics(self, assessment_id: str, filters: Optional[AnalyticsFilter]) -> List[Dict[str, Any]]:
        """Get question-level analytics for an assessment"""
        # Get questions used in this assessment
        questions = self.db.query(Question).join(AttemptAnswer).join(AssessmentAttempt).filter(
            AssessmentAttempt.assessment_id == assessment_id,
            AssessmentAttempt.status == AttemptStatus.SUBMITTED
        ).distinct().all()

        analytics = []
        for question in questions:
            # Get answers for this question in this assessment
            answers = self.db.query(AttemptAnswer).join(AssessmentAttempt).filter(
                AssessmentAttempt.assessment_id == assessment_id,
                AttemptAnswer.question_id == question.id,
                AssessmentAttempt.status == AttemptStatus.SUBMITTED
            ).all()

            if answers:
                total_attempts = len(answers)
                correct_attempts = len([a for a in answers if a.is_correct])
                
                analytics.append({
                    "question_id": question.id,
                    "question_prompt": question.prompt[:100] + "..." if len(question.prompt) > 100 else question.prompt,
                    "total_attempts": total_attempts,
                    "correct_attempts": correct_attempts,
                    "success_rate": correct_attempts / total_attempts,
                    "difficulty_index": 1 - (correct_attempts / total_attempts)
                })

        return analytics

    def _calculate_score_distribution(self, scores: List[float]) -> Dict[str, int]:
        """Calculate score distribution in ranges"""
        if not scores:
            return {}

        ranges = {
            "0-20": 0, "21-40": 0, "41-60": 0, "61-80": 0, "81-100": 0
        }

        for score in scores:
            if score <= 20:
                ranges["0-20"] += 1
            elif score <= 40:
                ranges["21-40"] += 1
            elif score <= 60:
                ranges["41-60"] += 1
            elif score <= 80:
                ranges["61-80"] += 1
            else:
                ranges["81-100"] += 1

        return ranges

    def _calculate_discrimination_index(self, question_id: str, answers: List[AttemptAnswer]) -> float:
        """Calculate discrimination index for a question (simplified)"""
        # This is a simplified version - would need more sophisticated analysis
        # for proper discrimination index calculation
        if len(answers) < 10:
            return 0.0

        # Sort by attempt scores (would need to join with attempt data)
        # For now, return a placeholder
        return 0.5

    def _generate_completion_report(self, filters: AnalyticsFilter) -> Dict[str, Any]:
        """Generate completion-focused report"""
        if filters.team_id:
            team_analytics = self.get_team_analytics(filters.team_id, filters.date_range)
            return {
                "team_completion": team_analytics.model_dump(),
                "module_completions": [m.completion_metrics.model_dump() for m in team_analytics.module_analytics]
            }
        return {}

    def _generate_performance_report(self, filters: AnalyticsFilter) -> Dict[str, Any]:
        """Generate performance-focused report"""
        if filters.team_id:
            team_analytics = self.get_team_analytics(filters.team_id, filters.date_range)
            return {
                "team_performance": {
                    "overall_pass_rate": team_analytics.overall_pass_rate,
                    "assessment_performance": [a.performance_metrics.model_dump() for a in team_analytics.assessment_analytics]
                }
            }
        return {}

    def _generate_time_report(self, filters: AnalyticsFilter) -> Dict[str, Any]:
        """Generate time analytics report"""
        if filters.team_id:
            team_analytics = self.get_team_analytics(filters.team_id, filters.date_range)
            return {
                "team_time_analytics": {
                    "total_learning_time": team_analytics.total_learning_time_seconds,
                    "module_time_metrics": [m.time_metrics.model_dump() for m in team_analytics.module_analytics],
                    "assessment_time_metrics": [a.time_metrics.model_dump() for a in team_analytics.assessment_analytics]
                }
            }
        return {}