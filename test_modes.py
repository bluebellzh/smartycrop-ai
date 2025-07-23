#!/usr/bin/env python3
"""
Test script to verify portrait and object modes
"""
import requests
import time
import json
import sys
from pathlib import Path

# API configuration
API_BASE_URL = "http://localhost:8000/api/v1"
API_KEY = None  # Will try to get from env or use anonymous

# Test images - you'll need to provide these
TEST_IMAGES = {
    "portrait": "test_portrait.jpg",  # Image with a person
    "object": "test_object.png",      # Image with an object
    "icon": "test_icons.png"          # Grid of icons
}


def test_extraction_mode(mode, image_path, grid_rows=None, grid_cols=None):
    """Test extraction with specific mode"""
    print(f"\n{'='*60}")
    print(f"Testing {mode.upper()} mode with image: {image_path}")
    print(f"{'='*60}")
    
    # Check if file exists
    if not Path(image_path).exists():
        print(f"❌ Error: Test image not found: {image_path}")
        print(f"   Please create a test image at this path")
        return None
    
    # Prepare the request
    url = f"{API_BASE_URL}/extractions/"
    headers = {}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    
    # Prepare form data
    with open(image_path, 'rb') as f:
        files = {'file': (Path(image_path).name, f, 'image/jpeg')}
        data = {
            'mode': mode,
            'export_formats': 'png'
        }
        
        # Add grid parameters only for icon mode
        if mode == 'icon' and grid_rows and grid_cols:
            data['grid_rows'] = str(grid_rows)
            data['grid_cols'] = str(grid_cols)
            print(f"  Grid: {grid_rows}x{grid_cols}")
        elif mode in ['portrait', 'object']:
            print(f"  Grid: Not applicable (single image processing)")
        
        print(f"\n📤 Submitting {mode} extraction job...")
        
        try:
            response = requests.post(url, headers=headers, files=files, data=data)
            response.raise_for_status()
            
            job_data = response.json()
            job_id = job_data['job_id']
            print(f"✅ Job created: {job_id}")
            
            # Poll for completion
            return poll_job_status(job_id, headers)
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error submitting job: {e}")
            if hasattr(e.response, 'text'):
                print(f"   Response: {e.response.text}")
            return None


def poll_job_status(job_id, headers):
    """Poll job status until completion"""
    url = f"{API_BASE_URL}/extractions/{job_id}"
    max_attempts = 60  # 1 minute timeout
    
    print(f"\n⏳ Polling job status...")
    
    for attempt in range(max_attempts):
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            
            status_data = response.json()
            status = status_data['status']
            progress = status_data.get('progress', 0)
            
            print(f"  Status: {status} | Progress: {progress}%", end='\r')
            
            if status == 'completed':
                print(f"\n✅ Job completed successfully!")
                return get_job_results(job_id, headers)
            elif status == 'failed':
                print(f"\n❌ Job failed: {status_data.get('error', 'Unknown error')}")
                return None
            
            time.sleep(1)
            
        except requests.exceptions.RequestException as e:
            print(f"\n❌ Error polling status: {e}")
            return None
    
    print(f"\n⏱️  Timeout waiting for job completion")
    return None


def get_job_results(job_id, headers):
    """Get job results"""
    url = f"{API_BASE_URL}/extractions/{job_id}/results"
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        results = response.json()
        
        print(f"\n📊 Results:")
        print(f"  Job ID: {results.get('jobId', job_id)}")
        print(f"  Status: {results.get('status', 'completed')}")
        
        # Check if it's icon mode (multiple icons) or single image mode
        if 'icons' in results and results['icons']:
            print(f"  Icons extracted: {len(results['icons'])}")
            print(f"  Grid info: {results.get('gridInfo', {})}")
        elif 'processedImage' in results:
            print(f"  Processed image available")
            print(f"  Image URL: {results['processedImage'].get('url', 'N/A')}")
        
        return results
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error getting results: {e}")
        return None


def main():
    """Run all mode tests"""
    print("🧪 Icon Extractor Mode Testing")
    print("=" * 60)
    
    # Check if API is running
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        response.raise_for_status()
        print("✅ API is healthy")
    except:
        print("❌ API is not responding. Make sure the server is running.")
        print("   Run: docker-compose up")
        return
    
    # Test 1: Portrait mode
    if Path(TEST_IMAGES["portrait"]).exists():
        results = test_extraction_mode("portrait", TEST_IMAGES["portrait"])
        if results:
            print("✅ Portrait mode test passed")
    else:
        print(f"\n⚠️  Skipping portrait test - create image at: {TEST_IMAGES['portrait']}")
    
    # Test 2: Object mode
    if Path(TEST_IMAGES["object"]).exists():
        results = test_extraction_mode("object", TEST_IMAGES["object"])
        if results:
            print("✅ Object mode test passed")
    else:
        print(f"\n⚠️  Skipping object test - create image at: {TEST_IMAGES['object']}")
    
    # Test 3: Icon mode (for comparison)
    if Path(TEST_IMAGES["icon"]).exists():
        results = test_extraction_mode("icon", TEST_IMAGES["icon"], grid_rows=3, grid_cols=3)
        if results:
            print("✅ Icon mode test passed")
    else:
        print(f"\n⚠️  Skipping icon test - create image at: {TEST_IMAGES['icon']}")
    
    print("\n" + "="*60)
    print("🏁 Testing complete!")
    print("\nNote: To test background selection flow:")
    print("1. Use the web UI at http://localhost:3000")
    print("2. Select Portrait or Object mode")
    print("3. Upload an image")
    print("4. After processing, you should see background options")
    print("5. Select a background and apply")


if __name__ == "__main__":
    # Check for API key in environment
    import os
    API_KEY = os.environ.get('ICON_EXTRACTOR_API_KEY')
    
    if not API_KEY:
        print("ℹ️  No API key found, using anonymous access")
    
    main()