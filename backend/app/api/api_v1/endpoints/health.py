"""
Health monitoring endpoints for system status and alerting.
"""

from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from app.core.health_monitor import health_monitor
from app.core.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/status")
async def get_health_status() -> Dict[str, Any]:
    """
    Get comprehensive system health status.
    Public endpoint for load balancers and monitoring systems.
    """
    return await health_monitor.get_comprehensive_health_status()


@router.get("/detailed")
async def get_detailed_health_status(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get detailed health status with system metrics.
    Requires authentication for security.
    """
    # Only allow platform admins to access detailed health info
    # TODO: Add proper role checking when RBAC is fully implemented
    
    health_status = await health_monitor.get_comprehensive_health_status()
    
    # Add additional detailed information
    health_status["detailed_metrics"] = {
        "queued_requests_count": health_monitor.get_queued_requests_count() if hasattr(health_monitor, 'get_queued_requests_count') else 0,
        "recent_alerts": []  # TODO: Implement alert history
    }
    
    return health_status


@router.post("/check/{check_name}")
async def run_specific_health_check(
    check_name: str,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Run a specific health check on demand.
    Useful for debugging and manual monitoring.
    """
    check_result = await health_monitor.run_health_check(check_name)
    
    return {
        "check_name": check_name,
        "result": {
            "name": check_result.name,
            "status": check_result.status.value,
            "message": check_result.message,
            "duration_ms": check_result.duration_ms,
            "timestamp": check_result.timestamp.isoformat(),
            "details": check_result.details
        }
    }


@router.get("/metrics")
async def get_system_metrics(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get current system performance metrics.
    """
    metrics = health_monitor.collect_system_metrics()
    
    return {
        "metrics": [
            {
                "name": metric.name,
                "value": metric.value,
                "unit": metric.unit,
                "status": metric.status.value,
                "threshold_warning": metric.threshold_warning,
                "threshold_critical": metric.threshold_critical,
                "timestamp": metric.timestamp.isoformat()
            }
            for metric in metrics
        ]
    }


@router.post("/alerts/check")
async def check_and_send_alerts(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Manually trigger alert checking and sending.
    Useful for testing alert systems.
    """
    alerts_sent = await health_monitor.check_and_alert()
    
    return {
        "alerts_checked": True,
        "alerts_sent": alerts_sent,
        "timestamp": health_monitor.collect_system_metrics()[0].timestamp.isoformat() if health_monitor.collect_system_metrics() else None
    }