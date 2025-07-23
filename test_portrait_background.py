#!/usr/bin/env python3
"""
Test portrait mode with background application
"""
import requests
import time
import json

# Step 1: Submit portrait extraction
print("Step 1: Submitting portrait extraction...")
url = "http://localhost:8000/api/v1/extractions/"

with open("test_portrait.jpg", "rb") as f:
    files = {"file": ("test_portrait.jpg", f, "image/jpeg")}
    data = {
        "mode": "portrait",
        "export_formats": "png"
    }
    
    response = requests.post(url, files=files, data=data)
    print(f"Status: {response.status_code}")
    
    if response.status_code != 200:
        print(f"Error: {response.text}")
        exit(1)
    
    job_data = response.json()
    job_id = job_data['job_id']
    print(f"Job ID: {job_id}")

# Step 2: Wait for completion
print("\nStep 2: Waiting for extraction to complete...")
status_url = f"http://localhost:8000/api/v1/extractions/{job_id}"

for i in range(30):
    response = requests.get(status_url)
    status_data = response.json()
    status = status_data['status']
    
    print(f"Status: {status} | Progress: {status_data.get('progress', 0)}%", end='\r')
    
    if status == 'completed' or status == 'COMPLETED':
        print(f"\n✅ Extraction completed!")
        break
    elif status == 'failed' or status == 'FAILED':
        print(f"\n❌ Extraction failed: {status_data.get('error')}")
        exit(1)
    
    time.sleep(1)

# Step 3: Check if intermediate result exists
print("\nStep 3: Checking job details...")
results_url = f"http://localhost:8000/api/v1/extractions/{job_id}/results"
results_response = requests.get(results_url)

if results_response.status_code == 200:
    results = results_response.json()
    print(f"Icons extracted: {len(results.get('icons', []))}")
    
    # Get the processed image URL
    if results.get('icons') and len(results['icons']) > 0:
        icon = results['icons'][0]
        # Handle different response formats
        if 'downloadUrls' in icon:
            icon_url = icon['downloadUrls']['png']
        elif 'download_urls' in icon:
            icon_url = icon['download_urls']['png']
        elif 'download_url' in icon:
            icon_url = icon['download_url']
        else:
            icon_url = f"/api/v1/storage/local/extractions/{job_id}/icons/icon_0_0.png"
        print(f"Processed image URL: {icon_url}")

# Step 4: Apply background
print("\nStep 4: Applying background...")
background_url = "http://localhost:8000/api/v1/extractions/apply-background"
background_data = {
    "job_id": job_id,
    "background": {
        "background_type": "color",
        "color": "#FF6B6B"  # Red background
    },
    "output_format": "png",
    "quality": 95
}

print(f"Request data: {json.dumps(background_data, indent=2)}")

response = requests.post(
    background_url,
    json=background_data,
    headers={"Content-Type": "application/json"}
)

print(f"Background application status: {response.status_code}")
if response.status_code == 200:
    result = response.json()
    print(f"✅ Background applied successfully!")
    print(f"New job ID: {result.get('job_id')}")
else:
    print(f"❌ Error: {response.text}")