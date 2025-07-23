#!/usr/bin/env python3
"""Test portrait mode extraction"""

import requests
import time
import json

# Test image URL
image_url = "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=400"

# Create extraction job
print("Creating portrait extraction job...")
response = requests.post(
    "http://localhost:8000/api/v1/extractions/",
    files={
        "file": ("portrait.jpg", requests.get(image_url).content, "image/jpeg")
    },
    data={
        "mode": "portrait",
        "export_formats": json.dumps(["png", "svg"])
    }
)

if response.status_code in [200, 201]:
    job_data = response.json()
    job_id = job_data.get("jobId") or job_data.get("job_id")
    print(f"✅ Job created: {job_id}")
    
    # Poll for status
    print("Polling for job status...")
    for i in range(30):  # Poll for up to 30 seconds
        status_response = requests.get(f"http://localhost:8000/api/v1/extractions/{job_id}")
        if status_response.status_code == 200:
            status_data = status_response.json()
            print(f"Status: {status_data['status']}")
            
            if status_data['status'] == 'COMPLETED':
                print("✅ Job completed successfully!")
                # Get results
                results_response = requests.get(f"http://localhost:8000/api/v1/extractions/{job_id}/results")
                if results_response.status_code == 200:
                    results = results_response.json()
                    print(f"Results: {json.dumps(results, indent=2)}")
                break
            elif status_data['status'] == 'FAILED':
                print(f"❌ Job failed: {status_data.get('error_message', 'Unknown error')}")
                break
        else:
            print(f"Failed to get status: {status_response.status_code}")
            print(status_response.text)
            
        time.sleep(1)
else:
    print(f"❌ Failed to create job: {response.status_code}")
    print(response.text)