"""
Test script to verify my assignments endpoint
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

def test_my_assignments():
    """Test my assignments endpoint"""
    print("🚀 Testing My Assignments Endpoint")
    print("=" * 50)
    
    # Login as learner
    learner_token = login(LEARNER_EMAIL, LEARNER_PASSWORD)
    if not learner_token:
        return
    
    headers = {"Authorization": f"Bearer {learner_token}"}
    
    # Test my assignments endpoint
    print("\n1. Testing /enrollment/my-assignments...")
    response = requests.get(f"{BASE_URL}/enrollment/my-assignments", headers=headers)
    if response.status_code == 200:
        assignments = response.json()
        print(f"✅ Found {len(assignments)} assignments:")
        for assignment in assignments:
            print(f"   - Assignment ID: {assignment['id']}")
            print(f"     Module ID: {assignment['module_id']}")
            print(f"     Status: {assignment['status']}")
            print(f"     Type: {assignment['assignment_type']}")
            print(f"     Due: {assignment.get('due_date', 'No due date')}")
            print()
    else:
        print(f"❌ Failed to get assignments: {response.status_code} - {response.text}")

    # Also test the user-specific endpoint for comparison
    print("\n2. Testing user-specific endpoint...")
    # First get user info
    user_response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    if user_response.status_code == 200:
        user_id = user_response.json()["id"]
        print(f"✅ User ID: {user_id}")
        
        # Now test user assignments endpoint (admin-only, but let's see the error)
        response = requests.get(f"{BASE_URL}/enrollment/assignments/user/{user_id}", headers=headers)
        print(f"User-specific endpoint status: {response.status_code}")
        if response.status_code != 200:
            print(f"Expected error (admin-only): {response.text}")
    else:
        print(f"❌ Failed to get user info: {user_response.text}")

if __name__ == "__main__":
    test_my_assignments()