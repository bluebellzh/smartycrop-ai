#!/usr/bin/env python3
"""
Test object mode
"""
import requests
import time

# Test with object mode
url = "http://localhost:8000/api/v1/extractions/"

with open("test_object.png", "rb") as f:
    files = {"file": ("test_object.png", f, "image/png")}
    data = {
        "mode": "object",
        "export_formats": "png"
    }
    
    print("Submitting object mode job...")
    response = requests.post(url, files=files, data=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    if response.status_code == 200:
        job_id = response.json()["job_id"]
        print(f"Job ID: {job_id}")
        
        # Wait for completion
        time.sleep(15)
        
        # Get results
        results_url = f"http://localhost:8000/api/v1/extractions/{job_id}/results"
        results_response = requests.get(results_url)
        
        if results_response.status_code == 200:
            results = results_response.json()
            print(f"\n✅ Object mode test successful!")
            print(f"Icons extracted: {len(results.get('icons', []))}")
            if results.get('gridInfo'):
                print(f"Grid: {results['gridInfo']}")
        else:
            print(f"❌ Failed to get results: {results_response.status_code}")