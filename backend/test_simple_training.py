"""
Simple test for basic training functionality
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

def test_assignment_status_update():
    """Test updating assignment status"""
    print("\n🔄 Testing Assignment Status Update")
    print("=" * 50)
    
    # Login as learner
    token = login(LEARNER_EMAIL, LEARNER_PASSWORD)
    if not token:
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get assignments
    print("\n1. Getting assignments...")
    response = requests.get(f"{BASE_URL}/enrollment/my-assignments", headers=headers)
    if response.status_code == 200:
        assignments = response.json()
        print(f"✅ Found {len(assignments)} assignments")
        
        if assignments:
            assignment = assignments[0]
            assignment_id = assignment['id']
            current_status = assignment['status']
            
            print(f"📋 Assignment ID: {assignment_id}")
            print(f"📊 Current status: {current_status}")
            
            # Try to update status
            new_status = "in_progress" if current_status == "assigned" else "assigned"
            
            print(f"\n2. Updating status to: {new_status}")
            response = requests.put(
                f"{BASE_URL}/enrollment/assignments/{assignment_id}/status",
                headers=headers,
                json={"status": new_status}
            )
            
            if response.status_code == 200:
                updated_assignment = response.json()
                print(f"✅ Status updated successfully")
                print(f"📊 New status: {updated_assignment['status']}")
            else:
                print(f"❌ Failed to update status: {response.status_code}")
                print(f"Error: {response.text}")
        else:
            print("❌ No assignments found")
    else:
        print(f"❌ Failed to get assignments: {response.text}")

def test_module_content_access():
    """Test accessing module content"""
    print("\n📚 Testing Module Content Access")
    print("=" * 50)
    
    # Login as learner
    token = login(LEARNER_EMAIL, LEARNER_PASSWORD)
    if not token:
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get modules
    print("\n1. Getting available modules...")
    response = requests.get(f"{BASE_URL}/content/modules", headers=headers)
    if response.status_code == 200:
        modules = response.json()
        print(f"✅ Found {len(modules)} modules")
        
        if modules:
            module = modules[0]
            module_id = module['id']
            
            print(f"📚 Module: {module['title']}")
            print(f"🆔 Module ID: {module_id}")
            
            # Try to get module pages
            print(f"\n2. Getting module pages...")
            response = requests.get(f"{BASE_URL}/content/modules/{module_id}/pages", headers=headers)
            
            if response.status_code == 200:
                pages = response.json()
                print(f"✅ Found {len(pages)} pages")
                
                for i, page in enumerate(pages[:3]):  # Show first 3 pages
                    print(f"   Page {i+1}: {page['title']}")
            else:
                print(f"❌ Failed to get module pages: {response.status_code}")
                print(f"Error: {response.text}")
        else:
            print("❌ No modules found")
    else:
        print(f"❌ Failed to get modules: {response.text}")

def test_assessment_access():
    """Test accessing assessments"""
    print("\n📝 Testing Assessment Access")
    print("=" * 50)
    
    # Login as learner
    token = login(LEARNER_EMAIL, LEARNER_PASSWORD)
    if not token:
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get assessments
    print("\n1. Getting available assessments...")
    response = requests.get(f"{BASE_URL}/assessments", headers=headers)
    if response.status_code == 200:
        assessments = response.json()
        print(f"✅ Found {len(assessments)} assessments")
        
        for assessment in assessments[:2]:  # Show first 2 assessments
            print(f"📝 {assessment['title']}")
            print(f"   ID: {assessment['id']}")
            print(f"   Status: {assessment['status']}")
            if assessment.get('randomization_config'):
                config = assessment['randomization_config']
                print(f"   🎲 Randomization: Questions={config.get('randomize_questions', False)}, Options={config.get('randomize_options', False)}")
            print()
    else:
        print(f"❌ Failed to get assessments: {response.text}")

if __name__ == "__main__":
    print("🚀 Starting Simple Training Functionality Test")
    print("=" * 60)
    
    test_assignment_status_update()
    test_module_content_access()
    test_assessment_access()
    
    print("\n🎉 Simple Training Test Complete!")
    print("=" * 60)