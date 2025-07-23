#!/usr/bin/env python3
"""
Test script to verify that points are only deducted after extraction completion
"""
import asyncio
import httpx
import time
import sys
from typing import Optional

API_BASE_URL = "http://localhost:8000/api/v1"

# Test credentials
TEST_EMAIL = "test@example.com"
TEST_PASSWORD = "testpassword123"


async def login() -> Optional[str]:
    """Login and get access token"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE_URL}/auth/login",
            json={"email": TEST_EMAIL, "password": TEST_PASSWORD}
        )
        if response.status_code == 200:
            data = response.json()
            return data["access_token"]
        else:
            print(f"Login failed: {response.status_code} - {response.text}")
            return None


async def get_user_points(token: str) -> Optional[int]:
    """Get current user points balance"""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API_BASE_URL}/users/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        if response.status_code == 200:
            user = response.json()
            return user["points_balance"]
        else:
            print(f"Failed to get user info: {response.status_code}")
            return None


async def submit_extraction(token: str) -> Optional[str]:
    """Submit an extraction job"""
    # Create a simple test image
    from PIL import Image
    import io
    
    img = Image.new('RGB', (200, 200), color='blue')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    async with httpx.AsyncClient() as client:
        files = {
            'file': ('test.png', img_bytes, 'image/png')
        }
        data = {
            'mode': 'object',
            'export_formats': 'png'
        }
        
        response = await client.post(
            f"{API_BASE_URL}/extractions/",
            headers={"Authorization": f"Bearer {token}"},
            files=files,
            data=data
        )
        
        if response.status_code == 200:
            job = response.json()
            return job["job_id"]
        else:
            print(f"Failed to submit extraction: {response.status_code} - {response.text}")
            return None


async def check_job_status(token: str, job_id: str) -> str:
    """Check job status"""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API_BASE_URL}/extractions/{job_id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            job = response.json()
            return job["status"]
        else:
            return "error"


async def main():
    print("Testing points deduction on completion...")
    
    # 1. Login
    print("\n1. Logging in...")
    token = await login()
    if not token:
        print("Failed to login")
        return
    
    # 2. Check initial points
    print("\n2. Checking initial points...")
    initial_points = await get_user_points(token)
    if initial_points is None:
        print("Failed to get initial points")
        return
    print(f"Initial points: {initial_points}")
    
    # 3. Submit extraction
    print("\n3. Submitting extraction job...")
    job_id = await submit_extraction(token)
    if not job_id:
        print("Failed to submit extraction")
        return
    print(f"Job ID: {job_id}")
    
    # 4. Check points immediately after submission
    print("\n4. Checking points immediately after submission...")
    points_after_submit = await get_user_points(token)
    print(f"Points after submission: {points_after_submit}")
    
    if points_after_submit != initial_points:
        print("❌ ERROR: Points were deducted immediately! This should not happen.")
        print(f"   Expected: {initial_points}, Got: {points_after_submit}")
    else:
        print("✅ Good: Points not deducted yet")
    
    # 5. Wait for job completion
    print("\n5. Waiting for job completion...")
    max_attempts = 30
    for i in range(max_attempts):
        status = await check_job_status(token, job_id)
        print(f"   Attempt {i+1}/{max_attempts}: Status = {status}")
        
        if status == "completed":
            print("✅ Job completed!")
            break
        elif status == "failed":
            print("❌ Job failed!")
            break
        
        await asyncio.sleep(2)
    
    # 6. Check final points
    print("\n6. Checking final points...")
    final_points = await get_user_points(token)
    print(f"Final points: {final_points}")
    
    # 7. Verify results
    print("\n7. Results:")
    print(f"   Initial points: {initial_points}")
    print(f"   Points after submission: {points_after_submit}")
    print(f"   Final points: {final_points}")
    
    if status == "completed":
        if final_points == initial_points - 1:
            print("✅ SUCCESS: Points were correctly deducted after completion!")
        else:
            print(f"❌ ERROR: Points not deducted correctly. Expected: {initial_points - 1}, Got: {final_points}")
    elif status == "failed":
        if final_points == initial_points:
            print("✅ SUCCESS: Points were not deducted for failed job!")
        else:
            print(f"❌ ERROR: Points changed for failed job. Expected: {initial_points}, Got: {final_points}")


if __name__ == "__main__":
    # Check if PIL is installed
    try:
        from PIL import Image
    except ImportError:
        print("Please install Pillow: pip install Pillow")
        sys.exit(1)
    
    asyncio.run(main())