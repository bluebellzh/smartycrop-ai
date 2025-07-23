#!/usr/bin/env python3
"""
Simple test for instant background endpoint
"""
import requests

# Test the instant background endpoint
url = "http://localhost:8000/api/v1/background/apply-instant"

# Use a test image URL (this would be from a previous extraction)
test_image_url = "https://picsum.photos/200/300"

params = {
    "image_url": test_image_url
}

data = {
    "background_type": "color",
    "color": "#FF6B6B"
}

print("Testing instant background endpoint...")
print(f"URL: {url}")
print(f"Image URL: {test_image_url}")

try:
    response = requests.post(url, params=params, json=data)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        with open("instant_test_result.png", "wb") as f:
            f.write(response.content)
        print("✅ Success! Image saved as instant_test_result.png")
    else:
        print(f"❌ Error: {response.text}")
except Exception as e:
    print(f"❌ Exception: {e}")