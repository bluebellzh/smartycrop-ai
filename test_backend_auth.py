#!/usr/bin/env python3
"""Test backend authentication"""

import requests
import json
import sys

# Test credentials
email = "test@example.com"
password = "test123"

# Backend URL
base_url = "http://localhost:8000/api/v1"

print("Testing SmartyCrop Backend Authentication")
print("=" * 50)

# Step 1: Test health endpoint (no auth required)
print("\n1. Testing health endpoint...")
try:
    response = requests.get(f"{base_url}/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
except Exception as e:
    print(f"   ERROR: {e}")
    sys.exit(1)

# Step 2: Login
print("\n2. Testing login...")
try:
    login_data = {
        "email": email,
        "password": password
    }
    response = requests.post(f"{base_url}/auth/login", json=login_data)
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        auth_data = response.json()
        access_token = auth_data.get("access_token")
        print(f"   Token: {access_token[:20]}...")
        print(f"   User: {auth_data.get('user', {}).get('email')}")
    else:
        print(f"   Error: {response.text}")
        sys.exit(1)
except Exception as e:
    print(f"   ERROR: {e}")
    sys.exit(1)

# Step 3: Test authenticated endpoint
print("\n3. Testing /users/me endpoint...")
try:
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{base_url}/users/me", headers=headers)
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        user_data = response.json()
        print(f"   User: {user_data.get('email')}")
        print(f"   Points: {user_data.get('points_balance')}")
    else:
        print(f"   Error: {response.text}")
except Exception as e:
    print(f"   ERROR: {e}")

# Step 4: Test payments endpoint
print("\n4. Testing /users/me/payments endpoint...")
try:
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{base_url}/users/me/payments", headers=headers)
    print(f"   Status: {response.status_code}")
    print(f"   Headers: {dict(response.headers)}")
    if response.status_code == 200:
        payments_data = response.json()
        print(f"   Total Payments: {len(payments_data.get('payments', []))}")
        print(f"   Total Spent: ${payments_data.get('total_spent', 0)}")
    else:
        print(f"   Error Response: {response.text}")
        try:
            error_json = response.json()
            print(f"   Error Detail: {error_json}")
        except:
            pass
except Exception as e:
    print(f"   ERROR: {e}")

# Step 5: Test points history endpoint  
print("\n5. Testing /users/me/points endpoint...")
try:
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{base_url}/users/me/points", headers=headers)
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        points_data = response.json()
        print(f"   Balance: {points_data.get('balance')}")
        print(f"   Transactions: {len(points_data.get('transactions', []))}")
    else:
        print(f"   Error: {response.text}")
except Exception as e:
    print(f"   ERROR: {e}")

print("\n" + "=" * 50)
print("Test complete!")