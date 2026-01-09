"""
Simple test to verify error handling and resilience features are working.
"""

import asyncio
import pytest
from app.core.error_handlers import (
    LMSException,
    TimeTrackingError,
    ResourceNotFoundError,
    create_error_response
)
from app.core.retry_utils import (
    RetryConfig,
    retry_async,
    TIME_TRACKING_RETRY_CONFIG
)
from app.core.health_monitor import health_monitor


def test_error_response_creation():
    """Test error response formatting"""
    response = create_error_response(
        error_code="TEST_ERROR",
        message="This is a test error",
        status_code=400,
        details={"field": "test_field"}
    )
    
    assert response.status_code == 400
    content = response.body.decode()
    assert "TEST_ERROR" in content
    assert "This is a test error" in content


def test_custom_exceptions():
    """Test custom exception classes"""
    # Test TimeTrackingError
    error = TimeTrackingError("Time tracking failed", details={"session_id": "123"})
    assert error.error_code == "TIME_TRACKING_ERROR"
    assert error.status_code == 422
    assert error.details["session_id"] == "123"
    
    # Test ResourceNotFoundError
    error = ResourceNotFoundError("User", "456")
    assert error.error_code == "RESOURCE_NOT_FOUND"
    assert error.status_code == 404


@pytest.mark.asyncio
async def test_retry_mechanism():
    """Test retry logic with mock function"""
    attempt_count = 0
    
    async def failing_function():
        nonlocal attempt_count
        attempt_count += 1
        if attempt_count < 3:
            raise ConnectionError("Network error")
        return "success"
    
    config = RetryConfig(max_attempts=3, base_delay=0.01)  # Fast retry for testing
    result = await retry_async(failing_function, config)
    
    assert result == "success"
    assert attempt_count == 3


@pytest.mark.asyncio
async def test_health_monitor():
    """Test health monitoring functionality"""
    # Test basic health check
    status = await health_monitor.get_comprehensive_health_status()
    
    assert "overall_status" in status
    assert "timestamp" in status
    assert "health_checks" in status
    assert "system_metrics" in status
    
    # Test system metrics collection
    metrics = health_monitor.collect_system_metrics()
    assert len(metrics) > 0
    
    # Should have CPU, memory, and disk metrics
    metric_names = [m.name for m in metrics]
    assert "cpu_usage" in metric_names
    assert "memory_usage" in metric_names
    assert "disk_usage" in metric_names


def test_retry_config():
    """Test retry configuration"""
    config = TIME_TRACKING_RETRY_CONFIG
    
    assert config.max_attempts == 5
    assert config.base_delay == 0.5
    assert config.max_delay == 10.0
    assert config.exponential_base == 1.5
    assert config.jitter is True


if __name__ == "__main__":
    # Run basic tests
    test_error_response_creation()
    test_custom_exceptions()
    test_retry_config()
    
    # Run async tests
    asyncio.run(test_retry_mechanism())
    asyncio.run(test_health_monitor())
    
    print("All error handling tests passed!")