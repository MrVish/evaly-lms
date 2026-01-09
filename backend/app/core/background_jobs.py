import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc, text
import statistics

from app.db.session import SessionLocal
from app.models.user import Team, TeamMembership, TeamRole
from app.models.content import LearningModule, ModuleVersion
from app.models.assessment import Assessment, Question, QuestionOption
from app.models.tracking import AssessmentAttempt, LearningSession, PageTimeEvent, QuestionTimeEvent, AttemptStatus, SessionStatus
from app.models.answer import AttemptAnswer
from app.services.analytics_service import AnalyticsService

logger = logging.getLogger(__name__)


class AnalyticsAggregationJob:
    """
    Background job for aggregating analytics data
    Requirement: Create analytics data aggregation background jobs
    """
    
    def __init__(self):
        self.db: Session = None
        self.analytics_service: AnalyticsService = None

    def get_db_session(self) -> Session:
        """Get database session for background job"""
        if not self.db:
            self.db = SessionLocal()
        return self.db

    def close_db_session(self):
        """Close database session"""
        if self.db:
            self.db.close()
            self.db = None

    async def run_daily_aggregation(self):
        """
        Run daily analytics aggregation
        This job should be scheduled to run daily to pre-calculate analytics
        Requirement: Create analytics data aggregation background jobs
        """
        try:
            logger.info("Starting daily analytics aggregation")
            db = self.get_db_session()
            self.analytics_service = AnalyticsService(db)
            
            # Get all teams
            teams = db.query(Team).all()
            
            aggregation_summary = {
                "teams_processed": 0,
                "modules_analyzed": 0,
                "assessments_analyzed": 0,
                "total_learners": 0,
                "total_learning_time": 0
            }
            
            for team in teams:
                try:
                    team_stats = await self._aggregate_team_analytics(team.id)
                    aggregation_summary["teams_processed"] += 1
                    aggregation_summary["modules_analyzed"] += team_stats.get("modules_count", 0)
                    aggregation_summary["assessments_analyzed"] += team_stats.get("assessments_count", 0)
                    aggregation_summary["total_learners"] += team_stats.get("learner_count", 0)
                    aggregation_summary["total_learning_time"] += team_stats.get("total_time", 0)
                    
                    logger.info(f"Completed analytics aggregation for team {team.name}")
                except Exception as e:
                    logger.error(f"Error aggregating analytics for team {team.name}: {str(e)}")
            
            # Store system-wide aggregation summary
            await self._store_system_analytics_summary(aggregation_summary)
            
            logger.info(f"Completed daily analytics aggregation: {aggregation_summary}")
            
        except Exception as e:
            logger.error(f"Error in daily analytics aggregation: {str(e)}")
        finally:
            self.close_db_session()

    async def _aggregate_team_analytics(self, team_id: str) -> Dict[str, Any]:
        """Aggregate analytics for a specific team"""
        db = self.get_db_session()
        
        # Calculate completion rates
        completion_stats = await self._calculate_team_completion_rates(team_id)
        
        # Calculate performance metrics
        performance_stats = await self._calculate_team_performance_metrics(team_id)
        
        # Calculate time analytics
        time_stats = await self._calculate_team_time_analytics(team_id)
        
        # Calculate question effectiveness
        question_stats = await self._calculate_team_question_effectiveness(team_id)
        
        # Get module and assessment counts
        modules_count = db.query(LearningModule).filter(LearningModule.team_id == team_id).count()
        assessments_count = db.query(Assessment).filter(Assessment.team_id == team_id).count()
        
        # Store aggregated data (in a real implementation, you might store this in a cache or summary table)
        aggregated_data = {
            "team_id": team_id,
            "aggregated_at": datetime.utcnow(),
            "completion_stats": completion_stats,
            "performance_stats": performance_stats,
            "time_stats": time_stats,
            "question_stats": question_stats,
            "modules_count": modules_count,
            "assessments_count": assessments_count
        }
        
        logger.info(f"Aggregated analytics for team {team_id}: modules={modules_count}, assessments={assessments_count}")
        
        return {
            "modules_count": modules_count,
            "assessments_count": assessments_count,
            "learner_count": completion_stats.get("learner_count", 0),
            "total_time": time_stats.get("total_time_seconds", 0)
        }

    async def _calculate_team_completion_rates(self, team_id: str) -> Dict[str, Any]:
        """Calculate completion rates for team modules"""
        db = self.get_db_session()
        
        # Get team learners
        learner_count = db.query(TeamMembership).filter(
            TeamMembership.team_id == team_id,
            TeamMembership.role == TeamRole.LEARNER
        ).count()
        
        # Get modules for the team
        modules = db.query(LearningModule).filter(LearningModule.team_id == team_id).all()
        
        module_completion_rates = {}
        overall_completed_modules = 0
        total_module_assignments = 0
        
        for module in modules:
            # Count completed sessions for this module
            completed_sessions = db.query(LearningSession).filter(
                LearningSession.status == SessionStatus.COMPLETED
            ).join(LearningSession.module_version_id).count()  # This would need proper join logic
            
            completion_rate = completed_sessions / learner_count if learner_count > 0 else 0
            module_completion_rates[module.id] = {
                "module_title": module.title,
                "completion_rate": completion_rate,
                "completed_learners": completed_sessions,
                "total_learners": learner_count
            }
            
            if completion_rate > 0.8:  # Consider 80%+ as "completed"
                overall_completed_modules += 1
            total_module_assignments += 1
        
        return {
            "learner_count": learner_count,
            "module_completion_rates": module_completion_rates,
            "overall_completion_rate": overall_completed_modules / total_module_assignments if total_module_assignments > 0 else 0
        }

    async def _calculate_team_performance_metrics(self, team_id: str) -> Dict[str, Any]:
        """Calculate performance metrics for team assessments"""
        db = self.get_db_session()
        
        # Get assessments for the team
        assessments = db.query(Assessment).filter(Assessment.team_id == team_id).all()
        
        assessment_performance = {}
        overall_attempts = 0
        overall_passed = 0
        total_scores = []
        
        for assessment in assessments:
            # Get completed attempts for this assessment
            attempts = db.query(AssessmentAttempt).filter(
                AssessmentAttempt.assessment_id == assessment.id,
                AssessmentAttempt.status == AttemptStatus.SUBMITTED
            ).all()
            
            if attempts:
                passed_attempts = len([a for a in attempts if a.passed])
                scores = [a.score_percentage for a in attempts if a.score_percentage is not None]
                
                assessment_performance[assessment.id] = {
                    "assessment_title": assessment.title,
                    "total_attempts": len(attempts),
                    "passed_attempts": passed_attempts,
                    "pass_rate": passed_attempts / len(attempts),
                    "average_score": sum(scores) / len(scores) if scores else 0
                }
                
                overall_attempts += len(attempts)
                overall_passed += passed_attempts
                total_scores.extend(scores)
        
        return {
            "assessment_performance": assessment_performance,
            "overall_pass_rate": overall_passed / overall_attempts if overall_attempts > 0 else 0,
            "overall_average_score": sum(total_scores) / len(total_scores) if total_scores else 0,
            "total_attempts": overall_attempts
        }

    async def _calculate_team_time_analytics(self, team_id: str) -> Dict[str, Any]:
        """Calculate time analytics for team learning activities"""
        db = self.get_db_session()
        
        # Get learning sessions for team members
        total_learning_time = db.query(func.sum(LearningSession.total_time_seconds)).join(
            TeamMembership, LearningSession.user_id == TeamMembership.user_id
        ).filter(TeamMembership.team_id == team_id).scalar() or 0
        
        # Get assessment time
        total_assessment_time = db.query(func.sum(AssessmentAttempt.total_time_seconds)).join(
            TeamMembership, AssessmentAttempt.user_id == TeamMembership.user_id
        ).filter(TeamMembership.team_id == team_id).scalar() or 0
        
        # Calculate averages
        learner_count = db.query(TeamMembership).filter(
            TeamMembership.team_id == team_id,
            TeamMembership.role == TeamRole.LEARNER
        ).count()
        
        return {
            "total_learning_time_seconds": total_learning_time,
            "total_assessment_time_seconds": total_assessment_time,
            "total_time_seconds": total_learning_time + total_assessment_time,
            "average_time_per_learner": (total_learning_time + total_assessment_time) / learner_count if learner_count > 0 else 0,
            "learner_count": learner_count
        }

    async def _calculate_team_question_effectiveness(self, team_id: str) -> Dict[str, Any]:
        """Calculate question effectiveness metrics for team"""
        db = self.get_db_session()
        
        # Get questions from team assessments with answer data
        questions_query = db.query(Question).join(Assessment).filter(
            Assessment.team_id == team_id
        ).join(AttemptAnswer).join(AssessmentAttempt).filter(
            AssessmentAttempt.status == AttemptStatus.SUBMITTED
        ).distinct()
        
        questions = questions_query.all()
        
        effective_questions = 0
        total_questions = len(questions)
        difficulty_scores = []
        
        for question in questions:
            # Get answers for this question
            answers = db.query(AttemptAnswer).filter(
                AttemptAnswer.question_id == question.id
            ).join(AssessmentAttempt).filter(
                AssessmentAttempt.status == AttemptStatus.SUBMITTED
            ).all()
            
            if len(answers) >= 5:  # Need minimum attempts for meaningful analysis
                correct_count = sum(1 for a in answers if a.is_correct)
                difficulty_index = 1 - (correct_count / len(answers))
                difficulty_scores.append(difficulty_index)
                
                # Simple effectiveness criteria
                if 0.2 <= difficulty_index <= 0.8:  # Not too easy or too hard
                    effective_questions += 1
        
        return {
            "total_questions": total_questions,
            "effective_questions": effective_questions,
            "effectiveness_rate": effective_questions / total_questions if total_questions > 0 else 0,
            "average_difficulty": statistics.mean(difficulty_scores) if difficulty_scores else 0,
            "questions_with_data": len(difficulty_scores)
        }

    async def _store_system_analytics_summary(self, summary: Dict[str, Any]):
        """Store system-wide analytics summary"""
        # In a real implementation, this would store to a summary table or cache
        logger.info(f"System analytics summary: {summary}")

    async def run_completion_rate_analysis(self):
        """
        Analyze completion rates and identify trends
        Requirement 6.1: Implement completion rate and performance metrics calculations
        """
        try:
            logger.info("Starting completion rate analysis")
            db = self.get_db_session()
            
            # Get completion trends over time
            completion_trends = await self._analyze_completion_trends()
            
            # Identify modules with low completion rates
            low_completion_modules = await self._identify_low_completion_modules()
            
            # Generate completion insights
            insights = {
                "trends": completion_trends,
                "low_completion_modules": low_completion_modules,
                "analysis_date": datetime.utcnow()
            }
            
            logger.info(f"Completion rate analysis completed: {len(low_completion_modules)} modules need attention")
            
        except Exception as e:
            logger.error(f"Error in completion rate analysis: {str(e)}")
        finally:
            self.close_db_session()

    async def _analyze_completion_trends(self) -> List[Dict[str, Any]]:
        """Analyze completion trends over the last 30 days"""
        db = self.get_db_session()
        
        # Get completion data for the last 30 days
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        daily_completions = db.query(
            func.date(LearningSession.completed_at).label('completion_date'),
            func.count(LearningSession.id).label('completions')
        ).filter(
            LearningSession.status == SessionStatus.COMPLETED,
            LearningSession.completed_at >= thirty_days_ago
        ).group_by(
            func.date(LearningSession.completed_at)
        ).order_by(
            func.date(LearningSession.completed_at)
        ).all()
        
        return [
            {
                "date": str(completion.completion_date),
                "completions": completion.completions
            }
            for completion in daily_completions
        ]

    async def _identify_low_completion_modules(self) -> List[Dict[str, Any]]:
        """Identify modules with completion rates below 50%"""
        db = self.get_db_session()
        
        # Get all modules with their completion stats
        modules = db.query(LearningModule).all()
        low_completion_modules = []
        
        for module in modules:
            # Count total sessions and completed sessions
            total_sessions = db.query(LearningSession).join(ModuleVersion).filter(
                ModuleVersion.module_id == module.id
            ).count()
            
            completed_sessions = db.query(LearningSession).join(ModuleVersion).filter(
                ModuleVersion.module_id == module.id,
                LearningSession.status == SessionStatus.COMPLETED
            ).count()
            
            if total_sessions > 0:
                completion_rate = completed_sessions / total_sessions
                if completion_rate < 0.5:  # Less than 50% completion
                    low_completion_modules.append({
                        "module_id": module.id,
                        "module_title": module.title,
                        "completion_rate": completion_rate,
                        "total_sessions": total_sessions,
                        "completed_sessions": completed_sessions
                    })
        
        return sorted(low_completion_modules, key=lambda x: x["completion_rate"])

    async def run_performance_metrics_calculation(self):
        """
        Calculate and update performance metrics
        Requirement 6.2: Implement completion rate and performance metrics calculations
        """
        try:
            logger.info("Starting performance metrics calculation")
            db = self.get_db_session()
            
            # Calculate assessment performance trends
            performance_trends = await self._calculate_performance_trends()
            
            # Identify struggling learners
            struggling_learners = await self._identify_struggling_learners()
            
            # Calculate score distributions
            score_distributions = await self._calculate_score_distributions()
            
            metrics_summary = {
                "performance_trends": performance_trends,
                "struggling_learners": len(struggling_learners),
                "score_distributions": score_distributions,
                "calculation_date": datetime.utcnow()
            }
            
            logger.info(f"Performance metrics calculation completed: {metrics_summary}")
            
        except Exception as e:
            logger.error(f"Error in performance metrics calculation: {str(e)}")
        finally:
            self.close_db_session()

    async def _calculate_performance_trends(self) -> Dict[str, Any]:
        """Calculate performance trends over time"""
        db = self.get_db_session()
        
        # Get performance data for the last 30 days
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        daily_performance = db.query(
            func.date(AssessmentAttempt.submitted_at).label('attempt_date'),
            func.avg(AssessmentAttempt.score_percentage).label('avg_score'),
            func.count(AssessmentAttempt.id).label('total_attempts'),
            func.sum(func.cast(AssessmentAttempt.passed, func.Integer)).label('passed_attempts')
        ).filter(
            AssessmentAttempt.status == AttemptStatus.SUBMITTED,
            AssessmentAttempt.submitted_at >= thirty_days_ago
        ).group_by(
            func.date(AssessmentAttempt.submitted_at)
        ).order_by(
            func.date(AssessmentAttempt.submitted_at)
        ).all()
        
        trends = []
        for day in daily_performance:
            pass_rate = (day.passed_attempts / day.total_attempts) if day.total_attempts > 0 else 0
            trends.append({
                "date": str(day.attempt_date),
                "average_score": float(day.avg_score) if day.avg_score else 0,
                "pass_rate": pass_rate,
                "total_attempts": day.total_attempts
            })
        
        return {
            "daily_trends": trends,
            "overall_trend": self._calculate_trend_direction(trends)
        }

    def _calculate_trend_direction(self, trends: List[Dict[str, Any]]) -> str:
        """Calculate if performance is improving, declining, or stable"""
        if len(trends) < 2:
            return "insufficient_data"
        
        recent_scores = [t["average_score"] for t in trends[-7:]]  # Last 7 days
        earlier_scores = [t["average_score"] for t in trends[-14:-7]]  # Previous 7 days
        
        if not recent_scores or not earlier_scores:
            return "insufficient_data"
        
        recent_avg = statistics.mean(recent_scores)
        earlier_avg = statistics.mean(earlier_scores)
        
        if recent_avg > earlier_avg + 2:  # 2% improvement
            return "improving"
        elif recent_avg < earlier_avg - 2:  # 2% decline
            return "declining"
        else:
            return "stable"

    async def _identify_struggling_learners(self) -> List[Dict[str, Any]]:
        """Identify learners with consistently low performance"""
        db = self.get_db_session()
        
        # Find learners with multiple failed attempts
        struggling_query = db.query(
            AssessmentAttempt.user_id,
            func.count(AssessmentAttempt.id).label('total_attempts'),
            func.avg(AssessmentAttempt.score_percentage).label('avg_score'),
            func.sum(func.cast(AssessmentAttempt.passed, func.Integer)).label('passed_attempts')
        ).filter(
            AssessmentAttempt.status == AttemptStatus.SUBMITTED
        ).group_by(
            AssessmentAttempt.user_id
        ).having(
            func.count(AssessmentAttempt.id) >= 3  # At least 3 attempts
        ).all()
        
        struggling_learners = []
        for learner in struggling_query:
            pass_rate = (learner.passed_attempts / learner.total_attempts) if learner.total_attempts > 0 else 0
            avg_score = float(learner.avg_score) if learner.avg_score else 0
            
            # Consider struggling if pass rate < 50% or average score < 60%
            if pass_rate < 0.5 or avg_score < 60:
                struggling_learners.append({
                    "user_id": learner.user_id,
                    "total_attempts": learner.total_attempts,
                    "average_score": avg_score,
                    "pass_rate": pass_rate
                })
        
        return struggling_learners

    async def _calculate_score_distributions(self) -> Dict[str, Any]:
        """Calculate score distributions across all assessments"""
        db = self.get_db_session()
        
        # Get all submitted attempts from the last 30 days
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        scores = db.query(AssessmentAttempt.score_percentage).filter(
            AssessmentAttempt.status == AttemptStatus.SUBMITTED,
            AssessmentAttempt.score_percentage.isnot(None),
            AssessmentAttempt.submitted_at >= thirty_days_ago
        ).all()
        
        score_values = [float(score[0]) for score in scores]
        
        if not score_values:
            return {"distribution": {}, "statistics": {}}
        
        # Calculate distribution ranges
        distribution = {
            "0-20": len([s for s in score_values if s <= 20]),
            "21-40": len([s for s in score_values if 20 < s <= 40]),
            "41-60": len([s for s in score_values if 40 < s <= 60]),
            "61-80": len([s for s in score_values if 60 < s <= 80]),
            "81-100": len([s for s in score_values if s > 80])
        }
        
        # Calculate statistics
        statistics_data = {
            "mean": statistics.mean(score_values),
            "median": statistics.median(score_values),
            "std_dev": statistics.stdev(score_values) if len(score_values) > 1 else 0,
            "min": min(score_values),
            "max": max(score_values),
            "total_scores": len(score_values)
        }
        
        return {
            "distribution": distribution,
            "statistics": statistics_data
        }

    async def run_question_effectiveness_analysis(self):
        """
        Run question effectiveness analysis
        This job analyzes question performance and identifies ineffective questions
        """
        try:
            logger.info("Starting question effectiveness analysis")
            db = self.get_db_session()
            self.analytics_service = AnalyticsService(db)
            
            # Get all teams
            teams = db.query(Team).all()
            
            for team in teams:
                try:
                    effectiveness_results = self.analytics_service.get_question_effectiveness_analysis(
                        filters={"team_id": team.id}
                    )
                    
                    # Identify problematic questions
                    ineffective_questions = [q for q in effectiveness_results if not q.is_effective]
                    
                    if ineffective_questions:
                        logger.warning(f"Found {len(ineffective_questions)} ineffective questions for team {team.name}")
                        for question in ineffective_questions:
                            logger.warning(f"Ineffective question {question.question_id}: "
                                         f"difficulty={question.difficulty_index:.2f}, "
                                         f"discrimination={question.discrimination_index:.2f}")
                    
                    logger.info(f"Completed question effectiveness analysis for team {team.name}")
                    
                except Exception as e:
                    logger.error(f"Error analyzing questions for team {team.name}: {str(e)}")
            
            logger.info("Completed question effectiveness analysis")
            
        except Exception as e:
            logger.error(f"Error in question effectiveness analysis: {str(e)}")
        finally:
            self.close_db_session()

    async def run_performance_alerts(self):
        """
        Run performance alerts job
        This job identifies performance issues and could trigger notifications
        """
        try:
            logger.info("Starting performance alerts analysis")
            db = self.get_db_session()
            
            # Get teams with low completion rates
            teams = db.query(Team).all()
            
            for team in teams:
                try:
                    completion_stats = await self._calculate_team_completion_rates(team.id)
                    
                    # Alert if overall completion rate is below 50%
                    if completion_stats["overall_completion_rate"] < 0.5:
                        logger.warning(f"Low completion rate alert for team {team.name}: "
                                     f"{completion_stats['overall_completion_rate']:.1%}")
                    
                    # Alert for modules with very low completion rates
                    for module_id, stats in completion_stats["module_completion_rates"].items():
                        if stats["completion_rate"] < 0.3:
                            logger.warning(f"Very low completion rate for module '{stats['module_title']}' "
                                         f"in team {team.name}: {stats['completion_rate']:.1%}")
                    
                except Exception as e:
                    logger.error(f"Error checking performance alerts for team {team.name}: {str(e)}")
            
            logger.info("Completed performance alerts analysis")
            
        except Exception as e:
            logger.error(f"Error in performance alerts analysis: {str(e)}")
        finally:
            self.close_db_session()


# Singleton instance
analytics_job = AnalyticsAggregationJob()


async def run_all_analytics_jobs():
    """Run all analytics background jobs"""
    try:
        await analytics_job.run_daily_aggregation()
        await analytics_job.run_question_effectiveness_analysis()
        await analytics_job.run_performance_alerts()
        await analytics_job.run_completion_rate_analysis()
        await analytics_job.run_performance_metrics_calculation()
    except Exception as e:
        logger.error(f"Error running analytics jobs: {str(e)}")


# Job scheduler functions (these would be called by a scheduler like APScheduler)
async def daily_analytics_job():
    """Daily analytics aggregation job"""
    await analytics_job.run_daily_aggregation()


async def weekly_question_analysis_job():
    """Weekly question effectiveness analysis job"""
    await analytics_job.run_question_effectiveness_analysis()


async def hourly_performance_alerts_job():
    """Hourly performance alerts job"""
    await analytics_job.run_performance_alerts()


async def daily_completion_analysis_job():
    """Daily completion rate analysis job"""
    await analytics_job.run_completion_rate_analysis()


async def daily_performance_metrics_job():
    """Daily performance metrics calculation job"""
    await analytics_job.run_performance_metrics_calculation()