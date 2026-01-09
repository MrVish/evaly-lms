from fastapi import APIRouter
from app.api.api_v1.endpoints import users, teams, content, assessments, auth, attempts, time_tracking, learner, audit, analytics, admin, progress, health, enrollment, learner_sessions

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(teams.router, prefix="/teams", tags=["teams"])
api_router.include_router(content.router, prefix="/content", tags=["content"])
api_router.include_router(assessments.router, prefix="/assessments", tags=["assessments"])
api_router.include_router(attempts.router, prefix="/attempts", tags=["attempts"])
api_router.include_router(time_tracking.router, prefix="/time-tracking", tags=["time-tracking"])
api_router.include_router(learner.router, prefix="/learner", tags=["learner"])
api_router.include_router(learner_sessions.router, prefix="/learner", tags=["learner-sessions"])
api_router.include_router(enrollment.router, prefix="/enrollment", tags=["enrollment"])
api_router.include_router(audit.router, prefix="/audit", tags=["audit"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(progress.router, prefix="/progress", tags=["progress"])
api_router.include_router(health.router, prefix="/health", tags=["health"])