"""
System health monitoring and alerting service.
Implements system health monitoring requirements.
"""

import asyncio
import logging
import psutil
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)


class HealthStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


@dataclass
class HealthMetric:
    name: str
    value: float
    unit: str
    status: HealthStatus
    threshold_warning: Optional[float] = None
    threshold_critical: Optional[float] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


@dataclass
class HealthCheck:
    name: str
    status: HealthStatus
    message: str
    duration_ms: float
    timestamp: datetime = None
    details: Optional[Dict[str, Any]] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


class HealthMonitor:
    """
    Comprehensive health monitoring system for the LMS.
    """
    
    def __init__(self):
        self.health_checks: Dict[str, Callable] = {}
        self.metrics_history: List[HealthMetric] = []
        self.alerts_sent: Dict[str, datetime] = {}
        self.alert_cooldown = timedelta(minutes=15)  # Prevent alert spam
    
    def register_health_check(self, name: str, check_func: Callable):
        """Register a health check function"""
        self.health_checks[name] = check_func
    
    async def run_health_check(self, name: str) -> HealthCheck:
        """Run a specific health check"""
        if name not in self.health_checks:
            return HealthCheck(
                name=name,
                status=HealthStatus.UNHEALTHY,
                message=f"Health check '{name}' not found",
                duration_ms=0
            )
        
        start_time = time.time()
        try:
            check_func = self.health_checks[name]
            result = await check_func() if asyncio.iscoroutinefunction(check_func) else check_func()
            duration_ms = (time.time() - start_time) * 1000
            
            if isinstance(result, HealthCheck):
                result.duration_ms = duration_ms
                return result
            elif isinstance(result, dict):
                return HealthCheck(
                    name=name,
                    status=HealthStatus(result.get('status', 'healthy')),
                    message=result.get('message', 'OK'),
                    duration_ms=duration_ms,
                    details=result.get('details')
                )
            else:
                return HealthCheck(
                    name=name,
                    status=HealthStatus.HEALTHY,
                    message="OK",
                    duration_ms=duration_ms
                )
        
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(f"Health check '{name}' failed: {str(e)}")
            return HealthCheck(
                name=name,
                status=HealthStatus.UNHEALTHY,
                message=f"Check failed: {str(e)}",
                duration_ms=duration_ms
            )
    
    async def run_all_health_checks(self) -> Dict[str, HealthCheck]:
        """Run all registered health checks"""
        results = {}
        
        for name in self.health_checks:
            results[name] = await self.run_health_check(name)
        
        return results
    
    def collect_system_metrics(self) -> List[HealthMetric]:
        """Collect system performance metrics"""
        metrics = []
        
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_status = HealthStatus.HEALTHY
            if cpu_percent > 90:
                cpu_status = HealthStatus.UNHEALTHY
            elif cpu_percent > 70:
                cpu_status = HealthStatus.DEGRADED
            
            metrics.append(HealthMetric(
                name="cpu_usage",
                value=cpu_percent,
                unit="percent",
                status=cpu_status,
                threshold_warning=70.0,
                threshold_critical=90.0
            ))
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_status = HealthStatus.HEALTHY
            if memory.percent > 90:
                memory_status = HealthStatus.UNHEALTHY
            elif memory.percent > 80:
                memory_status = HealthStatus.DEGRADED
            
            metrics.append(HealthMetric(
                name="memory_usage",
                value=memory.percent,
                unit="percent",
                status=memory_status,
                threshold_warning=80.0,
                threshold_critical=90.0
            ))
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_percent = (disk.used / disk.total) * 100
            disk_status = HealthStatus.HEALTHY
            if disk_percent > 95:
                disk_status = HealthStatus.UNHEALTHY
            elif disk_percent > 85:
                disk_status = HealthStatus.DEGRADED
            
            metrics.append(HealthMetric(
                name="disk_usage",
                value=disk_percent,
                unit="percent",
                status=disk_status,
                threshold_warning=85.0,
                threshold_critical=95.0
            ))
            
            # Network connections
            connections = len(psutil.net_connections())
            metrics.append(HealthMetric(
                name="network_connections",
                value=connections,
                unit="count",
                status=HealthStatus.HEALTHY
            ))
            
        except Exception as e:
            logger.error(f"Error collecting system metrics: {str(e)}")
        
        # Store metrics history (keep last 1000 entries)
        self.metrics_history.extend(metrics)
        if len(self.metrics_history) > 1000:
            self.metrics_history = self.metrics_history[-1000:]
        
        return metrics
    
    async def get_comprehensive_health_status(self) -> Dict[str, Any]:
        """Get comprehensive health status including checks and metrics"""
        
        # Run health checks
        health_checks = await self.run_all_health_checks()
        
        # Collect system metrics
        system_metrics = self.collect_system_metrics()
        
        # Determine overall status
        overall_status = HealthStatus.HEALTHY
        
        # Check health check results
        for check in health_checks.values():
            if check.status == HealthStatus.UNHEALTHY:
                overall_status = HealthStatus.UNHEALTHY
                break
            elif check.status == HealthStatus.DEGRADED and overall_status == HealthStatus.HEALTHY:
                overall_status = HealthStatus.DEGRADED
        
        # Check system metrics
        for metric in system_metrics:
            if metric.status == HealthStatus.UNHEALTHY:
                overall_status = HealthStatus.UNHEALTHY
                break
            elif metric.status == HealthStatus.DEGRADED and overall_status == HealthStatus.HEALTHY:
                overall_status = HealthStatus.DEGRADED
        
        return {
            "overall_status": overall_status.value,
            "timestamp": datetime.utcnow().isoformat(),
            "health_checks": {name: asdict(check) for name, check in health_checks.items()},
            "system_metrics": [asdict(metric) for metric in system_metrics],
            "uptime_seconds": time.time() - psutil.boot_time()
        }
    
    async def check_and_alert(self) -> List[str]:
        """Check system health and send alerts if necessary"""
        alerts_sent = []
        
        try:
            health_status = await self.get_comprehensive_health_status()
            
            # Check for alerting conditions
            if health_status["overall_status"] == HealthStatus.UNHEALTHY.value:
                alert_key = "system_unhealthy"
                if self._should_send_alert(alert_key):
                    await self._send_alert(
                        "System Unhealthy",
                        "LMS system is in unhealthy state",
                        health_status
                    )
                    alerts_sent.append(alert_key)
            
            # Check individual metrics for alerts
            for metric_data in health_status["system_metrics"]:
                if metric_data["status"] == HealthStatus.UNHEALTHY.value:
                    alert_key = f"metric_{metric_data['name']}_critical"
                    if self._should_send_alert(alert_key):
                        await self._send_alert(
                            f"Critical: {metric_data['name']}",
                            f"{metric_data['name']} is at critical level: {metric_data['value']}{metric_data['unit']}",
                            metric_data
                        )
                        alerts_sent.append(alert_key)
        
        except Exception as e:
            logger.error(f"Error in health check and alerting: {str(e)}")
        
        return alerts_sent
    
    def _should_send_alert(self, alert_key: str) -> bool:
        """Check if enough time has passed since last alert"""
        last_sent = self.alerts_sent.get(alert_key)
        if last_sent is None:
            return True
        
        return datetime.utcnow() - last_sent > self.alert_cooldown
    
    async def _send_alert(self, title: str, message: str, details: Dict[str, Any]):
        """Send alert (implement actual alerting mechanism here)"""
        
        # Log the alert
        logger.critical(
            f"ALERT: {title} - {message}",
            extra={
                "alert_title": title,
                "alert_message": message,
                "alert_details": details
            }
        )
        
        # Mark alert as sent
        alert_key = title.lower().replace(" ", "_")
        self.alerts_sent[alert_key] = datetime.utcnow()
        
        # TODO: Implement actual alerting mechanisms:
        # - Email notifications
        # - Slack/Teams webhooks
        # - SMS alerts
        # - PagerDuty integration
        # - Custom webhook endpoints


# Global health monitor instance
health_monitor = HealthMonitor()


# Default health checks
async def database_health_check() -> HealthCheck:
    """Check database connectivity and performance"""
    from app.db.session import SessionLocal
    
    start_time = time.time()
    try:
        db = SessionLocal()
        try:
            # Simple query to test connectivity
            result = db.execute("SELECT 1").fetchone()
            if result and result[0] == 1:
                duration_ms = (time.time() - start_time) * 1000
                
                # Check query performance
                status = HealthStatus.HEALTHY
                if duration_ms > 1000:  # > 1 second is concerning
                    status = HealthStatus.DEGRADED
                elif duration_ms > 5000:  # > 5 seconds is critical
                    status = HealthStatus.UNHEALTHY
                
                return HealthCheck(
                    name="database",
                    status=status,
                    message=f"Database responsive in {duration_ms:.2f}ms",
                    duration_ms=duration_ms
                )
            else:
                return HealthCheck(
                    name="database",
                    status=HealthStatus.UNHEALTHY,
                    message="Database query returned unexpected result",
                    duration_ms=(time.time() - start_time) * 1000
                )
        finally:
            db.close()
    
    except Exception as e:
        return HealthCheck(
            name="database",
            status=HealthStatus.UNHEALTHY,
            message=f"Database connection failed: {str(e)}",
            duration_ms=(time.time() - start_time) * 1000
        )


def application_health_check() -> HealthCheck:
    """Check application-specific health indicators"""
    
    # Check if critical services are available
    try:
        # This is a placeholder - add actual application health checks
        # Examples:
        # - Check if background jobs are running
        # - Verify critical configuration is loaded
        # - Test external service dependencies
        
        return HealthCheck(
            name="application",
            status=HealthStatus.HEALTHY,
            message="Application services are operational",
            duration_ms=0
        )
    
    except Exception as e:
        return HealthCheck(
            name="application",
            status=HealthStatus.UNHEALTHY,
            message=f"Application health check failed: {str(e)}",
            duration_ms=0
        )


# Register default health checks
health_monitor.register_health_check("database", database_health_check)
health_monitor.register_health_check("application", application_health_check)