#!/usr/bin/env python3
"""Test script for style generation API"""
import requests
import json
import time
import sys
from pathlib import Path

API_BASE = "http://localhost:8000/api/v1"

def test_style_generation():
    # First, login to get a token
    print("1. Logging in...")
    login_resp = requests.post(
        f"{API_BASE}/auth/login",
        json={"email": "test@example.com", "password": "testpassword123"}
    )
    
    if login_resp.status_code != 200:
        print(f"Login failed: {login_resp.status_code}")
        print(login_resp.json())
        return False
    
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"✓ Logged in successfully")
    
    # Find a test image
    test_image = None
    for path in [
        "/Users/haiyanzhang/Downloads/test.jpg",
        "/Users/haiyanzhang/Downloads/test.png",
        "/Users/haiyanzhang/Desktop/test.jpg",
        "/Users/haiyanzhang/Desktop/test.png"
    ]:
        if Path(path).exists():
            test_image = path
            break
    
    if not test_image:
        print("No test image found. Creating a simple test image...")
        from PIL import Image
        import io
        
        # Create a simple test image
        img = Image.new('RGB', (512, 512), color='blue')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_data = img_bytes.getvalue()
    else:
        print(f"Using test image: {test_image}")
        with open(test_image, 'rb') as f:
            img_data = f.read()
    
    # Submit style generation request
    print("\n2. Submitting style generation request...")
    files = {'file': ('test.png', img_data, 'image/png')}
    data = {
        'style_code': 'one-line',
        'template_code': 'minimal',
        'model_code': 'kontext_dev'
    }
    
    gen_resp = requests.post(
        f"{API_BASE}/styles/generate",
        headers=headers,
        files=files,
        data=data
    )
    
    if gen_resp.status_code != 200:
        print(f"Generation request failed: {gen_resp.status_code}")
        print(gen_resp.json())
        return False
    
    result = gen_resp.json()
    job_id = result['job_id']
    print(f"✓ Job created: {job_id}")
    print(f"  Status: {result['status']}")
    print(f"  Cost: {result['cost']} points")
    
    # Poll for completion
    print("\n3. Polling for completion...")
    max_attempts = 30
    for i in range(max_attempts):
        time.sleep(2)
        
        status_resp = requests.get(
            f"{API_BASE}/styles/status/{job_id}",
            headers=headers
        )
        
        if status_resp.status_code != 200:
            print(f"Status check failed: {status_resp.status_code}")
            continue
        
        status = status_resp.json()
        print(f"  Attempt {i+1}: {status['status']}", end='')
        
        if status['status'] == 'completed':
            print(f"\n✓ Generation completed!")
            print(f"  Processing time: {status.get('processing_time_ms')}ms")
            print(f"  Result URL: {status.get('result_url')}")
            
            # Test fetching the result image
            if status.get('result_url'):
                print("\n4. Testing result image retrieval...")
                img_resp = requests.get(
                    f"http://localhost:8000{status['result_url']}",
                    headers=headers
                )
                print(f"  Image response: {img_resp.status_code}")
                if img_resp.status_code == 200:
                    print(f"  ✓ Image size: {len(img_resp.content)} bytes")
                else:
                    print(f"  ✗ Failed to retrieve image")
            
            return True
        elif status['status'] == 'failed':
            print(f"\n✗ Generation failed: {status.get('error')}")
            return False
        else:
            print(f" (processing...)")
    
    print(f"\n✗ Timeout waiting for completion")
    return False

if __name__ == "__main__":
    success = test_style_generation()
    sys.exit(0 if success else 1)