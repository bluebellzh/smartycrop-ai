#!/usr/bin/env python3
"""Test script to verify the ai_coverage fix"""

import requests
import time
import json

def test_extraction():
    """Test icon extraction to verify ai_coverage field is present"""
    
    # API endpoint
    base_url = "http://localhost/api/v1"
    
    # Test image path
    test_image = "test-image.png"
    
    print("Testing icon extraction with ai_coverage fix...")
    
    try:
        # Create extraction job
        with open(test_image, 'rb') as f:
            files = {'file': f}
            data = {
                'mode': 'icon',
                'grid_rows': 3,
                'grid_cols': 3
            }
            
            response = requests.post(f"{base_url}/extractions/", files=files, data=data)
            
            if response.status_code == 201:
                job_data = response.json()
                job_id = job_data['job_id']
                print(f"✅ Job created successfully: {job_id}")
                
                # Poll for completion
                max_attempts = 30
                for i in range(max_attempts):
                    time.sleep(2)
                    
                    status_response = requests.get(f"{base_url}/extractions/{job_id}")
                    if status_response.status_code == 200:
                        status_data = status_response.json()
                        print(f"   Status: {status_data['status']}")
                        
                        if status_data['status'] == 'COMPLETED':
                            print("✅ Extraction completed successfully!")
                            
                            # Check if result_data contains expected fields
                            if 'result_data' in status_data and status_data['result_data']:
                                result = status_data['result_data']
                                if 'ai_quality_metrics' in result:
                                    metrics = result['ai_quality_metrics']
                                    if 'avg_ai_coverage' in metrics:
                                        print(f"✅ ai_coverage field found: {metrics['avg_ai_coverage']}")
                                        print("✅ Fix verified successfully!")
                                    else:
                                        print("❌ ai_coverage field missing in metrics")
                                else:
                                    print("❌ ai_quality_metrics not found in result")
                            break
                            
                        elif status_data['status'] == 'FAILED':
                            print(f"❌ Job failed: {status_data.get('error_message', 'Unknown error')}")
                            break
                    else:
                        print(f"❌ Failed to get status: {status_response.status_code}")
                        break
                else:
                    print("❌ Timeout waiting for job completion")
                    
            else:
                print(f"❌ Failed to create job: {response.status_code}")
                print(f"   Response: {response.text}")
                
    except Exception as e:
        print(f"❌ Error during test: {e}")

if __name__ == "__main__":
    test_extraction()