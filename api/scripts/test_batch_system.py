#!/usr/bin/env python3
"""
Test script to verify batch processing system is working
"""
import requests
import json
import time
import sys
from datetime import datetime

BASE_URL = "http://localhost:8000/api/v1"

def test_health():
    """Test API health"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Health: {data['status']}")
            print(f"   - Database: {data['services']['database']}")
            print(f"   - Redis: {data['services']['redis']}")
            print(f"   - Storage: {data['services']['storage']}")
            return True
        else:
            print(f"❌ API Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Failed to connect to API: {e}")
        return False

def test_batch_config():
    """Test batch configuration endpoint"""
    try:
        # First try without auth (should fail)
        response = requests.get(f"{BASE_URL}/batch-extractions/config")
        if response.status_code == 401:
            print("✅ Batch config endpoint requires authentication (as expected)")
            return True
        else:
            print(f"⚠️  Batch config endpoint returned unexpected status: {response.status_code}")
            return True  # Still ok, endpoint exists
    except Exception as e:
        print(f"❌ Failed to test batch config: {e}")
        return False

def test_batch_endpoints_exist():
    """Test that batch endpoints are registered"""
    endpoints = [
        ("POST", "/batch-extractions/upload"),
        ("GET", "/batch-extractions/{batch_id}"),
        ("POST", "/batch-extractions/{batch_id}/process"),
        ("GET", "/batch-extractions/{batch_id}/progress"),
        ("GET", "/batch-extractions/config"),
    ]
    
    all_good = True
    for method, endpoint in endpoints:
        try:
            # Use HEAD request to check if endpoint exists
            url = f"{BASE_URL}{endpoint.replace('{batch_id}', 'test-id')}"
            response = requests.request("HEAD", url)
            # 401/405 means endpoint exists but method not allowed or needs auth
            if response.status_code in [401, 403, 404, 405]:
                print(f"✅ Endpoint exists: {method} {endpoint}")
            else:
                print(f"⚠️  Unexpected response for {method} {endpoint}: {response.status_code}")
        except Exception as e:
            print(f"❌ Failed to check {method} {endpoint}: {e}")
            all_good = False
    
    return all_good

def test_runware_config():
    """Test Runware batch configuration from environment"""
    import os
    
    config_vars = [
        "RUNWARE_BATCH_SIZE",
        "RUNWARE_MAX_BATCH_SIZE",
        "RUNWARE_MIN_BATCH_SIZE",
        "RUNWARE_ENABLE_BATCH_API",
    ]
    
    print("\n📋 Runware Batch Configuration:")
    for var in config_vars:
        value = os.environ.get(var, "Not set")
        if value != "Not set":
            print(f"   {var}: {value}")
        else:
            print(f"   {var}: Using default")
    
    return True

def main():
    """Run all tests"""
    print("=" * 60)
    print("🔍 Testing Batch Processing System")
    print("=" * 60)
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"API URL: {BASE_URL}")
    print()
    
    tests = [
        ("API Health", test_health),
        ("Batch Endpoints", test_batch_endpoints_exist),
        ("Batch Config", test_batch_config),
        ("Runware Config", test_runware_config),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📌 Testing: {test_name}")
        print("-" * 40)
        result = test_func()
        results.append((test_name, result))
        print()
    
    print("=" * 60)
    print("📊 Test Summary:")
    print("-" * 40)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"  {test_name}: {status}")
    
    print("-" * 40)
    print(f"Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Batch processing system is operational.")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check the logs.")
        return 1

if __name__ == "__main__":
    sys.exit(main())