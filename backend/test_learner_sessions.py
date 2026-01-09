"""
Test learner sessions endpoints
"""

import requests
import json

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
LEARNER_EMAIL = "sarah.johnson@bank.com"
LEARNER_PASSWORD = "learner123"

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

def test_learner_sessions():
    """Test learner session endpoints"""
    print("🧪 Testing Learner Session Endpoints")
    print("=" * 50)
    
    # Login as learner
    token = login(LEARNER_EMAIL, LEARNER_PASSWORD)
    if not token:
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test 1: Check if endpoint exists
    print("\n1. Testing session start endpoint...")
    
    # Get a module ID first
    modules_response = requests.get(f"{BASE_URL}/content/modules", headers=headers)
    if modules_response.status_code != 200:
        print("❌ Failed to get modules")
        return
    
    modules = modules_response.json()
    if not modules:
        print("❌ No modules found")
        return
    
    module_id = modules[0]['id']
    print(f"📚 Using module: {module_id}")
    
    # Try to start session
    session_data = {
        "module_id": module_id
    }
    
    response = requests.post(
        f"{BASE_URL}/learner/sessions/start",
        headers=headers,
        json=session_data
    )
    
    print(f"Response status: {response.status_code}")
    print(f"Response text: {response.text}")
    
    if response.status_code == 200:
        session = response.json()
        print(f"✅ Session started successfully: {session['id']}")
    elif response.status_code == 404:
        print("❌ Endpoint not found - learner sessions not properly configured")
    else:
        print(f"❌ Session start failed: {response.status_code}")

if __name__ == "__main__":
    test_learner_sessions()