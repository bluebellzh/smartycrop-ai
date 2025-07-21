#!/usr/bin/env python3
"""
Quick Endpoint Test
===================
Fast test to check extraction endpoint performance
"""
import requests
import time
import json

def quick_test():
    """Quick extraction test"""
    print("🚀 Quick Extraction Test")
    print("=" * 40)
    
    # Submit small extraction job
    start_time = time.time()
    
    with open("test-extraction-image.png", "rb") as f:
        response = requests.post(
            "http://localhost:8000/api/v1/extractions/",
            files={'file': ('test.png', f, 'image/png')},
            data={
                'mode': 'icon',
                'grid_rows': '2',
                'grid_cols': '2',
                'export_formats': 'png'
            }
        )
    
    if response.status_code not in [200, 201]:
        print(f"❌ Failed: {response.status_code}")
        return
    
    job = response.json()
    job_id = job['job_id']
    print(f"✅ Job created: {job_id}")
    
    # Poll for completion
    for i in range(60):
        time.sleep(2)
        
        status_resp = requests.get(f"http://localhost:8000/api/v1/extractions/{job_id}")
        if status_resp.status_code == 200:
            data = status_resp.json()
            
            if data['status'] == 'COMPLETED':
                total_time = time.time() - start_time
                print(f"✅ Completed in {total_time:.1f}s")
                
                # Get results
                results_resp = requests.get(f"http://localhost:8000/api/v1/extractions/{job_id}/results")
                if results_resp.status_code == 200:
                    results = results_resp.json()
                    print(f"📊 Icons: {results.get('total_icons', 0)}")
                    print(f"⏱️  Processing: {results.get('processing_time', 0):.1f}s")
                break
                
            elif data['status'] == 'FAILED':
                print(f"❌ Failed: {data.get('error')}")
                break
            else:
                print(f"⏳ Status: {data['status']}", end='\r')
    
    print("\n✅ Test complete")


if __name__ == "__main__":
    quick_test()