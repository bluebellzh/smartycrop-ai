#!/usr/bin/env python3
"""Test script to verify local storage functionality"""

import requests
import time
import json
import io
from PIL import Image
import numpy as np

API_BASE = "http://localhost:8000/api/v1"

def create_test_image():
    """Create a test image with a 4x4 grid of colored squares"""
    # Create a 800x800 image with 4x4 grid of different colors
    img = Image.new('RGB', (800, 800), 'white')
    pixels = img.load()
    
    colors = [
        (255, 0, 0),    # Red
        (0, 255, 0),    # Green  
        (0, 0, 255),    # Blue
        (255, 255, 0),  # Yellow
        (255, 0, 255),  # Magenta
        (0, 255, 255),  # Cyan
        (128, 0, 0),    # Dark red
        (0, 128, 0),    # Dark green
        (0, 0, 128),    # Dark blue
        (128, 128, 0),  # Olive
        (128, 0, 128),  # Purple
        (0, 128, 128),  # Teal
        (192, 192, 192),# Silver
        (128, 128, 128),# Gray
        (255, 165, 0),  # Orange
        (255, 20, 147), # Pink
    ]
    
    # Draw grid
    cell_size = 200
    for i in range(4):
        for j in range(4):
            color = colors[i * 4 + j]
            for x in range(j * cell_size, (j + 1) * cell_size):
                for y in range(i * cell_size, (i + 1) * cell_size):
                    pixels[x, y] = color
    
    # Add grid lines
    grid_color = (64, 64, 64)
    for i in range(1, 4):
        # Vertical lines
        x = i * cell_size
        for y in range(800):
            for dx in range(-1, 2):
                if 0 <= x + dx < 800:
                    pixels[x + dx, y] = grid_color
        # Horizontal lines  
        y = i * cell_size
        for x in range(800):
            for dy in range(-1, 2):
                if 0 <= y + dy < 800:
                    pixels[x, y + dy] = grid_color
    
    return img

def test_extraction_with_local_storage():
    print("Testing icon extraction with local storage...")
    
    # Create test image
    test_image = create_test_image()
    
    # Convert to bytes for upload
    img_buffer = io.BytesIO()
    test_image.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    # Prepare multipart form data
    files = {
        'file': ('test_grid.png', img_buffer, 'image/png')
    }
    
    data = {
        'grid_rows': '4',
        'grid_cols': '4',
        'mode': 'ai',
        'export_formats': 'png'
    }
    
    # Submit extraction job
    print("\n1. Submitting extraction job...")
    response = requests.post(f"{API_BASE}/extractions/", files=files, data=data)
    if response.status_code not in [200, 201]:
        print(f"Failed to create job: {response.status_code}")
        print(response.text)
        return
    
    job_data = response.json()
    job_id = job_data["job_id"]
    print(f"Job created: {job_id}")
    
    # Poll for completion
    print("\n2. Polling for completion...")
    max_attempts = 30
    for i in range(max_attempts):
        response = requests.get(f"{API_BASE}/extractions/{job_id}")
        status_data = response.json()
        status = status_data["status"]
        print(f"Attempt {i+1}: Status = {status}")
        
        if status == "COMPLETED":
            print("\n3. Job completed successfully!")
            
            # Get results
            response = requests.get(f"{API_BASE}/extractions/{job_id}/results")
            if response.status_code == 200:
                results = response.json()
                print(f"\nExtraction Results:")
                print(f"- Icons extracted: {results['icons_extracted']}")
                print(f"- Grid info: {results['grid_info']}")
                
                # Check icon URLs
                if results.get("icons"):
                    print(f"\n4. Checking icon URLs (local storage)...")
                    for icon in results["icons"][:3]:  # Check first 3 icons
                        url = icon["download_url"]
                        print(f"\nIcon: {icon['name']}")
                        print(f"URL: {url}")
                        
                        # Verify the URL points to local storage endpoint
                        if "/storage/local/" in url:
                            print("✓ Using local storage endpoint")
                            
                            # Try to download the icon
                            icon_response = requests.get(url)
                            if icon_response.status_code == 200:
                                print(f"✓ Icon accessible (size: {len(icon_response.content)} bytes)")
                            else:
                                print(f"✗ Failed to download icon: {icon_response.status_code}")
                        else:
                            print("✗ Not using local storage endpoint!")
                
                print("\n✅ Local storage test completed successfully!")
            else:
                print(f"Failed to get results: {response.status_code}")
                print(response.text)
            break
            
        elif status == "FAILED":
            print(f"\n❌ Job failed: {status_data.get('error', 'Unknown error')}")
            break
            
        time.sleep(2)
    else:
        print("\n❌ Job timed out")

if __name__ == "__main__":
    test_extraction_with_local_storage()