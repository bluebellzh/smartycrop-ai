#!/usr/bin/env python3
"""
End-to-End Test for Admin Dashboard
Tests the complete flow from login to dashboard access
"""
import requests
import json
import sys
import time
from datetime import datetime

# Configuration
BACKEND_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3000"
API_BASE = f"{BACKEND_URL}/api/v1"

# Test credentials
ADMIN_EMAIL = "crystalzhang@outlook.com"

class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_header(msg):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{msg}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")

def print_test(msg):
    print(f"\n{Colors.OKBLUE}▶ {msg}{Colors.ENDC}")

def print_success(msg):
    print(f"{Colors.OKGREEN}✓ {msg}{Colors.ENDC}")

def print_error(msg):
    print(f"{Colors.FAIL}✗ {msg}{Colors.ENDC}")

def print_info(msg):
    print(f"{Colors.OKCYAN}ℹ {msg}{Colors.ENDC}")

def print_json(data):
    print(f"{Colors.OKCYAN}{json.dumps(data, indent=2)}{Colors.ENDC}")

def test_backend_health():
    """Test if backend API is running"""
    print_test("Testing backend health endpoint")
    try:
        response = requests.get(f"{API_BASE}/health", timeout=5)
        print_info(f"Status: {response.status_code}")
        if response.ok:
            data = response.json()
            print_success("Backend API is healthy")
            print_json(data)
            return True
        else:
            print_error(f"Backend returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to backend API at port 8000")
        return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def test_frontend_health():
    """Test if frontend is running"""
    print_test("Testing frontend server")
    try:
        response = requests.get(FRONTEND_URL, timeout=5)
        if response.ok:
            print_success("Frontend is running")
            return True
        else:
            print_error(f"Frontend returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to frontend at port 3000")
        return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def test_auth_endpoints():
    """Test authentication endpoints exist"""
    print_test("Testing authentication endpoints")
    
    endpoints = [
        ("POST", f"{API_BASE}/auth/login", "Login endpoint"),
        ("GET", f"{API_BASE}/auth/me", "Current user endpoint"),
        ("POST", f"{API_BASE}/auth/refresh", "Token refresh endpoint")
    ]
    
    all_ok = True
    for method, url, desc in endpoints:
        try:
            if method == "GET":
                response = requests.get(url)
            else:
                response = requests.options(url)
            
            if response.status_code in [200, 401, 405]:
                print_success(f"{desc}: {url}")
            else:
                print_error(f"{desc}: {url} (Status: {response.status_code})")
                all_ok = False
        except Exception as e:
            print_error(f"{desc}: {url} (Error: {e})")
            all_ok = False
    
    return all_ok

def test_admin_login(password=None):
    """Test admin login"""
    print_test(f"Testing admin login for {ADMIN_EMAIL}")
    
    if not password:
        password = input(f"Enter password for {ADMIN_EMAIL}: ")
    
    try:
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={"email": ADMIN_EMAIL, "password": password},
            headers={"Content-Type": "application/json"}
        )
        
        print_info(f"Status: {response.status_code}")
        
        if response.ok:
            data = response.json()
            print_success("Login successful!")
            print_info(f"User: {data['user']['email']}")
            print_info(f"Role: {data['user']['role']}")
            print_info(f"Token length: {len(data['access_token'])}")
            return data['access_token'], data['refresh_token']
        else:
            print_error(f"Login failed: {response.text}")
            return None, None
    except Exception as e:
        print_error(f"Login error: {e}")
        return None, None

def test_current_user(token):
    """Test current user endpoint with token"""
    print_test("Testing current user endpoint with token")
    
    try:
        response = requests.get(
            f"{API_BASE}/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        print_info(f"Status: {response.status_code}")
        
        if response.ok:
            data = response.json()
            print_success("Token is valid!")
            print_json(data)
            return data
        else:
            print_error(f"Token validation failed: {response.text}")
            return None
    except Exception as e:
        print_error(f"Error: {e}")
        return None

def test_admin_dashboard(token):
    """Test admin dashboard endpoint"""
    print_test("Testing admin dashboard endpoint")
    
    try:
        response = requests.get(
            f"{API_BASE}/admin/dashboard",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        print_info(f"Status: {response.status_code}")
        print_info(f"Headers: {dict(response.headers)}")
        
        if response.ok:
            data = response.json()
            print_success("Admin dashboard accessible!")
            print_info(f"Stats: {data.get('stats', {})}")
            print_info(f"Recent users: {len(data.get('recent_users', []))}")
            print_info(f"Recent extractions: {len(data.get('recent_extractions', []))}")
            print_info(f"System health: {data.get('system_health', {})}")
            return True
        else:
            print_error(f"Dashboard access failed: {response.text}")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def test_cors_headers():
    """Test CORS configuration"""
    print_test("Testing CORS headers")
    
    headers = {
        "Origin": "http://localhost:3000",
        "Access-Control-Request-Method": "GET",
        "Access-Control-Request-Headers": "Authorization"
    }
    
    try:
        # Test preflight request
        response = requests.options(
            f"{API_BASE}/admin/dashboard",
            headers=headers
        )
        
        print_info(f"Preflight status: {response.status_code}")
        print_info("CORS headers:")
        cors_headers = {
            k: v for k, v in response.headers.items() 
            if k.lower().startswith('access-control')
        }
        print_json(cors_headers)
        
        if response.status_code == 200:
            print_success("CORS preflight passed")
            return True
        else:
            print_error("CORS preflight failed")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def test_frontend_api_proxy():
    """Test frontend API proxy"""
    print_test("Testing frontend API proxy route")
    
    try:
        response = requests.get(f"{FRONTEND_URL}/api/v1/health")
        print_info(f"Status: {response.status_code}")
        
        if response.ok:
            print_success("Frontend API proxy is working")
            return True
        else:
            print_error(f"Frontend API proxy failed: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {e}")
        return False

def main():
    print_header("Admin Dashboard End-to-End Test")
    print_info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Track test results
    results = {}
    
    # 1. Test backend health
    results['backend_health'] = test_backend_health()
    if not results['backend_health']:
        print_error("\n⚠️  Backend is not running! Start it with: docker compose up -d")
        return
    
    # 2. Test frontend health
    results['frontend_health'] = test_frontend_health()
    if not results['frontend_health']:
        print_error("\n⚠️  Frontend is not running! Start it with: docker compose up -d")
    
    # 3. Test authentication endpoints
    results['auth_endpoints'] = test_auth_endpoints()
    
    # 4. Test CORS
    results['cors'] = test_cors_headers()
    
    # 5. Test admin login
    print_header("Authentication Test")
    access_token, refresh_token = test_admin_login()
    results['login'] = access_token is not None
    
    if not access_token:
        print_error("\n⚠️  Cannot proceed without valid login")
        return
    
    # 6. Test current user with token
    user = test_current_user(access_token)
    results['current_user'] = user is not None
    
    # 7. Test admin dashboard
    results['admin_dashboard'] = test_admin_dashboard(access_token)
    
    # 8. Test frontend proxy
    results['frontend_proxy'] = test_frontend_api_proxy()
    
    # Summary
    print_header("Test Summary")
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test, result in results.items():
        status = f"{Colors.OKGREEN}PASS{Colors.ENDC}" if result else f"{Colors.FAIL}FAIL{Colors.ENDC}"
        print(f"{test.replace('_', ' ').title()}: {status}")
    
    print(f"\n{Colors.BOLD}Total: {passed}/{total} tests passed{Colors.ENDC}")
    
    if passed == total:
        print_success("\n🎉 All tests passed! Admin dashboard should be working.")
    else:
        print_error(f"\n❌ {total - passed} tests failed. Please check the errors above.")

if __name__ == "__main__":
    main()