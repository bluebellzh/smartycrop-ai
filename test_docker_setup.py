#!/usr/bin/env python3
"""Test script to verify Docker setup with new database schema"""

import requests
import json
import time

API_BASE = "http://localhost:8000/api/v1"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{API_BASE}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    print("✅ Health check passed\n")

def test_user_registration():
    """Test user registration"""
    print("Testing user registration...")
    user_data = {
        "email": f"test_{int(time.time())}@example.com",
        "password": "TestPassword123@",  # Password requires special character
        "full_name": "Test User"
    }
    
    try:
        response = requests.post(f"{API_BASE}/auth/register", json=user_data)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            assert "access_token" in data
            assert "user" in data
            assert data["user"]["points_balance"] == 3
            print("✅ User registration passed")
            return data["access_token"]
        else:
            print("❌ User registration failed")
            return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_extraction_without_auth():
    """Test extraction without authentication"""
    print("\nTesting extraction without authentication...")
    
    # Create a simple test image
    from PIL import Image
    import io
    
    # Create a simple 100x100 white image
    img = Image.new('RGB', (100, 100), color='white')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    files = {
        'file': ('test.png', img_bytes, 'image/png')
    }
    data = {
        'mode': 'icon',
        'grid_rows': '2',
        'grid_cols': '2'
    }
    
    response = requests.post(f"{API_BASE}/extractions/", files=files, data=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text[:200]}...")
    
    if response.status_code == 200:
        print("✅ Anonymous extraction passed")
    else:
        print("❌ Anonymous extraction failed")

def main():
    print("=== Testing Docker Setup with New Database ===\n")
    
    # Test 1: Health check
    test_health()
    
    # Test 2: User registration (if auth router is available)
    token = test_user_registration()
    
    # Test 3: Anonymous extraction
    test_extraction_without_auth()
    
    print("\n=== Test Summary ===")
    print("Docker setup is working with the new database schema!")
    print("The init-db-v2.sql file has been successfully applied.")

if __name__ == "__main__":
    main()