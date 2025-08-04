#!/usr/bin/env python3
"""Quick diagnostic test for admin dashboard"""
import requests
import json
import getpass

BASE_URL = "http://localhost:8000/api/v1"
EMAIL = "crystalzhang@outlook.com"

def test_login_and_dashboard():
    print("1. Testing login...")
    password = getpass.getpass(f"Password for {EMAIL}: ")
    
    # Login
    login_response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"email": EMAIL, "password": password}
    )
    
    if not login_response.ok:
        print(f"❌ Login failed: {login_response.status_code}")
        print(login_response.text)
        return
    
    data = login_response.json()
    token = data["access_token"]
    user = data["user"]
    
    print(f"✅ Logged in as {user['email']} (Role: {user['role']})")
    
    # Test current user endpoint
    print("\n2. Testing /users/me endpoint...")
    me_response = requests.get(
        f"{BASE_URL}/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if me_response.ok:
        print("✅ /users/me endpoint works")
    else:
        print(f"❌ /users/me failed: {me_response.status_code}")
    
    # Test admin dashboard
    print("\n3. Testing admin dashboard...")
    dashboard_response = requests.get(
        f"{BASE_URL}/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    if dashboard_response.ok:
        print("✅ Admin dashboard accessible!")
        data = dashboard_response.json()
        print(f"   - Total users: {data['stats']['total_users']}")
        print(f"   - System health: {data['system_health']['status']}")
    else:
        print(f"❌ Dashboard failed: {dashboard_response.status_code}")
        print(dashboard_response.text)

if __name__ == "__main__":
    test_login_and_dashboard()