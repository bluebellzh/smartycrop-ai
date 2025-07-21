#!/usr/bin/env python3
"""Test script to establish baseline performance for icon extraction"""

import os
import time
import requests
import json
from datetime import datetime

# API configuration
API_URL = "http://localhost:8000/api/v1/extractions/"
API_KEY = os.getenv("API_KEY", "ik_RxUkvP7rZ3Rn-Cre0aFe7FhgBsYhTSoKXvmiYpDUVso")

# Test image with icons on black background
TEST_IMAGE = "/var/folders/53/5fc97xd14n3d9dslzxqv02zr0000gn/T/TemporaryItems/NSIRD_screencaptureui_d03O3E/Screenshot 2025-07-20 at 9.10.35 AM.png"

def test_extraction(grid_size=None, extraction_type="ai_icon"):
    """Test icon extraction and measure performance"""
    
    print(f"\n{'='*50}")
    print(f"Testing {extraction_type} extraction")
    print(f"Grid size: {grid_size or 'auto-detect'}")
    print(f"{'='*50}\n")
    
    # Prepare the request
    headers = {"Authorization": f"Bearer {API_KEY}"}
    
    files = {
        'file': ('test_image.png', open(TEST_IMAGE, 'rb'), 'image/png')
    }
    
    data = {
        'extraction_type': extraction_type,
        'webhook_url': None
    }
    
    if grid_size:
        data['rows'] = grid_size[0]
        data['cols'] = grid_size[1]
    
    # Start timing
    start_time = time.time()
    
    try:
        # Submit extraction request
        print("Submitting extraction request...")
        response = requests.post(API_URL, headers=headers, files=files, data=data)
        
        if response.status_code not in [200, 201]:
            print(f"❌ Failed to submit: {response.status_code}")
            print(response.text)
            return None
            
        extraction_data = response.json()
        extraction_id = extraction_data.get('id') or extraction_data.get('job_id')
        print(f"✅ Extraction ID: {extraction_id}")
        
        # Poll for completion
        print("\nPolling for completion...")
        poll_count = 0
        max_polls = 120  # 2 minutes max
        
        while poll_count < max_polls:
            status_response = requests.get(f"{API_URL}{extraction_id}/", headers=headers)
            
            if status_response.status_code != 200:
                print(f"❌ Failed to get status: {status_response.status_code}")
                return None
                
            status_data = status_response.json()
            current_status = status_data['status']
            
            print(f"\rStatus: {current_status} (poll {poll_count + 1}/{max_polls})", end='', flush=True)
            
            if current_status == 'COMPLETED':
                print("\n✅ Extraction completed!")
                break
            elif current_status == 'FAILED':
                print(f"\n❌ Extraction failed: {status_data.get('error_message', 'Unknown error')}")
                return None
                
            time.sleep(1)
            poll_count += 1
        
        if poll_count >= max_polls:
            print("\n❌ Timeout waiting for extraction")
            return None
            
        # Calculate total time
        total_time = time.time() - start_time
        
        # Get results
        results = status_data.get('results', [])
        icon_count = len(results)
        
        print(f"\n📊 Performance Metrics:")
        print(f"   Total time: {total_time:.2f} seconds")
        print(f"   Icons extracted: {icon_count}")
        print(f"   Time per icon: {total_time/icon_count:.2f} seconds" if icon_count > 0 else "   No icons extracted")
        
        # Check quality - look for black artifacts
        if results:
            print(f"\n🔍 Quality Check:")
            print(f"   First icon URL: {results[0]['icon_url']}")
            print(f"   Position: {results[0]['position']}")
            
        return {
            'extraction_id': extraction_id,
            'total_time': total_time,
            'icon_count': icon_count,
            'time_per_icon': total_time/icon_count if icon_count > 0 else 0,
            'results': results
        }
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return None
    finally:
        files['file'][1].close()

def main():
    """Run baseline tests"""
    
    print("🧪 Icon Extraction Baseline Test")
    print("================================\n")
    
    # Check if API is running
    try:
        health_response = requests.get("http://localhost:8000/api/v1/health")
        if health_response.status_code != 200:
            print("❌ API is not running. Please start with: ./build-docker-safe.sh --production")
            return
    except:
        print("❌ Cannot connect to API. Please start with: ./build-docker-safe.sh --production")
        return
    
    # Test 1: Auto-detect grid
    print("Test 1: Auto-detect grid size")
    result1 = test_extraction()
    
    # Test 2: Explicit 4x3 grid  
    print("\nTest 2: Explicit 4x3 grid")
    result2 = test_extraction(grid_size=(4, 3))
    
    # Summary
    print(f"\n{'='*50}")
    print("📈 Summary")
    print(f"{'='*50}")
    
    if result1:
        print(f"\nAuto-detect: {result1['total_time']:.2f}s for {result1['icon_count']} icons")
        
    if result2:
        print(f"4x3 grid: {result2['total_time']:.2f}s for {result2['icon_count']} icons")
        
    print("\n✅ Baseline established. Ready for optimization.")

if __name__ == "__main__":
    main()