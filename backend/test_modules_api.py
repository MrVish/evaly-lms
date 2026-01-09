"""
Test script to verify modules API
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
ADMIN_EMAIL = "admin@creditrisk.com"
ADMIN_PASSWORD = "admin123"

def login(email: str, password: str) -> str:
    """Login and return access token"""
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "email": email,
        "password": password
    })
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"✅ Login successful for {email}")
        return token
    else:
        print(f"❌ Login failed for {email}: {response.text}")
        return None

def test_modules_api():
    """Test modules API"""
    print("🚀 Testing Modules API")
    print("=" * 50)
    
    # Login as admin
    admin_token = login(ADMIN_EMAIL, ADMIN_PASSWORD)
    if not admin_token:
        return
    
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Test modules endpoint
    print("\n1. Testing modules endpoint...")
    response = requests.get(f"{BASE_URL}/content/modules", headers=headers)
    if response.status_code == 200:
        modules = response.json()
        print(f"✅ Found {len(modules)} modules:")
        for module in modules:
            print(f"   - {module['title']} (ID: {module['id']})")
            print(f"     Status: {module['status']}")
            print(f"     Description: {module['description'][:100]}...")
    else:
        print(f"❌ Failed to get modules: {response.text}")

if __name__ == "__main__":
    test_modules_api()