#!/usr/bin/env python3
"""
Test instant background application endpoint
"""
import requests
import json

# Test URL
url = "http://localhost:8000/api/v1/background/apply-instant"

# Test with a local storage path
test_image_url = "/api/v1/storage/local/extractions/test123/icons/icon_0_0.png"

# Test parameters
params = {
    "image_url": test_image_url
}

# Test with color background
data = {
    "background_type": "color",
    "color": "#FF6B6B"
}

print("Testing instant background application...")
print(f"URL: {url}")
print(f"Params: {params}")
print(f"Data: {json.dumps(data, indent=2)}")

try:
    response = requests.post(url, params=params, json=data)
    print(f"\nStatus: {response.status_code}")
    
    if response.status_code == 200:
        # Save the image
        with open("test_instant_result.png", "wb") as f:
            f.write(response.content)
        print("✅ Success! Image saved as test_instant_result.png")
    else:
        print(f"❌ Error: {response.text}")
except Exception as e:
    print(f"❌ Exception: {e}")

# Test with gradient background
print("\n\nTesting with gradient background...")
data = {
    "background_type": "gradient",
    "gradient": {
        "start_color": "#FF6B6B",
        "end_color": "#4ECDC4",
        "direction": "horizontal"
    }
}

try:
    response = requests.post(url, params=params, json=data)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        with open("test_instant_gradient.png", "wb") as f:
            f.write(response.content)
        print("✅ Success! Gradient image saved as test_instant_gradient.png")
    else:
        print(f"❌ Error: {response.text}")
except Exception as e:
    print(f"❌ Exception: {e}")