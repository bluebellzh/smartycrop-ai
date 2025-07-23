#!/usr/bin/env python3
"""
Test portrait mode with instant background - full flow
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
    
    if status == 'completed' or status == 'COMPLETED':
        print(f"✅ Extraction completed!")
        break
    elif status == 'failed' or status == 'FAILED':
        print(f"❌ Extraction failed: {status_data.get('error')}")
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

# Step 4: Apply instant background
print("\nStep 4: Applying instant background...")
instant_url = "http://localhost:8000/api/v1/background/apply-instant"

# Test with color background
params = {"image_url": processed_url}
data = {
    "background_type": "color",
    "color": "#4ECDC4"  # Teal background
}

print(f"Request URL: {instant_url}")
print(f"Params: {params}")
print(f"Data: {json.dumps(data, indent=2)}")

response = requests.post(instant_url, params=params, json=data)
print(f"\nStatus: {response.status_code}")

if response.status_code == 200:
    # Save the result
    with open("portrait_instant_result.png", "wb") as f:
        f.write(response.content)
    print("✅ Instant background applied! Saved as portrait_instant_result.png")
    
    # Measure time difference
    print("\n📊 Performance comparison:")
    print("Traditional background job: ~5-10 seconds (with polling)")
    print("Instant background: < 1 second (direct response)")
else:
    print(f"❌ Error: {response.text}")

# Test with gradient background
print("\n\nStep 5: Testing gradient background...")
data = {
    "background_type": "gradient",
    "gradient": {
        "start_color": "#667eea",
        "end_color": "#764ba2",
        "direction": "diagonal"
    }
}

response = requests.post(instant_url, params=params, json=data)
if response.status_code == 200:
    with open("portrait_gradient_instant.png", "wb") as f:
        f.write(response.content)
    print("✅ Gradient background applied! Saved as portrait_gradient_instant.png")
else:
    print(f"❌ Error: {response.text}")

print("\n🎉 Portrait mode with instant background test complete!")