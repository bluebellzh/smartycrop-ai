#!/usr/bin/env python3
"""
Test script for Icon Extractor Pro backend
Tests all 4 processing modes
"""
import requests
import json
import time
import sys
from pathlib import Path

API_BASE = "http://localhost:8000"

def test_health():
    """Test API health endpoint"""
    print("Testing API health...")
    try:
        response = requests.get(f"{API_BASE}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API is healthy: {data}")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        return False

def create_test_image(filename="test_image.png"):
    """Create a simple test image"""
    from PIL import Image, ImageDraw
    
    # Create a 600x600 image with a grid pattern
    img = Image.new('RGB', (600, 600), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw a 3x3 grid
    for i in range(3):
        for j in range(3):
            x1 = i * 200 + 10
            y1 = j * 200 + 10
            x2 = (i + 1) * 200 - 10
            y2 = (j + 1) * 200 - 10
            
            # Draw colored rectangles
            colors = ['red', 'green', 'blue', 'yellow', 'purple', 'orange', 'pink', 'cyan', 'brown']
            color = colors[i * 3 + j]
            draw.rectangle([x1, y1, x2, y2], fill=color)
    
    img.save(filename)
    print(f"✅ Created test image: {filename}")
    return filename

def test_mode(mode, image_path, **kwargs):
    """Test a specific processing mode"""
    print(f"\n🧪 Testing {mode} mode...")
    
    # Prepare the request
    files = {'file': open(image_path, 'rb')}
    data = {'mode': mode}
    data.update(kwargs)
    
    # Submit job
    print(f"Submitting job with params: {data}")
    response = requests.post(f"{API_BASE}/api/v1/extractions/", files=files, data=data)
    files['file'].close()
    
    if response.status_code != 200:
        print(f"❌ Failed to submit job: {response.status_code} - {response.text}")
        return False
    
    job_data = response.json()
    job_id = job_data['jobId']
    print(f"✅ Job submitted: {job_id}")
    
    # Poll for completion
    print("Waiting for processing...", end="", flush=True)
    for _ in range(30):  # Wait up to 30 seconds
        response = requests.get(f"{API_BASE}/api/v1/extractions/{job_id}")
        if response.status_code == 200:
            status_data = response.json()
            if status_data['status'] == 'completed':
                print("\n✅ Processing completed!")
                
                # Get results
                response = requests.get(f"{API_BASE}/api/v1/extractions/{job_id}/results")
                if response.status_code == 200:
                    results = response.json()
                    print(f"✅ Results retrieved: {results.get('mode')} mode")
                    
                    # Mode-specific validation
                    if mode == 'icon' and 'icons' in results:
                        print(f"  - Found {len(results['icons'])} icons")
                    elif mode in ['portrait', 'object', 'background'] and 'processedImage' in results:
                        print(f"  - Processed image URL: {results['processedImage']['url']}")
                    
                    return True
                else:
                    print(f"❌ Failed to get results: {response.status_code}")
                    return False
            elif status_data['status'] == 'failed':
                print(f"\n❌ Processing failed: {status_data.get('error', 'Unknown error')}")
                return False
        
        print(".", end="", flush=True)
        time.sleep(1)
    
    print("\n❌ Processing timed out")
    return False

def main():
    """Run all tests"""
    print("🚀 Icon Extractor Pro Backend Test Suite")
    print("=" * 50)
    
    # Check if API is running
    if not test_health():
        print("\n⚠️  Please start the API first: ./start-lite.sh")
        sys.exit(1)
    
    # Create test image
    test_image = create_test_image()
    
    # Test all modes
    tests = [
        ("icon", {"grid_rows": 3, "grid_cols": 3}),
        ("portrait", {}),
        ("object", {}),
        ("background", {"background_color": "#438EDB"}),
    ]
    
    results = []
    for mode, params in tests:
        success = test_mode(mode, test_image, **params)
        results.append((mode, success))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    for mode, success in results:
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"  {mode:12} {status}")
    
    # Cleanup
    Path(test_image).unlink()
    
    # Overall result
    all_passed = all(success for _, success in results)
    if all_passed:
        print("\n✅ All tests passed! Backend is ready.")
    else:
        print("\n❌ Some tests failed. Check the logs above.")
        sys.exit(1)

if __name__ == "__main__":
    main()