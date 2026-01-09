"""
Test script to verify enrollment API functionality
"""

import requests
import json
from datetime import datetime, timedelta

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
ADMIN_EMAIL = "admin@creditrisk.com"
ADMIN_PASSWORD = "admin123"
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

def test_admin_enrollment():
    """Test admin enrollment functionality"""
    print("\n🔧 Testing Admin Enrollment Functionality")
    print("=" * 50)
    
    # Login as admin
    admin_token = login(ADMIN_EMAIL, ADMIN_PASSWORD)
    if not admin_token:
        return
    
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Test 1: Get overdue assignments
    print("\n1. Testing overdue assignments...")
    response = requests.get(f"{BASE_URL}/enrollment/assignments/overdue", headers=headers)
    if response.status_code == 200:
        overdue = response.json()
        print(f"✅ Found {len(overdue)} overdue assignments")
    else:
        print(f"❌ Failed to get overdue assignments: {response.text}")
    
    # Test 2: Get all users
    print("\n2. Testing user list...")
    response = requests.get(f"{BASE_URL}/users", headers=headers)
    if response.status_code == 200:
        users = response.json()
        print(f"✅ Found {len(users)} users")
        learner_users = [u for u in users if any(m.get('role') == 'learner' for m in u.get('team_memberships', []))]
        print(f"   - {len(learner_users)} learners")
    else:
        print(f"❌ Failed to get users: {response.text}")
        return
    
    # Test 3: Create a new assignment
    if learner_users:
        print("\n3. Testing module assignment...")
        learner_id = learner_users[0]['id']
        assignment_data = {
            "module_id": "1",  # Assuming module ID 1 exists
            "user_id": learner_id,
            "assignment_type": "mandatory",
            "due_date": (datetime.now() + timedelta(days=30)).isoformat(),
            "notes": "Test assignment from API"
        }
        
        response = requests.post(f"{BASE_URL}/enrollment/assignments", 
                               json=assignment_data, headers=headers)
        if response.status_code == 200:
            assignment = response.json()
            print(f"✅ Created assignment: {assignment['id']}")
            
            # Test 4: Get assignments for this user
            print("\n4. Testing user assignments...")
            response = requests.get(f"{BASE_URL}/enrollment/assignments/user/{learner_id}", 
                                  headers=headers)
            if response.status_code == 200:
                user_assignments = response.json()
                print(f"✅ User has {len(user_assignments)} assignments")
            else:
                print(f"❌ Failed to get user assignments: {response.text}")
        else:
            print(f"❌ Failed to create assignment: {response.text}")

def test_learner_assignments():
    """Test learner assignment viewing"""
    print("\n👨‍🎓 Testing Learner Assignment Functionality")
    print("=" * 50)
    
    # Login as learner
    learner_token = login(LEARNER_EMAIL, LEARNER_PASSWORD)
    if not learner_token:
        return
    
    headers = {"Authorization": f"Bearer {learner_token}"}
    
    # Test 1: Get my assignments
    print("\n1. Testing my assignments...")
    response = requests.get(f"{BASE_URL}/enrollment/my-assignments", headers=headers)
    if response.status_code == 200:
        assignments = response.json()
        print(f"✅ Found {len(assignments)} assignments")
        
        for assignment in assignments[:3]:  # Show first 3
            print(f"   - Module {assignment['module_id']}: {assignment['status']} ({assignment['assignment_type']})")
            if assignment.get('due_date'):
                print(f"     Due: {assignment['due_date']}")
    else:
        print(f"❌ Failed to get my assignments: {response.text}")

def test_bulk_assignment():
    """Test bulk assignment functionality"""
    print("\n📦 Testing Bulk Assignment Functionality")
    print("=" * 50)
    
    # Login as admin
    admin_token = login(ADMIN_EMAIL, ADMIN_PASSWORD)
    if not admin_token:
        return
    
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Get learner users
    response = requests.get(f"{BASE_URL}/users", headers=headers)
    if response.status_code != 200:
        print("❌ Failed to get users for bulk assignment test")
        return
    
    users = response.json()
    learner_users = [u for u in users if any(m.get('role') == 'learner' for m in u.get('team_memberships', []))]
    
    if len(learner_users) < 2:
        print("❌ Need at least 2 learners for bulk assignment test")
        return
    
    # Test bulk assignment
    print(f"\n1. Testing bulk assignment to {len(learner_users[:3])} users...")
    bulk_data = {
        "module_id": "2",  # Assuming module ID 2 exists
        "user_ids": [u['id'] for u in learner_users[:3]],
        "assignment_type": "recommended",
        "due_date": (datetime.now() + timedelta(days=45)).isoformat(),
        "notes": "Bulk assignment test from API"
    }
    
    response = requests.post(f"{BASE_URL}/enrollment/assignments/bulk", 
                           json=bulk_data, headers=headers)
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Bulk assignment completed:")
        print(f"   - Total users: {result['total_users']}")
        print(f"   - Successful: {result['successful']}")
        print(f"   - Failed: {result['failed']}")
    else:
        print(f"❌ Bulk assignment failed: {response.text}")

def main():
    """Run all tests"""
    print("🚀 Starting Enrollment API Tests")
    print("=" * 50)
    
    try:
        test_admin_enrollment()
        test_learner_assignments()
        test_bulk_assignment()
        
        print("\n🎉 All tests completed!")
        print("=" * 50)
        
    except requests.exceptions.ConnectionError:
        print("❌ Connection error: Make sure the backend server is running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()