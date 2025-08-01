#!/usr/bin/env python3
"""Test portrait processing through the API"""
import requests
import json
import base64
from PIL import Image
from io import BytesIO

# API configuration
API_URL = "http://localhost:8000/api/v1"

# Read test image
with open('test_portrait.jpg', 'rb') as f:
    image_data = f.read()

print("Testing portrait processing...")

# Test through extractions endpoint (the one the UI uses)
try:
    # Create multipart form data
    files = {
        'file': ('test_portrait.jpg', image_data, 'image/jpeg')
    }
    
    data = {
        'mode': 'portrait_removal'  # Use the database enum value
    }
    
    response = requests.post(
        f"{API_URL}/extractions/",
        files=files,
        data=data
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Success! Job ID: {result.get('job_id')}")
        print(f"Status: {result.get('status')}")
        print(f"Mode: {result.get('mode', 'not specified')}")
    else:
        print(f"Error: {response.text[:500]}")
        
except Exception as e:
    print(f"Request failed: {e}")
    import traceback
    traceback.print_exc()