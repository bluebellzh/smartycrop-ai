#!/usr/bin/env python3
"""
Test script for the new background replacement API endpoints
"""
import requests
import json
import time

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
API_KEY = "your-api-key-here"  # Replace with actual API key

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}


def test_background_removal():
    """Test background removal endpoint"""
    print("1. Testing background removal...")
    
    data = {
        "image_url": "https://example.com/test-image.jpg",  # Replace with actual image URL
        "output_format": "png",
        "quality": 95
    }
    
    response = requests.post(
        f"{BASE_URL}/extractions/remove-background",
        headers=headers,
        json=data
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Background removal job created: {result['job_id']}")
        return result['job_id']
    else:
        print(f"✗ Error: {response.status_code} - {response.text}")
        return None


def check_job_status(job_id):
    """Check job status"""
    print(f"\n2. Checking job status for {job_id}...")
    
    response = requests.get(
        f"{BASE_URL}/extractions/{job_id}",
        headers=headers
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Status: {result['status']}")
        print(f"  Progress: {result.get('progress', 0)}%")
        
        if result.get('intermediate_result_url'):
            print(f"  Preview URL: {result['intermediate_result_url']}")
        
        return result
    else:
        print(f"✗ Error: {response.status_code} - {response.text}")
        return None


def test_background_apply(parent_job_id):
    """Test background apply endpoint"""
    print(f"\n3. Testing background apply for job {parent_job_id}...")
    
    # Test with solid color background
    data = {
        "job_id": parent_job_id,
        "background": {
            "background_type": "color",
            "color": "#FF5733"
        },
        "output_format": "png",
        "quality": 95
    }
    
    response = requests.post(
        f"{BASE_URL}/extractions/apply-background",
        headers=headers,
        json=data
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Background apply job created: {result['job_id']}")
        return result['job_id']
    else:
        print(f"✗ Error: {response.status_code} - {response.text}")
        return None


def test_gradient_background(parent_job_id):
    """Test gradient background"""
    print(f"\n4. Testing gradient background for job {parent_job_id}...")
    
    data = {
        "job_id": parent_job_id,
        "background": {
            "background_type": "gradient",
            "gradient": {
                "start_color": "#FF5733",
                "end_color": "#3498DB",
                "direction": "diagonal"
            }
        },
        "output_format": "jpeg",
        "quality": 90
    }
    
    response = requests.post(
        f"{BASE_URL}/extractions/apply-background",
        headers=headers,
        json=data
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Gradient background job created: {result['job_id']}")
        return result['job_id']
    else:
        print(f"✗ Error: {response.status_code} - {response.text}")
        return None


def test_pattern_background(parent_job_id):
    """Test pattern background"""
    print(f"\n5. Testing pattern background for job {parent_job_id}...")
    
    data = {
        "job_id": parent_job_id,
        "background": {
            "background_type": "pattern",
            "pattern": {
                "pattern_type": "stripes",
                "primary_color": "#FFFFFF",
                "secondary_color": "#CCCCCC",
                "scale": 1.5
            }
        },
        "output_format": "png"
    }
    
    response = requests.post(
        f"{BASE_URL}/extractions/apply-background",
        headers=headers,
        json=data
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✓ Pattern background job created: {result['job_id']}")
        return result['job_id']
    else:
        print(f"✗ Error: {response.status_code} - {response.text}")
        return None


def main():
    """Run all tests"""
    print("=== Testing Background Replacement API ===\n")
    
    # Test 1: Remove background
    removal_job_id = test_background_removal()
    if not removal_job_id:
        print("Failed to create background removal job. Exiting.")
        return
    
    # Wait for processing
    print("\nWaiting for background removal to complete...")
    max_attempts = 30
    for i in range(max_attempts):
        time.sleep(2)
        status = check_job_status(removal_job_id)
        
        if status and status['status'] == 'completed':
            print("✓ Background removal completed!")
            break
        elif status and status['status'] == 'failed':
            print(f"✗ Background removal failed: {status.get('error')}")
            return
    else:
        print("✗ Timeout waiting for background removal")
        return
    
    # Test 2: Apply different backgrounds
    print("\n=== Testing Different Background Types ===")
    
    # Color background
    color_job_id = test_background_apply(removal_job_id)
    
    # Gradient background
    gradient_job_id = test_gradient_background(removal_job_id)
    
    # Pattern background
    pattern_job_id = test_pattern_background(removal_job_id)
    
    # Check final results
    print("\n=== Checking Final Results ===")
    
    jobs_to_check = [
        ("Color", color_job_id),
        ("Gradient", gradient_job_id),
        ("Pattern", pattern_job_id)
    ]
    
    for bg_type, job_id in jobs_to_check:
        if job_id:
            print(f"\nChecking {bg_type} background job...")
            for i in range(10):
                time.sleep(2)
                status = check_job_status(job_id)
                
                if status and status['status'] == 'completed':
                    print(f"✓ {bg_type} background completed!")
                    if status.get('result_url'):
                        print(f"  Result URL: {status['result_url']}")
                    break
                elif status and status['status'] == 'failed':
                    print(f"✗ {bg_type} background failed: {status.get('error')}")
                    break
    
    print("\n=== Test Complete ===")


if __name__ == "__main__":
    main()