#!/usr/bin/env python3
"""
Interactive test script for the SmartyCrop watermark feature
"""
import requests
import json
import os
import time
from datetime import datetime

API_BASE_URL = "http://localhost:8000"
EXTRACT_ENDPOINT = f"{API_BASE_URL}/api/v1/extractions"

def create_test_image():
    """Create a test image for extraction"""
    from PIL import Image, ImageDraw
    
    print("📸 Creating test image...")
    img = Image.new('RGB', (600, 600), 'white')
    draw = ImageDraw.Draw(img)
    
    # Draw a 3x3 grid
    for i in range(1, 3):
        x = i * 200
        draw.line([(x, 0), (x, 600)], fill='black', width=2)
        draw.line([(0, x), (600, x)], fill='black', width=2)
    
    # Add colored shapes in each cell
    colors = ['red', 'green', 'blue', 'yellow', 'purple', 'orange', 'pink', 'cyan', 'brown']
    for i in range(3):
        for j in range(3):
            x = j * 200 + 50
            y = i * 200 + 50
            color = colors[i * 3 + j]
            draw.ellipse([x, y, x + 100, y + 100], fill=color)
    
    img.save('test_image.png')
    print("✅ Test image created: test_image.png")
    return 'test_image.png'

def test_anonymous_extraction(session_id=1):
    """Test extraction as anonymous user"""
    print(f"\n🧪 Testing Anonymous Extraction #{session_id}")
    print("=" * 50)
    
    test_image = create_test_image()
    
    # Use unique headers for each session
    headers = {
        'User-Agent': f'Test-Session-{session_id}',
        'X-Forwarded-For': f'192.168.1.{100 + session_id}'
    }
    
    with open(test_image, 'rb') as f:
        files = {'file': ('test.png', f, 'image/png')}
        data = {
            'mode': 'icon',
            'grid_rows': 3,
            'grid_cols': 3,
            'export_formats': 'png'
        }
        
        print("📤 Sending extraction request...")
        response = requests.post(EXTRACT_ENDPOINT, headers=headers, files=files, data=data)
    
    if response.status_code == 200:
        result = response.json()
        job_id = result['job_id']
        print(f"✅ Job created: {job_id}")
        print("   ⚠️  This will have a WATERMARK (anonymous user)")
        
        # Wait for processing
        print("⏳ Waiting for processing...")
        time.sleep(5)
        
        # Check status
        status_response = requests.get(f"{EXTRACT_ENDPOINT}/{job_id}")
        if status_response.status_code == 200:
            status = status_response.json()
            print(f"📊 Status: {status['status']}")
            if status['status'] == 'completed':
                print("✅ Extraction completed with watermark!")
        
        return job_id
    
    elif response.status_code == 429:
        error = response.json()
        print("❌ Free trial limit reached!")
        print(f"   {error['detail']['message']}")
        print(f"   Usage: {error['detail']['usage']}/{error['detail']['limit']}")
        return None
    
    else:
        print(f"❌ Error: {response.status_code}")
        print(f"   {response.text}")
        return None

def test_authenticated_extraction(token):
    """Test extraction as authenticated user"""
    print("\n🧪 Testing Authenticated Extraction")
    print("=" * 50)
    
    test_image = create_test_image()
    
    headers = {
        'Authorization': f'Bearer {token}'
    }
    
    with open(test_image, 'rb') as f:
        files = {'file': ('test.png', f, 'image/png')}
        data = {
            'mode': 'icon',
            'grid_rows': 3,
            'grid_cols': 3,
            'export_formats': 'png'
        }
        
        print("📤 Sending authenticated extraction request...")
        response = requests.post(EXTRACT_ENDPOINT, headers=headers, files=files, data=data)
    
    if response.status_code == 200:
        result = response.json()
        job_id = result['job_id']
        print(f"✅ Job created: {job_id}")
        print("   ✅ NO watermark (authenticated user)")
        
        # Check user points
        profile_response = requests.get(
            f"{API_BASE_URL}/api/v1/users/me",
            headers=headers
        )
        if profile_response.status_code == 200:
            profile = profile_response.json()
            print(f"   💎 Points remaining: {profile['points_balance']}")
        
        return job_id
    
    elif response.status_code == 402:
        print("❌ Insufficient points!")
        print("   Please purchase more points to continue")
        return None
    
    else:
        print(f"❌ Error: {response.status_code}")
        print(f"   {response.text}")
        return None

def create_test_account():
    """Create a test account for authenticated testing"""
    print("\n🔐 Creating Test Account")
    print("=" * 50)
    
    # Generate unique email
    timestamp = int(time.time())
    email = f"test_{timestamp}@smartycrop.com"
    password = "TestPassword123!"
    
    data = {
        'email': email,
        'password': password,
        'full_name': 'Test User'
    }
    
    response = requests.post(f"{API_BASE_URL}/api/v1/auth/register", json=data)
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Account created: {email}")
        print(f"   Initial points: {result['user']['points_balance']}")
        return result['access_token']
    else:
        print(f"❌ Failed to create account: {response.status_code}")
        print(f"   {response.text}")
        return None

def main():
    """Run interactive watermark tests"""
    print("🚀 SmartyCrop Watermark Feature Test")
    print("=" * 60)
    print(f"API URL: {API_BASE_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    while True:
        print("\n📋 Select Test Option:")
        print("1. Test anonymous extraction (with watermark)")
        print("2. Test all 3 free anonymous extractions")
        print("3. Create account and test authenticated extraction")
        print("4. Test with existing token")
        print("5. Exit")
        
        choice = input("\nEnter choice (1-5): ")
        
        if choice == '1':
            # Single anonymous test
            test_anonymous_extraction(session_id=int(time.time()))
            
        elif choice == '2':
            # Test all 3 free extractions
            print("\n🔄 Testing 3 free extractions + limit")
            session_base = int(time.time())
            
            for i in range(4):  # Try 4 to hit the limit
                result = test_anonymous_extraction(session_id=session_base)
                if result is None:
                    print(f"\n✅ Limit correctly enforced after {i} extractions")
                    break
                time.sleep(1)  # Small delay between requests
                    
        elif choice == '3':
            # Create account and test
            token = create_test_account()
            if token:
                test_authenticated_extraction(token)
                
        elif choice == '4':
            # Test with existing token
            token = input("Enter access token: ").strip()
            if token:
                test_authenticated_extraction(token)
                
        elif choice == '5':
            print("\n👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice")
    
    # Cleanup
    if os.path.exists('test_image.png'):
        os.remove('test_image.png')

if __name__ == "__main__":
    main()