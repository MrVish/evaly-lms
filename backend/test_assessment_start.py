#!/usr/bin/env python3
"""
Test script to reproduce the 422 error when starting an assessment
"""

import sys
import requests
import json
from uuid import UUID

# Test the assessment start endpoint directly
def test_assessment_start():
    base_url = "http://localhost:8000"
    assessment_id = "ca8f96d6-b76b-4e57-90cd-60335324416d"
    
    # First, let's try to get a valid auth token
    # For testing, we'll assume we have a valid token or use a test user
    
    # Try the endpoint
    url = f"{base_url}/api/v1/attempts/assessments/{assessment_id}/start"
    
    headers = {
        "Content-Type": "application/json",
        # Add auth header if needed
        # "Authorization": "Bearer <token>"
    }
    
    try:
        response = requests.post(url, headers=headers)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 422:
            print("Got 422 error - checking response details:")
            try:
                error_data = response.json()
                print(f"Error details: {json.dumps(error_data, indent=2)}")
            except:
                print("Could not parse error response as JSON")
                
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    test_assessment_start()