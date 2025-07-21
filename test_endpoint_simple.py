#!/usr/bin/env python3
"""
Simple Endpoint Test
====================
Quick test to verify extraction endpoint is working
"""
import requests
import time
import json

def test_extraction():
    """Test a single extraction"""
    print("🧪 Testing Icon Extraction Endpoint")
    
    # Prepare request
    with open("test-extraction-image.png", "rb") as f:
        files = {'file': ('test.png', f, 'image/png')}
        data = {
            'mode': 'icon',
            'grid_rows': '3',
            'grid_cols': '3',
            'export_formats': 'png'
        }
        
        # Submit job
        print("📤 Submitting extraction job...")
        response = requests.post(
            "http://localhost:8000/api/v1/extractions/",
            files=files,
            data=data
        )
    
    if response.status_code not in [200, 201]:
        print(f"❌ Failed to create job: {response.status_code}")
        print(response.text)
        return
    
    job = response.json()
    job_id = job['job_id']
    print(f"✅ Job created: {job_id}")
    
    # Poll for completion
    print("⏳ Waiting for completion...")
    for i in range(60):  # Max 2 minutes
        time.sleep(2)
        
        # Check status
        status_response = requests.get(
            f"http://localhost:8000/api/v1/extractions/{job_id}"
        )
        
        if status_response.status_code != 200:
            print(f"❌ Failed to get status: {status_response.status_code}")
            break
        
        status_data = status_response.json()
        status = status_data['status']
        progress = status_data.get('progress', 0)
        
        print(f"   Status: {status}, Progress: {progress:.0f}%")
        
        if status == 'COMPLETED':
            print("✅ Extraction completed!")
            
            # Get result details
            result = status_data.get('result')
            if result:
                print(f"📊 Results:")
                print(f"   Total icons: {result.get('total_icons', 0)}")
                print(f"   Processing time: {result.get('processing_time', 0):.2f}s")
                print(f"   Output directory: {result.get('output_directory', 'N/A')}")
                
                icons = result.get('icons', [])
                if icons:
                    print(f"   Sample icons: {[icon.get('name') for icon in icons[:3]]}")
            
            # Download results if available
            download_url = status_data.get('result_url')
            if download_url:
                print(f"📥 Results available at: {download_url}")
            
            break
            
        elif status == 'FAILED':
            print(f"❌ Job failed: {status_data.get('error', 'Unknown error')}")
            break
    else:
        print("⚠️  Timeout waiting for job completion")
    
    print("\n✅ Test complete!")


if __name__ == "__main__":
    test_extraction()