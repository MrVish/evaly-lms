"""
Tests for security hardening and validation features.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
import json
import time

from app.main import app
from app.core.validation import (
    sanitize_html, sanitize_text, validate_email, validate_password_strength,
    validate_username, validate_content_title, validate_json_content,
    ValidationError
)
from app.core.rate_limiting import RateLimiter
from app.core.assessment_security import AssessmentSecurityManager
from app.core.encryption import EncryptionManager, PII_Protector
from app.core.security_headers import is_safe_redirect_url, sanitize_filename

client = TestClient(app)


class TestInputValidation:
    """Test input validation and sanitization."""
    
    def test_sanitize_html(self):
        """Test HTML sanitization."""
        # Test basic HTML cleaning
        dirty_html = '<script>alert("xss")</script><p>Safe content</p>'
        clean_html = sanitize_html(dirty_html)
        assert '<script>' not in clean_html
        assert '<p>Safe content</p>' in clean_html
        
        # Test allowed tags
        allowed_html = '<p>Text with <strong>bold</strong> and <em>italic</em></p>'
        clean_html = sanitize_html(allowed_html)
        assert clean_html == allowed_html
        
        # Test dangerous attributes removal
        dangerous_html = '<p onclick="alert()">Text</p>'
        clean_html = sanitize_html(dangerous_html)
        assert 'onclick' not in clean_html
    
    def test_sanitize_text(self):
        """Test text sanitization."""
        # Test HTML escaping
        dangerous_text = '<script>alert("xss")</script>'
        safe_text = sanitize_text(dangerous_text)
        assert '&lt;script&gt;' in safe_text
        assert '<script>' not in safe_text
        
        # Test normal text
        normal_text = 'This is normal text'
        safe_text = sanitize_text(normal_text)
        assert safe_text == normal_text
    
    def test_validate_email(self):
        """Test email validation."""
        # Valid emails
        valid_emails = [
            'user@example.com',
            'test.email+tag@domain.co.uk',
            'user123@test-domain.org'
        ]
        
        for email in valid_emails:
            result = validate_email(email)
            assert result == email.lower().strip()
        
        # Invalid emails
        invalid_emails = [
            'invalid-email',
            '@domain.com',
            'user@',
            'user..name@domain.com'
        ]
        
        for email in invalid_emails:
            with pytest.raises(ValidationError):
                validate_email(email)
    
    def test_validate_password_strength(self):
        """Test password strength validation."""
        # Valid passwords
        valid_passwords = [
            'StrongPass123!',
            'MySecure@Password1',
            'Complex#Pass99'
        ]
        
        for password in valid_passwords:
            result = validate_password_strength(password)
            assert result == password
        
        # Invalid passwords
        invalid_passwords = [
            'weak',  # Too short
            'nouppercase123!',  # No uppercase
            'NOLOWERCASE123!',  # No lowercase
            'NoDigits!',  # No digits
            'NoSpecialChars123'  # No special characters
        ]
        
        for password in invalid_passwords:
            with pytest.raises(ValidationError):
                validate_password_strength(password)
    
    def test_validate_username(self):
        """Test username validation."""
        # Valid usernames
        valid_usernames = [
            'john_doe',
            'user-123',
            'Test User',
            'valid_name'
        ]
        
        for username in valid_usernames:
            result = validate_username(username)
            assert result == username.strip()
        
        # Invalid usernames
        invalid_usernames = [
            'a',  # Too short
            'user@domain',  # Invalid characters
            'user<script>',  # Dangerous characters
            'x' * 51  # Too long
        ]
        
        for username in invalid_usernames:
            with pytest.raises(ValidationError):
                validate_username(username)
    
    def test_validate_json_content(self):
        """Test JSON content validation."""
        # Valid JSON content
        valid_content = {
            'type': 'doc',
            'content': [
                {
                    'type': 'paragraph',
                    'content': [{'type': 'text', 'text': 'Safe content'}]
                }
            ]
        }
        
        result = validate_json_content(valid_content)
        assert isinstance(result, dict)
        
        # JSON with dangerous content
        dangerous_content = {
            'type': 'doc',
            'content': [
                {
                    'type': 'paragraph',
                    'content': [{'type': 'text', 'text': '<script>alert("xss")</script>'}]
                }
            ]
        }
        
        result = validate_json_content(dangerous_content)
        # Should sanitize the dangerous content
        text_content = result['content'][0]['content'][0]['text']
        assert '<script>' not in text_content


class TestRateLimiting:
    """Test rate limiting functionality."""
    
    @pytest.mark.asyncio
    async def test_rate_limiter_basic(self):
        """Test basic rate limiting functionality."""
        limiter = RateLimiter()
        client_id = "test_client"
        
        # Should allow requests within limit
        for i in range(5):
            allowed, retry_after = await limiter.is_allowed(client_id, 10, 60)
            assert allowed is True
            assert retry_after is None
        
        # Should block when limit exceeded
        for i in range(10):
            await limiter.is_allowed(client_id, 5, 60)
        
        allowed, retry_after = await limiter.is_allowed(client_id, 5, 60)
        assert allowed is False
        assert retry_after is not None
    
    @pytest.mark.asyncio
    async def test_rate_limiter_window(self):
        """Test rate limiting window functionality."""
        limiter = RateLimiter()
        client_id = "test_client_window"
        
        # Fill up the limit
        for i in range(5):
            await limiter.is_allowed(client_id, 5, 1)  # 1 second window
        
        # Should be blocked
        allowed, retry_after = await limiter.is_allowed(client_id, 5, 1)
        assert allowed is False
        
        # Wait for window to reset
        await asyncio.sleep(1.1)
        
        # Should be allowed again
        allowed, retry_after = await limiter.is_allowed(client_id, 5, 1)
        assert allowed is True


class TestAssessmentSecurity:
    """Test assessment security measures."""
    
    def test_session_token_generation(self):
        """Test session token generation and verification."""
        security_manager = AssessmentSecurityManager()
        
        attempt_id = "test_attempt_123"
        user_id = "test_user_456"
        
        # Generate token
        token = security_manager.generate_session_token(attempt_id, user_id)
        assert isinstance(token, str)
        assert len(token) > 0
        
        # Verify valid token
        is_valid = security_manager.verify_session_token(token, attempt_id, user_id)
        assert is_valid is True
        
        # Verify invalid token
        is_valid = security_manager.verify_session_token(token, "wrong_attempt", user_id)
        assert is_valid is False
        
        is_valid = security_manager.verify_session_token(token, attempt_id, "wrong_user")
        assert is_valid is False
        
        is_valid = security_manager.verify_session_token("invalid_token", attempt_id, user_id)
        assert is_valid is False
    
    def test_question_hash_generation(self):
        """Test question hash generation and verification."""
        security_manager = AssessmentSecurityManager()
        
        question_id = "test_question_123"
        attempt_id = "test_attempt_456"
        
        # Generate hash
        hash_value = security_manager.generate_question_hash(question_id, attempt_id)
        assert isinstance(hash_value, str)
        assert len(hash_value) == 16
        
        # Verify valid hash
        is_valid = security_manager.verify_question_hash(question_id, attempt_id, hash_value)
        assert is_valid is True
        
        # Verify invalid hash
        is_valid = security_manager.verify_question_hash("wrong_question", attempt_id, hash_value)
        assert is_valid is False
    
    def test_suspicious_timing_detection(self):
        """Test suspicious timing pattern detection."""
        security_manager = AssessmentSecurityManager()
        
        # Mock attempt object
        class MockAttempt:
            pass
        
        attempt = MockAttempt()
        
        # Normal timing pattern
        normal_times = [("q1", 30), ("q2", 45), ("q3", 25), ("q4", 60)]
        warnings = security_manager.detect_suspicious_timing(attempt, normal_times)
        assert len(warnings) == 0
        
        # Suspicious fast timing
        fast_times = [("q1", 2), ("q2", 1), ("q3", 3), ("q4", 2)]
        warnings = security_manager.detect_suspicious_timing(attempt, fast_times)
        assert len(warnings) > 0
        assert any("fast answer" in warning.lower() for warning in warnings)
        
        # Uniform timing (suspicious)
        uniform_times = [("q1", 30), ("q2", 30), ("q3", 30), ("q4", 30)]
        warnings = security_manager.detect_suspicious_timing(attempt, uniform_times)
        assert len(warnings) > 0
        assert any("uniform timing" in warning.lower() for warning in warnings)


class TestEncryption:
    """Test encryption and data protection."""
    
    def test_encryption_manager(self):
        """Test basic encryption and decryption."""
        manager = EncryptionManager()
        
        # Test string encryption
        original_text = "Sensitive information"
        encrypted = manager.encrypt_string(original_text)
        decrypted = manager.decrypt_string(encrypted)
        
        assert encrypted != original_text
        assert decrypted == original_text
        
        # Test empty string
        assert manager.encrypt_string("") == ""
        assert manager.decrypt_string("") == ""
    
    def test_pii_protection(self):
        """Test PII protection features."""
        manager = EncryptionManager()
        protector = PII_Protector(manager)
        
        # Test email masking
        email = "john.doe@example.com"
        masked = protector.mask_email(email)
        assert masked != email
        assert "@example.com" in masked
        assert "j" in masked  # First character should be visible
        
        # Test name masking
        name = "John Doe Smith"
        masked = protector.mask_name(name)
        assert masked != name
        assert "J." in masked  # First name initial
        assert "Smith" in masked  # Last name should be visible
    
    def test_hash_verification(self):
        """Test hash generation and verification."""
        manager = EncryptionManager()
        
        original_data = "sensitive_data_123"
        hashed = manager.hash_sensitive_data(original_data)
        
        # Should verify correctly
        assert manager.verify_hash(original_data, hashed)
        
        # Should not verify with wrong data
        assert not manager.verify_hash("wrong_data", hashed)
        
        # Should not verify with malformed hash
        assert not manager.verify_hash(original_data, "invalid_hash")


class TestSecurityHeaders:
    """Test security headers and utilities."""
    
    def test_safe_redirect_validation(self):
        """Test safe redirect URL validation."""
        allowed_hosts = ["example.com", "trusted-site.org"]
        
        # Safe relative URLs
        assert is_safe_redirect_url("/dashboard", allowed_hosts) is True
        assert is_safe_redirect_url("/user/profile", allowed_hosts) is True
        
        # Unsafe relative URLs
        assert is_safe_redirect_url("//evil.com", allowed_hosts) is False
        
        # Safe absolute URLs
        assert is_safe_redirect_url("https://example.com/page", allowed_hosts) is True
        assert is_safe_redirect_url("https://trusted-site.org/", allowed_hosts) is True
        
        # Unsafe absolute URLs
        assert is_safe_redirect_url("https://evil.com", allowed_hosts) is False
        assert is_safe_redirect_url("http://example.com", allowed_hosts) is False  # HTTP not allowed
        assert is_safe_redirect_url("javascript:alert(1)", allowed_hosts) is False
    
    def test_filename_sanitization(self):
        """Test filename sanitization."""
        # Normal filename
        assert sanitize_filename("document.pdf") == "document.pdf"
        
        # Dangerous filename
        dangerous = "../../../etc/passwd"
        safe = sanitize_filename(dangerous)
        assert ".." not in safe
        assert "/" not in safe
        
        # Special characters
        special = 'file<>:"/\\|?*.txt'
        safe = sanitize_filename(special)
        assert all(char not in safe for char in '<>:"/\\|?*')
        
        # Empty filename
        assert sanitize_filename("") == "unnamed_file"
        assert sanitize_filename("   ") == "unnamed_file"


class TestAPISecurityIntegration:
    """Test API security integration."""
    
    def test_security_headers_present(self):
        """Test that security headers are present in responses."""
        response = client.get("/health")
        
        # Check for security headers
        assert "X-Content-Type-Options" in response.headers
        assert "X-XSS-Protection" in response.headers
        assert "X-Frame-Options" in response.headers
        assert "Content-Security-Policy" in response.headers
        
        # Check header values
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["X-Frame-Options"] == "DENY"
    
    def test_cors_configuration(self):
        """Test CORS configuration."""
        # Test preflight request
        response = client.options(
            "/api/v1/auth/login",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type"
            }
        )
        
        # Should allow the configured origin
        assert response.status_code == 200
        assert "Access-Control-Allow-Origin" in response.headers
    
    def test_input_validation_on_endpoints(self):
        """Test that input validation is applied to API endpoints."""
        # Test with invalid email format
        invalid_login = {
            "email": "invalid-email-format",
            "password": "password123"
        }
        
        response = client.post("/api/v1/auth/login", json=invalid_login)
        assert response.status_code == 422  # Validation error
        
        # Test with XSS attempt in registration
        xss_registration = {
            "email": "test@example.com",
            "name": "<script>alert('xss')</script>",
            "password": "ValidPass123!"
        }
        
        response = client.post("/api/v1/auth/register", json=xss_registration)
        # Should either reject or sanitize the input
        assert response.status_code in [400, 422] or "script" not in response.json().get("name", "")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])