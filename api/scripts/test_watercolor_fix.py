#!/usr/bin/env python3
"""
Test watercolor style generation with SeedEdit model after fix
"""
import requests
import time
import sys
import os
from pathlib import Path

# API configuration
API_BASE_URL = "http://localhost:8000/api/v1"

def login_test_user():
    """Login with test user and get access token"""
    login_url = f"{API_BASE_URL}/auth/login"
    login_data = {
        "email": "test@example.com",
        "password": "testpassword123"
    }
    
    response = requests.post(login_url, json=login_data)
    if response.status_code == 200:
        return response.json().get("access_token")
    else:
        print(f"❌ Failed to login: {response.text}")
        return None

def test_watercolor_generation():
    """Test watercolor style generation"""
    
    print("🎨 Testing Watercolor Style Generation with SeedEdit 3.0")
    print("=" * 60)
    
    # Get access token
    print("\n🔐 Logging in as test user...")
    token = login_test_user()
    if not token:
        print("❌ Failed to authenticate")
        return False
    
    print("✅ Authentication successful")
    
    # Test image path
    test_image_path = Path(__file__).parent.parent.parent / "cat.jpg"
    
    if not test_image_path.exists():
        print(f"❌ Test image not found at: {test_image_path}")
        print("Creating a simple test image...")
        # Create a simple test image
        from PIL import Image
        img = Image.new('RGB', (512, 512), color='blue')
        img.save(test_image_path)
    
    # Prepare the request
    url = f"{API_BASE_URL}/styles/generate"
    headers = {"Authorization": f"Bearer {token}"}
    
    with open(test_image_path, 'rb') as f:
        files = {'file': ('test_image.jpg', f, 'image/jpeg')}
        data = {
            'style_code': 'watercolor',
            'template_code': 'vibrant',
            'remove_background': 'false'
        }
        
        print(f"\n📤 Sending request to: {url}")
        print(f"   Style: watercolor")
        print(f"   Template: vibrant")
        print(f"   Model: SeedEdit 3.0 (bytedance:4@1)")
        
        try:
            response = requests.post(url, files=files, data=data, headers=headers)
            response.raise_for_status()
            
            result = response.json()
            job_id = result.get('job_id')
            
            print(f"✅ Job created successfully: {job_id}")
            
            # Poll for job status
            print("\n⏳ Waiting for job to complete...")
            max_attempts = 60  # 2 minutes max
            
            for attempt in range(max_attempts):
                status_response = requests.get(f"{API_BASE_URL}/styles/status/{job_id}", headers=headers)
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    job_status = status_data.get('status')
                    
                    print(f"   Status: {job_status} (attempt {attempt + 1}/{max_attempts})")
                    
                    if job_status == 'completed':
                        print("\n🎉 SUCCESS! Watercolor generation completed!")
                        print(f"   Preview URL: {status_data.get('preview_url', 'N/A')}")
                        print(f"   Processing time: {status_data.get('processing_time_ms', 'N/A')}ms")
                        return True
                    
                    elif job_status == 'failed':
                        print(f"\n❌ Job failed with error: {status_data.get('error_message', 'Unknown error')}")
                        return False
                
                time.sleep(2)
            
            print("\n⏱️ Timeout waiting for job completion")
            return False
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {str(e)}")
            if hasattr(e.response, 'text'):
                print(f"   Response: {e.response.text}")
            return False

if __name__ == "__main__":
    success = test_watercolor_generation()
    sys.exit(0 if success else 1)