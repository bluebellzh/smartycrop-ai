#!/usr/bin/env python3
"""
Test script for the watermarking system with anonymous users
"""
import requests
import json
import os
import time
from pathlib import Path

# Configuration
API_BASE_URL = "http://localhost:8000"
EXTRACT_ENDPOINT = f"{API_BASE_URL}/api/v1/extractions"

# Test image path (you can change this to any test image)
TEST_IMAGE_PATH = "test_grid_image.png"

def test_anonymous_extraction():
    """Test extraction as anonymous user (should get watermarked result)"""
    print("\n🧪 Testing Anonymous User Extraction (Watermarked)")
    print("=" * 50)
    
    # Check if test image exists
    if not os.path.exists(TEST_IMAGE_PATH):
        print(f"❌ Test image not found: {TEST_IMAGE_PATH}")
        print("Please provide a valid test image path")
        return
    
    # Prepare the file
    with open(TEST_IMAGE_PATH, 'rb') as f:
        files = {
            'file': ('test_image.png', f, 'image/png')
        }
        
        # Form data
        data = {
            'mode': 'icon',
            'grid_rows': 2,
            'grid_cols': 2,
            'export_formats': 'png'
        }
        
        # Make request without authentication
        print("📤 Sending extraction request without authentication...")
        response = requests.post(EXTRACT_ENDPOINT, files=files, data=data)
    
    if response.status_code == 200:
        result = response.json()
        job_id = result.get('job_id')
        print(f"✅ Job created successfully: {job_id}")
        print(f"   Status: {result.get('status')}")
        print(f"   This extraction should be watermarked")
        return job_id
    elif response.status_code == 429:
        error = response.json()
        print(f"❌ Rate limit reached: {error.get('detail', {}).get('message')}")
        print(f"   Usage: {error.get('detail', {}).get('usage')}/{error.get('detail', {}).get('limit')}")
        print(f"   Sign up for {error.get('detail', {}).get('signup_bonus')} free credits!")
    else:
        print(f"❌ Request failed: {response.status_code}")
        print(f"   Error: {response.text}")
    
    return None


def test_authenticated_extraction(access_token):
    """Test extraction as authenticated user (should NOT get watermarked)"""
    print("\n🧪 Testing Authenticated User Extraction (No Watermark)")
    print("=" * 50)
    
    # Check if test image exists
    if not os.path.exists(TEST_IMAGE_PATH):
        print(f"❌ Test image not found: {TEST_IMAGE_PATH}")
        return
    
    # Prepare the file
    with open(TEST_IMAGE_PATH, 'rb') as f:
        files = {
            'file': ('test_image.png', f, 'image/png')
        }
        
        # Form data
        data = {
            'mode': 'icon',
            'grid_rows': 2,
            'grid_cols': 2,
            'export_formats': 'png'
        }
        
        # Headers with authentication
        headers = {
            'Authorization': f'Bearer {access_token}'
        }
        
        # Make request with authentication
        print("📤 Sending extraction request with authentication...")
        response = requests.post(EXTRACT_ENDPOINT, files=files, data=data, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        job_id = result.get('job_id')
        print(f"✅ Job created successfully: {job_id}")
        print(f"   Status: {result.get('status')}")
        print(f"   This extraction should NOT be watermarked")
        return job_id
    elif response.status_code == 402:
        print("❌ Insufficient points")
        print("   User needs to purchase more points")
    else:
        print(f"❌ Request failed: {response.status_code}")
        print(f"   Error: {response.text}")
    
    return None


def test_rate_limiting():
    """Test rate limiting for anonymous users"""
    print("\n🧪 Testing Rate Limiting")
    print("=" * 50)
    
    # Make rapid requests to test rate limiting
    print("📤 Making rapid requests to test rate limiting...")
    
    for i in range(12):  # Try to exceed the 10 requests/minute limit
        response = requests.get(f"{API_BASE_URL}/api/v1/health")
        
        if response.status_code == 429:
            error = response.json()
            print(f"\n✅ Rate limit triggered after {i} requests")
            print(f"   Message: {error.get('message')}")
            print(f"   Retry after: {error.get('retry_after')} seconds")
            
            # Check headers
            headers = response.headers
            print(f"   Rate limit headers:")
            print(f"     - X-RateLimit-Limit: {headers.get('X-RateLimit-Limit')}")
            print(f"     - X-RateLimit-Remaining: {headers.get('X-RateLimit-Remaining')}")
            print(f"     - Retry-After: {headers.get('Retry-After')}")
            return
        
        print(f"   Request {i+1}: {response.status_code}")
        time.sleep(0.1)  # Small delay between requests
    
    print("❌ Rate limiting not triggered (might be disabled or limit is higher)")


def test_anonymous_usage_limit():
    """Test the 3 free extractions limit for anonymous users"""
    print("\n🧪 Testing Anonymous Usage Limit (3 free extractions)")
    print("=" * 50)
    
    # Test with a small image to speed up testing
    test_data = {
        'mode': 'icon',
        'grid_rows': 1,
        'grid_cols': 1,
        'export_formats': 'png'
    }
    
    successful_jobs = []
    
    for i in range(5):  # Try to make 5 extractions (should fail after 3)
        print(f"\n📤 Extraction attempt {i+1}...")
        
        # Create a simple test image if needed
        if not os.path.exists(TEST_IMAGE_PATH):
            from PIL import Image
            img = Image.new('RGB', (100, 100), color='red')
            img.save('test_image_temp.png')
            test_file = 'test_image_temp.png'
        else:
            test_file = TEST_IMAGE_PATH
        
        with open(test_file, 'rb') as f:
            files = {'file': ('test.png', f, 'image/png')}
            response = requests.post(EXTRACT_ENDPOINT, files=files, data=test_data)
        
        if response.status_code == 200:
            result = response.json()
            job_id = result.get('job_id')
            successful_jobs.append(job_id)
            print(f"   ✅ Success: Job {job_id} created")
            print(f"   Total successful: {len(successful_jobs)}")
        elif response.status_code == 429:
            error = response.json()
            print(f"   ❌ Limit reached!")
            print(f"   Message: {error.get('detail', {}).get('message')}")
            print(f"   Usage: {error.get('detail', {}).get('usage')}/{error.get('detail', {}).get('limit')}")
            break
        else:
            print(f"   ❌ Error: {response.status_code} - {response.text}")
    
    # Clean up temp file
    if os.path.exists('test_image_temp.png'):
        os.remove('test_image_temp.png')
    
    print(f"\n📊 Summary: {len(successful_jobs)} successful extractions before limit")


def check_job_status(job_id):
    """Check the status of a job"""
    response = requests.get(f"{EXTRACT_ENDPOINT}/{job_id}")
    if response.status_code == 200:
        return response.json()
    return None


def main():
    """Run all tests"""
    print("🚀 SmartyCrop Watermark System Test Suite")
    print("=" * 60)
    print(f"API URL: {API_BASE_URL}")
    print(f"Test Image: {TEST_IMAGE_PATH}")
    
    # Test 1: Anonymous extraction
    anon_job_id = test_anonymous_extraction()
    
    # Test 2: Rate limiting
    test_rate_limiting()
    
    # Test 3: Anonymous usage limit
    test_anonymous_usage_limit()
    
    # Test 4: Authenticated extraction (optional - requires valid token)
    # You can add authentication test here if you have a valid access token
    # authenticated_job_id = test_authenticated_extraction("your_access_token_here")
    
    print("\n✅ All tests completed!")
    print("\nNote: To test authenticated extraction, you need to:")
    print("1. Register a user account")
    print("2. Get an access token")
    print("3. Call test_authenticated_extraction(access_token)")


if __name__ == "__main__":
    main()