#!/usr/bin/env python3
"""
Test script for user management functionality
"""
import requests
import json
import time
from datetime import datetime

API_BASE = "http://localhost:8000/api/v1"

def print_response(response, title="Response"):
    """Pretty print API response"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    print(f"Headers: {dict(response.headers)}")
    try:
        print(f"Body: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Body: {response.text}")
    print(f"{'='*60}\n")

def test_user_registration():
    """Test user registration"""
    print("\n1. Testing User Registration")
    
    # Register a new user
    register_data = {
        "email": f"testuser_{int(time.time())}@example.com",
        "password": "TestPassword123!",
        "full_name": "Test User"
    }
    
    response = requests.post(f"{API_BASE}/auth/register", json=register_data)
    print_response(response, "Registration Response")
    
    if response.status_code == 200:
        data = response.json()
        return data["access_token"], data["refresh_token"], data["user"]
    else:
        print("Registration failed!")
        return None, None, None

def test_user_login(email, password):
    """Test user login"""
    print("\n2. Testing User Login")
    
    login_data = {
        "email": email,
        "password": password
    }
    
    response = requests.post(f"{API_BASE}/auth/login", json=login_data)
    print_response(response, "Login Response")
    
    if response.status_code == 200:
        data = response.json()
        return data["access_token"], data["refresh_token"]
    else:
        print("Login failed!")
        return None, None

def test_user_profile(access_token):
    """Test getting user profile"""
    print("\n3. Testing User Profile")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{API_BASE}/users/me", headers=headers)
    print_response(response, "Profile Response")
    
    return response.status_code == 200

def test_points_balance(access_token):
    """Test getting points balance"""
    print("\n4. Testing Points Balance")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{API_BASE}/users/me/points", headers=headers)
    print_response(response, "Points Balance Response")
    
    return response.status_code == 200

def test_create_api_key(access_token):
    """Test creating an API key"""
    print("\n5. Testing API Key Creation")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    api_key_data = {
        "name": f"Test API Key {datetime.now().strftime('%Y%m%d%H%M%S')}",
        "permissions": ["extract"]
    }
    
    response = requests.post(f"{API_BASE}/users/me/api-keys", 
                           headers=headers, 
                           json=api_key_data)
    print_response(response, "API Key Creation Response")
    
    if response.status_code == 200:
        return response.json()["api_key"]
    else:
        print("API key creation failed!")
        return None

def test_list_api_keys(access_token):
    """Test listing API keys"""
    print("\n6. Testing API Key Listing")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{API_BASE}/users/me/api-keys", headers=headers)
    print_response(response, "API Keys List Response")
    
    return response.status_code == 200

def test_anonymous_extraction():
    """Test anonymous extraction (should be watermarked)"""
    print("\n7. Testing Anonymous Extraction")
    
    # This would normally include file upload
    # For now, just test the endpoint exists
    response = requests.get(f"{API_BASE}/extract")
    print(f"Anonymous extraction endpoint status: {response.status_code}")

def test_token_refresh(refresh_token):
    """Test token refresh"""
    print("\n8. Testing Token Refresh")
    
    refresh_data = {
        "refresh_token": refresh_token
    }
    
    response = requests.post(f"{API_BASE}/auth/refresh", json=refresh_data)
    print_response(response, "Token Refresh Response")
    
    return response.status_code == 200

def main():
    print("Starting User Management Tests")
    print("==============================")
    
    # Test 1: Register a new user
    access_token, refresh_token, user = test_user_registration()
    if not access_token:
        print("Failed to register user. Exiting.")
        return
    
    email = user["email"]
    
    # Test 2: Login with the new user
    test_user_login(email, "TestPassword123!")
    
    # Test 3: Get user profile
    test_user_profile(access_token)
    
    # Test 4: Get points balance
    test_points_balance(access_token)
    
    # Test 5: Create an API key
    api_key = test_create_api_key(access_token)
    
    # Test 6: List API keys
    test_list_api_keys(access_token)
    
    # Test 7: Test anonymous access
    test_anonymous_extraction()
    
    # Test 8: Refresh token
    test_token_refresh(refresh_token)
    
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    print(f"✓ User registered successfully: {email}")
    print(f"✓ Access token obtained: {access_token[:20]}...")
    print(f"✓ Refresh token obtained: {refresh_token[:20]}...")
    if api_key:
        print(f"✓ API key created: {api_key[:20]}...")
    print(f"✓ Initial points balance: {user.get('points_balance', 'Unknown')}")
    print("="*60)

if __name__ == "__main__":
    main()