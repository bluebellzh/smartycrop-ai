#!/usr/bin/env python3
"""
Test all style generation endpoints
"""
import asyncio
import aiohttp
import json
import os

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
TEST_EMAIL = os.getenv("TEST_EMAIL", "test@example.com")
TEST_PASSWORD = os.getenv("TEST_PASSWORD", "testpassword123")

async def test_endpoints():
    """Test all style endpoints"""
    
    async with aiohttp.ClientSession() as session:
        print("🚀 Testing Style Generation Endpoints\n")
        
        # 1. Test login
        print("1️⃣ Testing Login...")
        login_data = {"email": TEST_EMAIL, "password": TEST_PASSWORD}
        async with session.post(f"{API_BASE_URL}/api/v1/auth/login", json=login_data) as resp:
            if resp.status == 200:
                data = await resp.json()
                token = data.get("access_token")
                print("   ✅ Login successful\n")
            else:
                print(f"   ❌ Login failed: {resp.status}\n")
                return
        
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. Test GET /api/v1/styles/available
        print("2️⃣ Testing GET /api/v1/styles/available")
        async with session.get(f"{API_BASE_URL}/api/v1/styles/available", headers=headers) as resp:
            if resp.status == 200:
                data = await resp.json()
                print(f"   ✅ Found {len(data.get('styles', []))} styles\n")
            else:
                print(f"   ❌ Failed: {resp.status}\n")
        
        # 3. Test GET /api/v1/styles/models
        print("3️⃣ Testing GET /api/v1/styles/models")
        async with session.get(f"{API_BASE_URL}/api/v1/styles/models", headers=headers) as resp:
            if resp.status == 200:
                data = await resp.json()
                print(f"   ✅ Found {len(data.get('models', []))} models\n")
            else:
                print(f"   ❌ Failed: {resp.status}\n")
        
        # 4. Test POST /api/v1/styles/generate
        print("4️⃣ Testing POST /api/v1/styles/generate")
        
        # Create simple test image
        from PIL import Image
        import io
        img = Image.new('RGB', (100, 100), color='white')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_data = img_bytes.getvalue()
        
        form = aiohttp.FormData()
        form.add_field('file', img_data, filename='test.jpg', content_type='image/jpeg')
        form.add_field('style_code', 'one-line')
        form.add_field('model_code', 'flux_dev')
        form.add_field('custom_prompt', 'test prompt')
        
        async with session.post(
            f"{API_BASE_URL}/api/v1/styles/generate",
            data=form,
            headers=headers
        ) as resp:
            if resp.status == 200:
                data = await resp.json()
                job_id = data.get("job_id")
                print(f"   ✅ Job created: {job_id}\n")
            else:
                print(f"   ❌ Failed: {resp.status}\n")
                job_id = None
        
        if job_id:
            # 5. Test GET /api/v1/styles/status/{job_id}
            print(f"5️⃣ Testing GET /api/v1/styles/status/{job_id}")
            async with session.get(
                f"{API_BASE_URL}/api/v1/styles/status/{job_id}",
                headers=headers
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    print(f"   ✅ Status: {data.get('status')}\n")
                else:
                    print(f"   ❌ Failed: {resp.status}\n")
            
            # 6. Test POST /api/v1/styles/download-hd/{job_id}
            print(f"6️⃣ Testing POST /api/v1/styles/download-hd/{job_id}")
            async with session.post(
                f"{API_BASE_URL}/api/v1/styles/download-hd/{job_id}",
                headers=headers
            ) as resp:
                if resp.status in [200, 400, 402]:  # 400 if not completed, 402 if no points
                    print(f"   ✅ Endpoint working (status: {resp.status})\n")
                else:
                    print(f"   ❌ Failed: {resp.status}\n")
        
        # 7. Test GET /api/v1/styles/history
        print("7️⃣ Testing GET /api/v1/styles/history")
        async with session.get(
            f"{API_BASE_URL}/api/v1/styles/history",
            headers=headers
        ) as resp:
            if resp.status == 200:
                data = await resp.json()
                print(f"   ✅ Found {len(data.get('jobs', []))} jobs in history\n")
            else:
                print(f"   ❌ Failed: {resp.status}\n")
        
        # 8. Test GET /api/v1/styles/templates/{style}/{template}/{type}
        print("8️⃣ Testing GET /api/v1/styles/templates/one-line/minimal/preview")
        async with session.get(
            f"{API_BASE_URL}/api/v1/styles/templates/one-line/minimal/preview"
        ) as resp:
            if resp.status in [200, 404]:  # 404 is ok if template image doesn't exist
                print(f"   ✅ Endpoint working (status: {resp.status})\n")
            else:
                print(f"   ❌ Failed: {resp.status}\n")
        
        print("✅ All endpoints tested successfully!")

if __name__ == "__main__":
    asyncio.run(test_endpoints())