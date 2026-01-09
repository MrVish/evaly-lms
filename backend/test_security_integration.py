#!/usr/bin/env python3
"""
Integration test for security hardening features.
"""

from fastapi.testclient import TestClient
from app.main import app
import json

def test_security_integration():
    """Test all security features integration."""
    client = TestClient(app)
    
    print("=== Security Integration Test ===\n")
    
    # Test 1: Security Headers
    print("1. Testing Security Headers...")
    response = client.get("/health/simple")
    
    required_headers = [
        "X-Content-Type-Options",
        "X-XSS-Protection", 
        "X-Frame-Options",
        "Content-Security-Policy",
        "Strict-Transport-Security",
        "Referrer-Policy"
    ]
    
    headers_present = 0
    for header in required_headers:
        if header in response.headers:
            headers_present += 1
            print(f"   ✓ {header}: {response.headers[header]}")
        else:
            print(f"   ✗ {header}: Missing")
    
    print(f"   Security headers: {headers_present}/{len(required_headers)} present\n")
    
    # Test 2: CORS Configuration
    print("2. Testing CORS Configuration...")
    cors_response = client.options(
        "/api/v1/auth/login",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type"
        }
    )
    
    if cors_response.status_code == 200:
        print("   ✓ CORS preflight request successful")
        if "Access-Control-Allow-Origin" in cors_response.headers:
            print(f"   ✓ CORS origin allowed: {cors_response.headers['Access-Control-Allow-Origin']}")
        else:
            print("   ✗ CORS origin header missing")
    else:
        print(f"   ✗ CORS preflight failed: {cors_response.status_code}")
    
    print()
    
    # Test 3: Input Validation
    print("3. Testing Input Validation...")
    
    # Test invalid email format
    invalid_login = {
        "email": "invalid-email-format",
        "password": "password123"
    }
    
    response = client.post("/api/v1/auth/login", json=invalid_login)
    if response.status_code == 422:
        print("   ✓ Invalid email format rejected")
    else:
        print(f"   ✗ Invalid email format not rejected: {response.status_code}")
    
    # Test XSS attempt in registration
    xss_registration = {
        "email": "test@example.com",
        "name": "<script>alert('xss')</script>",
        "password": "ValidPass123!"
    }
    
    response = client.post("/api/v1/auth/register", json=xss_registration)
    if response.status_code in [400, 422]:
        print("   ✓ XSS attempt in registration rejected")
    elif response.status_code == 201:
        # Check if the name was sanitized
        user_data = response.json()
        if "<script>" not in user_data.get("name", ""):
            print("   ✓ XSS content sanitized in registration")
        else:
            print("   ✗ XSS content not sanitized")
    else:
        print(f"   ? Registration response: {response.status_code}")
    
    print()
    
    # Test 4: Password Strength Validation
    print("4. Testing Password Strength Validation...")
    
    weak_passwords = [
        "weak",
        "nouppercase123!",
        "NOLOWERCASE123!",
        "NoDigits!",
        "NoSpecialChars123"
    ]
    
    weak_rejected = 0
    for password in weak_passwords:
        weak_registration = {
            "email": f"test{weak_rejected}@example.com",
            "name": "Test User",
            "password": password
        }
        
        response = client.post("/api/v1/auth/register", json=weak_registration)
        if response.status_code in [400, 422]:
            weak_rejected += 1
    
    print(f"   Weak passwords rejected: {weak_rejected}/{len(weak_passwords)}")
    
    # Test strong password
    strong_registration = {
        "email": "strong@example.com",
        "name": "Strong User",
        "password": "StrongPass123!"
    }
    
    response = client.post("/api/v1/auth/register", json=strong_registration)
    if response.status_code in [200, 201]:
        print("   ✓ Strong password accepted")
    else:
        print(f"   ? Strong password response: {response.status_code}")
    
    print()
    
    # Test 5: Content Validation
    print("5. Testing Content Validation...")
    
    # This would require authentication, so we'll test the validation functions directly
    from app.core.validation import sanitize_html, validate_content_title, ValidationError
    
    # Test HTML sanitization
    dangerous_html = '<script>alert("xss")</script><p>Safe content</p>'
    safe_html = sanitize_html(dangerous_html)
    
    if '<script>' not in safe_html and '<p>Safe content</p>' in safe_html:
        print("   ✓ HTML sanitization working")
    else:
        print("   ✗ HTML sanitization failed")
    
    # Test title validation
    try:
        valid_title = validate_content_title("Valid Title")
        print("   ✓ Valid title accepted")
    except ValidationError:
        print("   ✗ Valid title rejected")
    
    try:
        validate_content_title("<script>alert('xss')</script>")
        print("   ✗ Dangerous title accepted")
    except ValidationError:
        print("   ✓ Dangerous title rejected")
    
    print()
    
    # Test 6: Encryption
    print("6. Testing Encryption...")
    
    from app.core.encryption import encryption_manager
    
    original_text = "Sensitive information"
    encrypted = encryption_manager.encrypt_string(original_text)
    decrypted = encryption_manager.decrypt_string(encrypted)
    
    if decrypted == original_text and encrypted != original_text:
        print("   ✓ Encryption/Decryption working")
    else:
        print("   ✗ Encryption/Decryption failed")
    
    print()
    
    print("=== Security Integration Test Complete ===")

if __name__ == "__main__":
    test_security_integration()