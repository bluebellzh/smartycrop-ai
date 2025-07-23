#!/usr/bin/env python3
"""
Final test for points deduction
"""
import httpx
import asyncio
import time
from io import BytesIO
from PIL import Image

API_BASE = "http://localhost:8000/api/v1"

async def test_points():
    # Get token
    token = input("Enter your access token: ").strip()
    if not token:
        print("No token provided")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    async with httpx.AsyncClient() as client:
        # Check initial points
        resp = await client.get(f"{API_BASE}/users/me", headers=headers)
        if resp.status_code != 200:
            print(f"Failed to get user: {resp.status_code}")
            return
        
        user = resp.json()
        initial_points = user['points_balance']
        print(f"Initial points: {initial_points}")
        
        # Create test image
        img = Image.new('RGB', (100, 100), color='blue')
        img_bytes = BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        # Submit extraction
        files = {'file': ('test.png', img_bytes, 'image/png')}
        data = {'mode': 'object', 'export_formats': 'png'}
        
        print("\nSubmitting extraction...")
        resp = await client.post(
            f"{API_BASE}/extractions/",
            headers=headers,
            files=files,
            data=data
        )
        
        if resp.status_code != 200:
            print(f"Failed to submit: {resp.status_code} - {resp.text}")
            return
        
        job = resp.json()
        job_id = job['job_id']
        print(f"Job ID: {job_id}")
        
        # Monitor job
        print("\nMonitoring job...")
        for i in range(30):
            await asyncio.sleep(2)
            resp = await client.get(f"{API_BASE}/extractions/{job_id}", headers=headers)
            if resp.status_code == 200:
                status = resp.json()['status']
                print(f"  Status: {status}")
                if status in ['completed', 'failed']:
                    break
        
        # Check final points
        await asyncio.sleep(2)  # Give it time to process
        resp = await client.get(f"{API_BASE}/users/me", headers=headers)
        user = resp.json()
        final_points = user['points_balance']
        
        print(f"\nResults:")
        print(f"  Initial points: {initial_points}")
        print(f"  Final points: {final_points}")
        print(f"  Points deducted: {initial_points - final_points}")
        
        if status == 'completed' and final_points == initial_points - 1:
            print("✅ SUCCESS! Points correctly deducted after completion")
        elif status == 'completed' and final_points == initial_points:
            print("❌ FAILED! Points not deducted after completion")
        else:
            print(f"Status: {status}, Points change: {initial_points - final_points}")

if __name__ == "__main__":
    asyncio.run(test_points())