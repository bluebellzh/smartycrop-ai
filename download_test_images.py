#!/usr/bin/env python3
"""
Download test images for mode testing
"""
import requests
import os
from pathlib import Path

# Test image URLs (using free stock photos)
TEST_IMAGE_URLS = {
    "test_portrait.jpg": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=800&h=800&fit=crop",  # Portrait photo
    "test_object.png": "https://images.unsplash.com/photo-1491553895911-0055eca6402d?w=800&h=800&fit=crop",  # Shoe object
    "test_icons.png": "https://via.placeholder.com/900x900/ffffff/000000.png?text=Grid+3x3+Icons"  # Placeholder for icon grid
}

def download_image(filename, url):
    """Download an image from URL"""
    if Path(filename).exists():
        print(f"✓ {filename} already exists")
        return
    
    print(f"📥 Downloading {filename}...")
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(filename, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"✅ Downloaded {filename}")
    except Exception as e:
        print(f"❌ Failed to download {filename}: {e}")

def main():
    print("📥 Downloading test images...")
    print("=" * 60)
    
    for filename, url in TEST_IMAGE_URLS.items():
        download_image(filename, url)
    
    print("\n✅ Test images ready!")
    print("\nNote: The test_icons.png is just a placeholder.")
    print("For better testing, replace it with an actual grid of icons.")
    print("\nYou can now run: python test_modes.py")

if __name__ == "__main__":
    main()