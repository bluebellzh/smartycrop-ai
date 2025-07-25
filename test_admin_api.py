#!/usr/bin/env python3
import requests
import json

# First, login as the admin user
login_url = "http://localhost:8000/api/v1/auth/login"
login_data = {
    "email": "ddd@gmail.com",
    "password": "TestPassword123!"
}

print("1. Logging in as admin...")
login_response = requests.post(login_url, json=login_data)
print(f"Login Status: {login_response.status_code}")

if login_response.status_code != 200:
    print(f"Login failed: {login_response.text}")
    exit(1)

auth_data = login_response.json()
print(f"Login successful! User role: {auth_data['user']['role']}")
access_token = auth_data['access_token']

# Now try to access the admin dashboard
dashboard_url = "http://localhost:8000/api/v1/admin/dashboard"
headers = {
    "Authorization": f"Bearer {access_token}"
}

print("\n2. Accessing admin dashboard...")
dashboard_response = requests.get(dashboard_url, headers=headers)
print(f"Dashboard Status: {dashboard_response.status_code}")

if dashboard_response.status_code == 200:
    dashboard_data = dashboard_response.json()
    print(f"Dashboard data retrieved successfully!")
    print(f"Response: {json.dumps(dashboard_data, indent=2)}")
else:
    print(f"Dashboard access failed: {dashboard_response.text}")