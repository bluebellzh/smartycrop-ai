#!/usr/bin/env python3
"""Test portrait processing through the stateless API"""
import requests
import json
import base64
from PIL import Image
from io import BytesIO

# API configuration
API_URL = "http://localhost:8000"

# Read test image
with open('test_portrait.jpg', 'rb') as f:
    image_data = f.read()

print("Testing stateless portrait processing...")

# Test through stateless endpoint
try:
    # Create multipart form data
    files = {
        'file': ('test_portrait.jpg', image_data, 'image/jpeg')
    }
    
    data = {
        'mode': 'portrait'  # Use 'portrait' not 'portrait_removal'
    }
    
    response = requests.post(
        f"{API_URL}/api/v1/extractions/",
        files=files,
        data=data
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Success! Job ID: {result.get('jobId')}")
        print(f"Status: {result.get('status')}")
        
        # Wait a bit for processing
        import time
        time.sleep(2)
        
        # Get results
        job_id = result.get('jobId')
        results_response = requests.get(f"{API_URL}/api/v1/extractions/{job_id}/results")
        
        if results_response.status_code == 200:
            results = results_response.json()
            print(f"Results mode: {results.get('mode')}")
            print(f"Result URL: {results.get('result', {}).get('downloadUrl')}")
        else:
            print(f"Failed to get results: {results_response.text[:200]}")
    else:
        print(f"Error: {response.text[:500]}")
        
except Exception as e:
    print(f"Request failed: {e}")
    import traceback
    traceback.print_exc()