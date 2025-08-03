#!/usr/bin/env python3
import requests
import json
import sys

# Test extraction endpoint
def test_extraction():
    # First, let's test without auth to see what happens
    url = "http://localhost:8000/api/v1/extractions/"
    
    # Create test file
    files = {
        'file': ('test.jpg', open('test_portrait.jpg', 'rb'), 'image/jpeg')
    }
    data = {
        'mode': 'portrait',
        'export_formats': 'png'
    }
    
    print("Testing extraction endpoint...")
    print(f"URL: {url}")
    
    try:
        response = requests.post(url, files=files, data=data, allow_redirects=True)
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 307:
            print(f"Redirect Location: {response.headers.get('Location')}")
            
        try:
            print(f"Response Body: {response.json()}")
        except:
            print(f"Response Text: {response.text[:500]}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        files['file'][1].close()

if __name__ == "__main__":
    test_extraction()