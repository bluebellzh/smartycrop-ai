#!/usr/bin/env python3
"""
Quick test of mode parameter
"""
import requests
import time

# Test submitting a job with mode parameter
url = "http://localhost:8000/api/v1/extractions/"

# Test with portrait mode
with open("test_portrait.jpg", "rb") as f:
    files = {"file": ("test_portrait.jpg", f, "image/jpeg")}
    data = {
        "mode": "portrait",
        "export_formats": "png"
    }
    
    print("Submitting portrait mode job...")
    response = requests.post(url, files=files, data=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    if response.status_code == 200:
        job_id = response.json()["job_id"]
        print(f"Job ID: {job_id}")
        
        # Wait a bit
        time.sleep(2)
        
        # Check status
        status_url = f"http://localhost:8000/api/v1/extractions/{job_id}"
        status_response = requests.get(status_url)
        print(f"Job status: {status_response.json()}")