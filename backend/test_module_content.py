"""
Test module content endpoint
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

def test_module_content():
    """Test module content endpoint"""
    print("📚 Testing Module Content Endpoint")
    print("=" * 50)
    
    # Login as learner
    token = login(LEARNER_EMAIL, LEARNER_PASSWORD)
    if not token:
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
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
    print(f"📚 Testing with module: {module_id}")
    
    # Test module info endpoint
    print("\n1. Testing module info endpoint...")
    response = requests.get(
        f"{BASE_URL}/content/modules/{module_id}",
        headers=headers
    )
    
    print(f"Module info status: {response.status_code}")
    if response.status_code == 200:
        module = response.json()
        print(f"✅ Module info loaded: {module.get('title', 'Unknown')}")
    else:
        print(f"❌ Failed to get module info: {response.text}")
        return
    
    # Test module pages endpoint
    print("\n2. Testing module pages endpoint...")
    response = requests.get(
        f"{BASE_URL}/content/modules/{module_id}/pages",
        headers=headers
    )
    
    print(f"Module pages status: {response.status_code}")
    if response.status_code == 200:
        pages = response.json()
        print(f"✅ Module pages loaded: {len(pages)} pages")
        for i, page in enumerate(pages[:3]):
            print(f"   Page {i+1}: {page.get('title', 'Unknown')}")
    else:
        print(f"❌ Failed to get module pages: {response.text}")

if __name__ == "__main__":
    test_module_content()