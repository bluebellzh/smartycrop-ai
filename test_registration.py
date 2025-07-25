#!/usr/bin/env python3
import requests
import json

# Test user registration
url = "http://localhost:8000/api/v1/auth/register"
data = {
    "email": "ddd@gmail.com",
    "password": "TestPassword123!",
    "full_name": "Admin User"
}

response = requests.post(url, json=data)
print(f"Status Code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")