#!/usr/bin/env python3
"""
Test complete portrait mode flow with instant background application
"""
import requests
import time
import json
import os

# Step 1: Submit portrait extraction
print("Step 1: Submitting portrait extraction...")
url = "http://localhost:8000/api/v1/extractions/"

# Use a test image or create one
test_image = "test_portrait.jpg"
if not os.path.exists(test_image):
    print(f"Creating test image: {test_image}")
    # Download a sample portrait image
    img_url = "https://picsum.photos/400/600"
    img_response = requests.get(img_url)
    with open(test_image, "wb") as f:
        f.write(img_response.content)

with open(test_image, "rb") as f:
    files = {"file": (test_image, f, "image/jpeg")}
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

# Step 3: Get the processed image URL
print("\nStep 3: Getting processed image URL...")
results_url = f"http://localhost:8000/api/v1/extractions/{job_id}/results"
results_response = requests.get(results_url)

if results_response.status_code == 200:
    results = results_response.json()
    print(f"Icons extracted: {len(results.get('icons', []))}")
    
    # Get the processed image URL
    processed_url = None
    if results.get('icons') and len(results['icons']) > 0:
        icon = results['icons'][0]
        # Handle different response formats
        if 'downloadUrls' in icon:
            processed_url = icon['downloadUrls']['png']
        elif 'download_urls' in icon:
            processed_url = icon['download_urls']['png']
        elif 'download_url' in icon:
            processed_url = icon['download_url']
        
        print(f"Processed image URL: {processed_url}")
else:
    print(f"Failed to get results: {results_response.text}")
    exit(1)

# Step 4: Apply instant background
print("\nStep 4: Applying instant background...")
instant_bg_url = "http://localhost:8000/api/v1/background/apply-instant"

# Test different background types
backgrounds = [
    {
        "name": "Red color",
        "data": {
            "background_type": "color",
            "color": "#FF6B6B"
        },
        "output": "portrait_red_bg.png"
    },
    {
        "name": "Gradient",
        "data": {
            "background_type": "gradient",
            "gradient": {
                "start_color": "#667eea",
                "end_color": "#764ba2",
                "direction": "vertical"
            }
        },
        "output": "portrait_gradient_bg.png"
    }
]

for bg in backgrounds:
    print(f"\nTesting {bg['name']} background...")
    
    params = {"image_url": processed_url}
    
    response = requests.post(
        instant_bg_url,
        params=params,
        json=bg['data']
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        # Save the result
        with open(bg['output'], "wb") as f:
            f.write(response.content)
        print(f"✅ Success! Saved as {bg['output']}")
    else:
        print(f"❌ Error: {response.text}")

print("\n🎉 Portrait mode test complete!")
print("Check the following output files:")
for bg in backgrounds:
    print(f"  - {bg['output']}")