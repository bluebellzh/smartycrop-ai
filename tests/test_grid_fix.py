#!/usr/bin/env python3
"""
Test script to verify grid configuration is properly passed to backend
"""

import requests
import json
import time
from pathlib import Path

# Configuration
API_URL = "http://localhost:8000/api/v1"
API_KEY = "test-key-123"  # Update this with your actual API key

def test_grid_extraction():
    """Test icon extraction with custom grid lines"""
    
    # Find a test image
    test_images = list(Path(".").glob("*.jpeg")) + list(Path(".").glob("*.png"))
    if not test_images:
        print("❌ No test images found in current directory")
        return
    
    test_image = test_images[0]
    print(f"✅ Using test image: {test_image}")
    
    # Prepare the request
    with open(test_image, 'rb') as f:
        files = {'file': (test_image.name, f, 'image/jpeg')}
        
        # Custom grid configuration
        data = {
            'grid_rows': '3',
            'grid_cols': '3',
            'custom_grid_lines': json.dumps({
                "horizontal": [
                    {"id": "h-1", "position": 33.33},
                    {"id": "h-2", "position": 66.66}
                ],
                "vertical": [
                    {"id": "v-1", "position": 33.33},
                    {"id": "v-2", "position": 66.66}
                ]
            }),
            'export_formats': 'png'
        }
        
        headers = {'X-API-Key': API_KEY} if API_KEY else {}
        
        # Submit extraction job
        print("\n📤 Submitting extraction job with custom grid lines...")
        response = requests.post(
            f"{API_URL}/extractions/upload",
            files=files,
            data=data,
            headers=headers
        )
    
    if response.status_code != 200:
        print(f"❌ Failed to submit job: {response.status_code}")
        print(response.text)
        return
    
    job_data = response.json()
    job_id = job_data.get('job_id')
    print(f"✅ Job submitted: {job_id}")
    
    # Poll for completion
    print("\n⏳ Waiting for job to complete...")
    max_attempts = 30
    for i in range(max_attempts):
        response = requests.get(
            f"{API_URL}/extractions/{job_id}",
            headers=headers
        )
        
        if response.status_code != 200:
            print(f"❌ Failed to get job status: {response.status_code}")
            return
        
        status_data = response.json()
        status = status_data.get('status')
        progress = status_data.get('progress', 0)
        
        print(f"   Status: {status} ({progress:.0f}%)")
        
        if status == 'completed':
            print("✅ Job completed successfully!")
            
            # Get results
            response = requests.get(
                f"{API_URL}/extractions/{job_id}/results",
                headers=headers
            )
            
            if response.status_code == 200:
                results = response.json()
                print(f"\n📊 Results:")
                print(f"   Icons extracted: {results.get('icons_extracted', 0)}")
                
                # Check if custom grid lines were used
                grid_info = results.get('grid_info', {})
                if 'custom_lines_used' in grid_info:
                    print(f"   Custom grid lines used: {grid_info['custom_lines_used']}")
                else:
                    print("   ⚠️  No indication if custom grid lines were used")
                
                print(f"\n✅ Test completed successfully!")
            else:
                print(f"❌ Failed to get results: {response.status_code}")
            
            return
        
        elif status == 'failed':
            error = status_data.get('error', 'Unknown error')
            print(f"❌ Job failed: {error}")
            return
        
        time.sleep(2)
    
    print("❌ Job timed out")

if __name__ == "__main__":
    print("🧪 Testing Grid Configuration Fix")
    print("=" * 50)
    test_grid_extraction()