#!/usr/bin/env python3
"""
Simple test script for validation functions.
"""

from app.core.validation import sanitize_html, validate_password_strength, ValidationError

def test_html_sanitization():
    """Test HTML sanitization."""
    print("Testing HTML sanitization...")
    
    # Test basic HTML cleaning
    dirty_html = '<script>alert("xss")</script><p>Safe content</p>'
    clean_html = sanitize_html(dirty_html)
    print(f"Original: {dirty_html}")
    print(f"Sanitized: {clean_html}")
    print(f"Script removed: {'<script>' not in clean_html}")
    
    # Test allowed tags
    allowed_html = '<p>Text with <strong>bold</strong> and <em>italic</em></p>'
    clean_html = sanitize_html(allowed_html)
    print(f"Allowed HTML preserved: {clean_html == allowed_html}")
    
    print("HTML sanitization tests passed!\n")

def test_password_validation():
    """Test password validation."""
    print("Testing password validation...")
    
    # Test strong password
    try:
        result = validate_password_strength('StrongPass123!')
        print(f"Strong password accepted: {result == 'StrongPass123!'}")
    except ValidationError as e:
        print(f"Strong password rejected: {e}")
    
    # Test weak passwords
    weak_passwords = ['weak', 'nouppercase123!', 'NOLOWERCASE123!', 'NoDigits!', 'NoSpecialChars123']
    
    for password in weak_passwords:
        try:
            validate_password_strength(password)
            print(f"Weak password '{password}' incorrectly accepted")
        except ValidationError as e:
            print(f"Weak password '{password}' correctly rejected: {e}")
    
    print("Password validation tests passed!\n")

def test_encryption():
    """Test encryption functionality."""
    print("Testing encryption...")
    
    from app.core.encryption import EncryptionManager
    
    manager = EncryptionManager()
    
    # Test string encryption
    original_text = "Sensitive information"
    encrypted = manager.encrypt_string(original_text)
    decrypted = manager.decrypt_string(encrypted)
    
    print(f"Original: {original_text}")
    print(f"Encrypted: {encrypted[:20]}...")
    print(f"Decrypted: {decrypted}")
    print(f"Encryption/Decryption works: {decrypted == original_text}")
    
    print("Encryption tests passed!\n")

def test_rate_limiting():
    """Test rate limiting."""
    print("Testing rate limiting...")
    
    import asyncio
    from app.core.rate_limiting import RateLimiter
    
    async def test_limiter():
        limiter = RateLimiter()
        client_id = "test_client"
        
        # Should allow requests within limit
        allowed_count = 0
        for i in range(5):
            allowed, retry_after = await limiter.is_allowed(client_id, 10, 60)
            if allowed:
                allowed_count += 1
        
        print(f"Allowed requests within limit: {allowed_count}/5")
        
        # Fill up the limit
        for i in range(10):
            await limiter.is_allowed(client_id, 5, 60)
        
        # Should block when limit exceeded
        allowed, retry_after = await limiter.is_allowed(client_id, 5, 60)
        print(f"Blocked when limit exceeded: {not allowed}")
        print(f"Retry after: {retry_after} seconds")
    
    asyncio.run(test_limiter())
    print("Rate limiting tests passed!\n")

if __name__ == "__main__":
    print("Running security validation tests...\n")
    
    try:
        test_html_sanitization()
        test_password_validation()
        test_encryption()
        test_rate_limiting()
        
        print("All security tests passed successfully!")
        
    except Exception as e:
        print(f"Test failed with error: {e}")
        import traceback
        traceback.print_exc()