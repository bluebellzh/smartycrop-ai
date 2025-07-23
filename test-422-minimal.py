#!/usr/bin/env python3
"""
Minimal test to reproduce 422 error
"""
import httpx
import asyncio
from io import BytesIO
from PIL import Image


async def test_extraction():
    # Create minimal test image
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    # First, let's test without auth
    print("Testing extraction without auth...")
    async with httpx.AsyncClient() as client:
        files = {
            'file': ('test.png', img_bytes, 'image/png')
        }
        data = {
            'mode': 'object',
            'export_formats': 'png,svg'
        }
        
        response = await client.post(
            "http://localhost:8000/api/v1/extractions/",
            files=files,
            data=data
        )
        
        print(f"Status: {response.status_code}")
        print(f"Headers: {dict(response.headers)}")
        try:
            print(f"Response: {response.json()}")
        except:
            print(f"Response text: {response.text}")
    
    # Now test with a token
    print("\n\nTesting with auth token...")
    token = input("Enter access token (or press Enter to skip): ").strip()
    
    if token:
        # Reset image bytes
        img_bytes.seek(0)
        
        async with httpx.AsyncClient() as client:
            files = {
                'file': ('test.png', img_bytes, 'image/png')
            }
            data = {
                'mode': 'object',
                'export_formats': 'png,svg'
            }
            
            response = await client.post(
                "http://localhost:8000/api/v1/extractions/",
                headers={"Authorization": f"Bearer {token}"},
                files=files,
                data=data
            )
            
            print(f"Status: {response.status_code}")
            print(f"Headers: {dict(response.headers)}")
            try:
                print(f"Response: {response.json()}")
            except:
                print(f"Response text: {response.text}")


if __name__ == "__main__":
    asyncio.run(test_extraction())