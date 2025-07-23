#!/usr/bin/env python3
"""Debug extraction 422 error"""

import requests
import json

# Configuration
API_URL = "http://localhost:8000/api/v1"
TOKEN = None  # Will get from login

def login():
    """Login and get token"""
    response = requests.post(f"{API_URL}/auth/login", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })
    if response.status_code == 200:
        data = response.json()
        return data["access_token"]
    else:
        print(f"Login failed: {response.status_code}")
        print(response.json())
        return None

def test_extraction(token):
    """Test extraction endpoint"""
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    # Create a simple test image
    from PIL import Image
    import io
    
    # Create a red square
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    files = {
        'file': ('test.png', img_bytes, 'image/png')
    }
    
    data = {
        'mode': 'object',
        'export_formats': 'png,svg'
    }
    
    print(f"Submitting extraction with data: {data}")
    
    response = requests.post(f"{API_URL}/extractions/", 
                            headers=headers, 
                            files=files, 
                            data=data)
    
    print(f"Response status: {response.status_code}")
    
    if response.status_code == 422:
        print("Validation error details:")
        print(json.dumps(response.json(), indent=2))
    elif response.status_code == 200:
        print("Success!")
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"Unexpected status: {response.status_code}")
        print(response.text)

def main():
    # First try to use existing token from test user
    print("Testing extraction endpoint...")
    
    # Try with a hardcoded token for testing
    # You'll need to get this from localStorage in browser
    token = input("Enter your access token from browser localStorage: ").strip()
    
    if not token:
        print("Attempting login...")
        token = login()
    
    if token:
        test_extraction(token)
    else:
        print("Could not get authentication token")

if __name__ == "__main__":
    main()