#!/usr/bin/env python3
"""
End-to-end test for background application on portrait/object extraction results
"""
import requests
import time
import json
import sys
from typing import Optional, Dict, Any

# Configuration
API_BASE_URL = "http://localhost:8000/api/v1"
TEST_IMAGE_PATH = "portrait.jpeg"  # Make sure this file exists

def print_step(step: str, status: str = ""):
    """Print test step with formatting"""
    print(f"\n{'='*60}")
    print(f"STEP: {step}")
    if status:
        print(f"STATUS: {status}")
    print('='*60)

def test_portrait_extraction():
    """Test portrait mode extraction"""
    print_step("Testing Portrait Mode Extraction")
    
    # Prepare the file
    with open(TEST_IMAGE_PATH, 'rb') as f:
        files = {'file': ('portrait.jpeg', f, 'image/jpeg')}
        data = {
            'mode': 'portrait',
            'export_formats': 'png'
        }
        
        # Submit extraction job
        print("Submitting portrait extraction job...")
        response = requests.post(f"{API_BASE_URL}/extractions/", files=files, data=data)
        
        if response.status_code != 200:
            print(f"ERROR: Failed to create extraction job: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
        job_data = response.json()
        job_id = job_data.get('job_id')
        print(f"Job created: {job_id}")
        
        # Poll for completion
        print("\nPolling for job completion...")
        for i in range(60):
            status_response = requests.get(f"{API_BASE_URL}/extractions/{job_id}")
            if status_response.status_code != 200:
                print(f"ERROR: Failed to get job status: {status_response.status_code}")
                return None
                
            status_data = status_response.json()
            print(f"Attempt {i+1}/60: Status = {status_data.get('status')}")
            
            if status_data.get('status') == 'COMPLETED':
                print("✅ Extraction completed successfully!")
                return job_id
            elif status_data.get('status') == 'FAILED':
                print(f"❌ Extraction failed: {status_data.get('error')}")
                return None
                
            time.sleep(1)
        
        print("❌ Extraction timed out")
        return None

def test_get_results(job_id: str):
    """Get extraction results"""
    print_step("Getting Extraction Results")
    
    response = requests.get(f"{API_BASE_URL}/extractions/{job_id}/results")
    if response.status_code != 200:
        print(f"ERROR: Failed to get results: {response.status_code}")
        print(f"Response: {response.text}")
        return None
        
    results = response.json()
    print(f"Results obtained:")
    print(f"- Status: {results.get('status')}")
    print(f"- Icons extracted: {results.get('icons_extracted', 0)}")
    
    # Get the processed image URL
    if results.get('icons') and len(results['icons']) > 0:
        icon = results['icons'][0]
        image_url = icon.get('download_url')
        print(f"- Processed image URL: {image_url}")
        return image_url
    
    print("ERROR: No processed image found in results")
    return None

def test_background_removal(image_url: str):
    """Test creating a background removal job for the processed image"""
    print_step("Creating Background Removal Job")
    
    data = {
        'image_url': image_url,
        'ai_model': 'u2net',
        'preprocessing': True,
        'postprocessing': True
    }
    
    response = requests.post(f"{API_BASE_URL}/extractions/remove-background", json=data)
    if response.status_code != 200:
        print(f"ERROR: Failed to create background removal job: {response.status_code}")
        print(f"Response: {response.text}")
        return None
        
    job_data = response.json()
    job_id = job_data.get('job_id')
    print(f"Background removal job created: {job_id}")
    
    # Poll for completion
    print("\nPolling for background removal completion...")
    for i in range(30):
        status_response = requests.get(f"{API_BASE_URL}/extractions/{job_id}")
        if status_response.status_code != 200:
            print(f"ERROR: Failed to get job status: {status_response.status_code}")
            return None
            
        status_data = status_response.json()
        print(f"Attempt {i+1}/30: Status = {status_data.get('status')}")
        
        if status_data.get('status') == 'COMPLETED':
            print("✅ Background removal completed successfully!")
            return job_id
        elif status_data.get('status') == 'FAILED':
            print(f"❌ Background removal failed: {status_data.get('error')}")
            return None
            
        time.sleep(1)
    
    print("❌ Background removal timed out")
    return None

def test_apply_background(job_id: str, background_type: str = 'color', color: str = '#FF0000'):
    """Test applying a background"""
    print_step(f"Applying {background_type} Background")
    
    # Prepare background config
    background_config = {
        'background_type': background_type
    }
    
    if background_type == 'color':
        background_config['color'] = color
    elif background_type == 'gradient':
        background_config['gradient'] = {
            'start_color': '#FF0000',
            'end_color': '#0000FF',
            'direction': 'vertical'
        }
    
    data = {
        'job_id': job_id,
        'background': background_config,
        'output_format': 'png',
        'quality': 95
    }
    
    print(f"Sending request with data: {json.dumps(data, indent=2)}")
    
    response = requests.post(f"{API_BASE_URL}/extractions/apply-background", json=data)
    if response.status_code != 200:
        print(f"ERROR: Failed to apply background: {response.status_code}")
        print(f"Response: {response.text}")
        return None
        
    job_data = response.json()
    apply_job_id = job_data.get('job_id')
    print(f"Background application job created: {apply_job_id}")
    
    # Poll for completion
    print("\nPolling for background application completion...")
    for i in range(30):
        status_response = requests.get(f"{API_BASE_URL}/extractions/{apply_job_id}")
        if status_response.status_code != 200:
            print(f"ERROR: Failed to get job status: {status_response.status_code}")
            return None
            
        status_data = status_response.json()
        print(f"Attempt {i+1}/30: Status = {status_data.get('status')}")
        
        if status_data.get('status') == 'COMPLETED':
            print("✅ Background applied successfully!")
            return apply_job_id
        elif status_data.get('status') == 'FAILED':
            print(f"❌ Background application failed: {status_data.get('error')}")
            return None
            
        time.sleep(1)
    
    print("❌ Background application timed out")
    return None

def test_get_final_results(job_id: str):
    """Get final results with applied background"""
    print_step("Getting Final Results")
    
    response = requests.get(f"{API_BASE_URL}/extractions/{job_id}/results")
    if response.status_code != 200:
        print(f"ERROR: Failed to get final results: {response.status_code}")
        print(f"Response: {response.text}")
        return None
        
    results = response.json()
    print(f"Final results obtained:")
    print(f"- Status: {results.get('status')}")
    
    # Check for final image URL
    final_url = None
    if results.get('export_urls', {}).get('png'):
        final_url = results['export_urls']['png']
    elif results.get('final_image_url'):
        final_url = results['final_image_url']
    elif results.get('result_url'):
        final_url = results['result_url']
    
    if final_url:
        print(f"✅ Final image URL: {final_url}")
        
        # Try to download to verify it works
        print("\nVerifying final image can be downloaded...")
        download_response = requests.get(final_url)
        if download_response.status_code == 200:
            print(f"✅ Image downloaded successfully ({len(download_response.content)} bytes)")
            # Save for inspection
            with open('test_final_result.png', 'wb') as f:
                f.write(download_response.content)
            print("✅ Saved as test_final_result.png")
        else:
            print(f"❌ Failed to download image: {download_response.status_code}")
    else:
        print("❌ No final image URL found")
    
    return final_url

def run_full_test():
    """Run the complete end-to-end test"""
    print("\n" + "="*60)
    print("PORTRAIT BACKGROUND APPLICATION - END TO END TEST")
    print("="*60)
    
    # Step 1: Extract portrait
    job_id = test_portrait_extraction()
    if not job_id:
        print("\n❌ TEST FAILED: Portrait extraction failed")
        return False
    
    # Step 2: Get results
    image_url = test_get_results(job_id)
    if not image_url:
        print("\n❌ TEST FAILED: Could not get extraction results")
        return False
    
    # Step 3: Create background removal job
    removal_job_id = test_background_removal(image_url)
    if not removal_job_id:
        print("\n❌ TEST FAILED: Background removal failed")
        return False
    
    # Step 4: Apply color background
    apply_job_id = test_apply_background(removal_job_id, 'color', '#00FF00')
    if not apply_job_id:
        print("\n❌ TEST FAILED: Background application failed")
        return False
    
    # Step 5: Get final results
    final_url = test_get_final_results(apply_job_id)
    if not final_url:
        print("\n❌ TEST FAILED: Could not get final results")
        return False
    
    # Test gradient background too
    print("\n" + "="*60)
    print("Testing gradient background...")
    gradient_job_id = test_apply_background(removal_job_id, 'gradient')
    if gradient_job_id:
        test_get_final_results(gradient_job_id)
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED!")
    print("="*60)
    return True

if __name__ == "__main__":
    # Check if test image exists
    import os
    if not os.path.exists(TEST_IMAGE_PATH):
        print(f"ERROR: Test image '{TEST_IMAGE_PATH}' not found!")
        print("Please ensure you have a portrait.jpeg file in the current directory")
        sys.exit(1)
    
    # Run the test
    success = run_full_test()
    sys.exit(0 if success else 1)