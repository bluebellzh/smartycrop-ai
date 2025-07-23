#!/usr/bin/env python3
"""
Debug script for 422 error
"""
import httpx
import asyncio
import json
from io import BytesIO
from PIL import Image

API_BASE_URL = "http://localhost:8000/api/v1"


async def test_extraction():
    # Get token from frontend (you'll need to copy this from browser localStorage)
    print("Please get your token from browser console:")
    print("  localStorage.getItem('access_token')")
    print()
    token = input("Paste token here: ").strip()
    
    if not token:
        print("No token provided")
        return
    
    # Create test image
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    # Prepare request
    files = {
        'file': ('test.png', img_bytes, 'image/png')
    }
    data = {
        'mode': 'object',
        'export_formats': 'png'
    }
    
    print("\nSending extraction request...")
    print(f"Headers: Authorization: Bearer {token[:20]}...")
    print(f"Data: {data}")
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE_URL}/extractions/",
            headers={"Authorization": f"Bearer {token}"},
            files=files,
            data=data
        )
        
        print(f"\nResponse status: {response.status_code}")
        print(f"Response headers: {dict(response.headers)}")
        
        try:
            response_data = response.json()
            print(f"Response body: {json.dumps(response_data, indent=2)}")
        except:
            print(f"Response text: {response.text}")
        
        # Also check user info
        print("\n\nChecking user info...")
        user_response = await client.get(
            f"{API_BASE_URL}/users/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if user_response.status_code == 200:
            user_data = user_response.json()
            print(f"User: {user_data['email']}")
            print(f"Points: {user_data['points_balance']}")
            print(f"User ID: {user_data['id']}")
        else:
            print(f"Failed to get user info: {user_response.status_code}")


if __name__ == "__main__":
    asyncio.run(test_extraction())