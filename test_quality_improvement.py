#!/usr/bin/env python3
"""Test script to verify improved extraction quality"""

import requests
import time
import json
import io
from PIL import Image, ImageDraw
import numpy as np

API_BASE = "http://localhost:8000/api/v1"

def create_test_image_with_details():
    """Create a test image with fine details and dark elements"""
    # Create a 800x800 image with transparent background
    img = Image.new('RGBA', (800, 800), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    
    # Create 4x4 grid of icons with various characteristics
    cell_size = 200
    icons = []
    
    # Row 1: Icons with fine details
    # Icon 1: Star with thin lines
    for i in range(5):
        angle = i * 72 * np.pi / 180
        x1 = 100 + 80 * np.cos(angle)
        y1 = 100 + 80 * np.sin(angle)
        angle2 = (i * 72 + 36) * np.pi / 180
        x2 = 100 + 30 * np.cos(angle2)
        y2 = 100 + 30 * np.sin(angle2)
        draw.line([(x1, y1), (x2, y2)], fill=(50, 50, 200, 255), width=2)
    
    # Icon 2: Grid pattern with thin lines
    for i in range(0, 200, 20):
        draw.line([(200 + i, 0), (200 + i, 200)], fill=(100, 150, 100, 255), width=1)
        draw.line([(200, i), (400, i)], fill=(100, 150, 100, 255), width=1)
    
    # Icon 3: Circle with gradient-like effect
    for r in range(80, 0, -5):
        alpha = int(255 * (r / 80))
        color = (200, 100, 100, alpha)
        draw.ellipse([(500 - r, 100 - r), (500 + r, 100 + r)], fill=color)
    
    # Icon 4: Text-like small details
    for i in range(10):
        y = 20 + i * 15
        draw.rectangle([(620, y), (780, y + 8)], fill=(80, 80, 80, 255))
    
    # Row 2: Icons with dark elements
    # Icon 5: Dark circle with light center
    draw.ellipse([(20, 220), (180, 380)], fill=(20, 20, 20, 255))
    draw.ellipse([(70, 270), (130, 330)], fill=(200, 200, 200, 255))
    
    # Icon 6: Black square with white details
    draw.rectangle([(220, 220), (380, 380)], fill=(10, 10, 10, 255))
    draw.rectangle([(250, 250), (350, 350)], fill=(255, 255, 255, 255))
    draw.rectangle([(270, 270), (330, 330)], fill=(10, 10, 10, 255))
    
    # Icon 7: Dark gradient
    for i in range(100):
        gray = int(i * 2.5)
        draw.rectangle([(420, 220 + i*1.6), (580, 221 + i*1.6)], fill=(gray, gray, gray, 255))
    
    # Icon 8: Mixed dark and light
    draw.polygon([(620, 220), (780, 220), (700, 380)], fill=(30, 30, 30, 255))
    draw.polygon([(650, 250), (750, 250), (700, 350)], fill=(220, 220, 220, 255))
    
    # Row 3: Icons with transparency
    # Icon 9: Semi-transparent circle
    draw.ellipse([(20, 420), (180, 580)], fill=(100, 100, 200, 128))
    
    # Icon 10: Overlapping transparent shapes
    draw.ellipse([(220, 420), (320, 520)], fill=(255, 0, 0, 100))
    draw.ellipse([(280, 420), (380, 520)], fill=(0, 255, 0, 100))
    draw.ellipse([(250, 480), (350, 580)], fill=(0, 0, 255, 100))
    
    # Icon 11: Gradient transparency
    for i in range(80):
        alpha = int(255 - i * 3)
        draw.rectangle([(420 + i, 420), (580 - i, 580)], outline=(150, 150, 150, alpha))
    
    # Icon 12: Complex shape with anti-aliasing
    points = []
    for i in range(8):
        angle = i * 45 * np.pi / 180
        r = 80 if i % 2 == 0 else 40
        x = 700 + r * np.cos(angle)
        y = 500 + r * np.sin(angle)
        points.append((x, y))
    draw.polygon(points, fill=(200, 150, 100, 255))
    
    # Row 4: Edge cases
    # Icon 13: Very thin lines
    for i in range(20):
        draw.line([(20 + i*8, 620), (20 + i*8, 780)], fill=(100, 100, 100, 255), width=1)
    
    # Icon 14: Small dots pattern
    for x in range(220, 380, 10):
        for y in range(620, 780, 10):
            draw.ellipse([(x-2, y-2), (x+2, y+2)], fill=(150, 150, 150, 255))
    
    # Icon 15: Complex emoji-like shape
    # Face
    draw.ellipse([(440, 640), (560, 760)], fill=(255, 220, 177, 255))
    # Eyes
    draw.ellipse([(460, 670), (480, 690)], fill=(0, 0, 0, 255))
    draw.ellipse([(520, 670), (540, 690)], fill=(0, 0, 0, 255))
    # Smile
    draw.arc([(470, 700), (530, 740)], 0, 180, fill=(0, 0, 0, 255), width=3)
    
    # Icon 16: Nearly white icon
    draw.rectangle([(620, 620), (780, 780)], fill=(245, 245, 245, 255))
    draw.text((650, 680), "ICON", fill=(235, 235, 235, 255))
    
    return img

def test_improved_extraction():
    print("Testing improved icon extraction quality...")
    
    # Create test image with challenging content
    test_image = create_test_image_with_details()
    
    # Save for reference
    test_image.save("/tmp/test_quality_input.png")
    print("Test image saved to /tmp/test_quality_input.png")
    
    # Convert to bytes for upload
    img_buffer = io.BytesIO()
    test_image.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    # Prepare multipart form data
    files = {
        'file': ('test_quality.png', img_buffer, 'image/png')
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
                
                # Download and check a few icons
                if results.get("icons"):
                    print(f"\n4. Checking extracted icon quality...")
                    
                    # Check icons with different characteristics
                    test_icons = [
                        (0, "fine details (star)"),
                        (4, "dark element (black circle)"),
                        (8, "transparency"),
                        (11, "complex anti-aliased shape"),
                        (14, "emoji-like face")
                    ]
                    
                    for idx, description in test_icons:
                        if idx < len(results["icons"]):
                            icon = results["icons"][idx]
                            url = icon["download_url"]
                            print(f"\nIcon {idx+1} ({description}):")
                            print(f"- Name: {icon['name']}")
                            
                            # Download and analyze
                            icon_response = requests.get(url)
                            if icon_response.status_code == 200:
                                icon_img = Image.open(io.BytesIO(icon_response.content))
                                
                                # Check if it has transparency
                                if icon_img.mode == 'RGBA':
                                    # Analyze alpha channel
                                    alpha = np.array(icon_img)[:,:,3]
                                    transparent_pixels = np.sum(alpha == 0)
                                    semi_transparent = np.sum((alpha > 0) & (alpha < 255))
                                    opaque_pixels = np.sum(alpha == 255)
                                    
                                    total = alpha.size
                                    print(f"- Transparency analysis:")
                                    print(f"  - Transparent: {transparent_pixels/total*100:.1f}%")
                                    print(f"  - Semi-transparent: {semi_transparent/total*100:.1f}%")
                                    print(f"  - Opaque: {opaque_pixels/total*100:.1f}%")
                                    
                                    # Check for preserved details
                                    if semi_transparent/total > 0.02:
                                        print("  ✓ Good: Anti-aliasing preserved")
                                    else:
                                        print("  ⚠ Warning: May have lost anti-aliasing")
                                    
                                    # Save for visual inspection
                                    icon_img.save(f"/tmp/extracted_icon_{idx+1}.png")
                
                print("\n✅ Quality test completed!")
                print("Check /tmp/extracted_icon_*.png for visual inspection")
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
    test_improved_extraction()