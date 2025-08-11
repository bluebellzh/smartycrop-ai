#!/usr/bin/env python3
"""
Test script for style generation endpoint
Tests the /api/v1/styles/generate endpoint with flux_dev model
"""
import asyncio
import aiohttp
import json
import time
import sys
import os
from pathlib import Path

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
TEST_IMAGE_PATH = Path(__file__).parent.parent / "test_data" / "test_portrait.jpg"

# User credentials (you need to have a test user with points)
TEST_EMAIL = os.getenv("TEST_EMAIL", "test@example.com")
TEST_PASSWORD = os.getenv("TEST_PASSWORD", "testpassword123")

async def login(session):
    """Login and get access token"""
    print("🔐 Logging in...")
    
    login_data = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }
    
    async with session.post(
        f"{API_BASE_URL}/api/v1/auth/login",
        json=login_data
    ) as response:
        if response.status != 200:
            text = await response.text()
            print(f"❌ Login failed: {text}")
            return None
        
        data = await response.json()
        token = data.get("access_token")
        print(f"✅ Login successful")
        return token

async def get_available_styles(session, token):
    """Get available styles"""
    print("\n📋 Fetching available styles...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    async with session.get(
        f"{API_BASE_URL}/api/v1/styles/available",
        headers=headers
    ) as response:
        if response.status != 200:
            text = await response.text()
            print(f"❌ Failed to get styles: {text}")
            return None
        
        data = await response.json()
        styles = data.get("styles", [])
        
        print(f"✅ Found {len(styles)} styles:")
        for style in styles:
            print(f"  - {style['code']}: {style['name']} (cost: {style['generation_cost']} points)")
            for template in style.get("templates", []):
                print(f"    • {template['code']}: {template['name']}")
        
        return styles

async def get_available_models(session, token):
    """Get available AI models"""
    print("\n🤖 Fetching available models...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    async with session.get(
        f"{API_BASE_URL}/api/v1/styles/models",
        headers=headers
    ) as response:
        if response.status != 200:
            text = await response.text()
            print(f"❌ Failed to get models: {text}")
            return None
        
        data = await response.json()
        models = data.get("models", [])
        
        print(f"✅ Found {len(models)} models:")
        for model in models:
            premium = "💎" if model.get("is_premium") else "✓"
            print(f"  {premium} {model['code']}: {model['name']} ({model['provider']})")
        
        return models

async def test_style_generation(session, token):
    """Test style generation with flux_dev model"""
    print("\n🎨 Testing style generation...")
    
    # Create a test image if it doesn't exist
    if not TEST_IMAGE_PATH.exists():
        print("⚠️ Test image not found, creating a simple test image...")
        TEST_IMAGE_PATH.parent.mkdir(parents=True, exist_ok=True)
        
        # Create a simple test image using PIL
        try:
            from PIL import Image, ImageDraw
            
            # Create a simple portrait-like image
            img = Image.new('RGB', (512, 512), color='white')
            draw = ImageDraw.Draw(img)
            
            # Draw a simple face
            # Head
            draw.ellipse([156, 100, 356, 300], fill='#FFE0BD', outline='black', width=2)
            # Eyes
            draw.ellipse([200, 180, 230, 210], fill='white', outline='black', width=2)
            draw.ellipse([282, 180, 312, 210], fill='white', outline='black', width=2)
            # Pupils
            draw.ellipse([210, 190, 220, 200], fill='black')
            draw.ellipse([292, 190, 302, 200], fill='black')
            # Nose
            draw.line([(256, 210), (256, 240)], fill='black', width=2)
            # Mouth
            draw.arc([226, 250, 286, 270], start=0, end=180, fill='black', width=2)
            
            img.save(TEST_IMAGE_PATH, 'JPEG', quality=85)
            print(f"✅ Created test image at {TEST_IMAGE_PATH}")
        except ImportError:
            print("❌ PIL not installed. Please install it or provide a test image.")
            return None
    
    # Read the test image
    with open(TEST_IMAGE_PATH, 'rb') as f:
        image_data = f.read()
    
    # Test parameters
    test_cases = [
        {
            "name": "One-line minimal with flux_dev (default)",
            "style_code": "one-line",
            "template_code": "minimal",
            "model_code": "flux_dev",  # Default model
            "custom_prompt": "artistic portrait in continuous line style",
            "model_parameters": {
                "steps": 30,
                "guidanceScale": 8.0
            }
        },
        {
            "name": "Watercolor soft with flux_dev",
            "style_code": "watercolor",
            "template_code": "soft",
            "model_code": "flux_dev",
            "custom_prompt": "dreamy watercolor portrait with soft colors",
            "model_parameters": {
                "steps": 35,
                "strength": 0.6
            }
        },
        {
            "name": "Oil painting impressionist with kontext_dev",
            "style_code": "oil-painting",
            "template_code": "impressionist",
            "model_code": "kontext_dev",
            "custom_prompt": "impressionist oil painting with visible brushstrokes",
            "model_parameters": {
                "steps": 40,
                "CFGScale": 6.0
            }
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"Test {i}/{len(test_cases)}: {test_case['name']}")
        print(f"{'='*60}")
        
        # Prepare form data
        form = aiohttp.FormData()
        form.add_field('file', image_data, filename='test_portrait.jpg', content_type='image/jpeg')
        form.add_field('style_code', test_case['style_code'])
        form.add_field('template_code', test_case.get('template_code', ''))
        form.add_field('model_code', test_case['model_code'])
        form.add_field('custom_prompt', test_case['custom_prompt'])
        
        if test_case.get('model_parameters'):
            form.add_field('model_parameters', json.dumps(test_case['model_parameters']))
        
        headers = {"Authorization": f"Bearer {token}"}
        
        # Submit generation request
        print(f"📤 Submitting generation request...")
        print(f"   Style: {test_case['style_code']}")
        print(f"   Template: {test_case.get('template_code', 'None')}")
        print(f"   Model: {test_case['model_code']}")
        print(f"   Prompt: {test_case['custom_prompt']}")
        
        async with session.post(
            f"{API_BASE_URL}/api/v1/styles/generate",
            data=form,
            headers=headers
        ) as response:
            if response.status != 200:
                text = await response.text()
                print(f"❌ Generation failed: {text}")
                results.append({"test": test_case['name'], "status": "failed", "error": text})
                continue
            
            data = await response.json()
            job_id = data.get("job_id")
            print(f"✅ Job created: {job_id}")
            print(f"   Status: {data.get('status')}")
            print(f"   Cost: {data.get('cost')} points")
            print(f"   Estimated time: {data.get('estimated_time')}s")
        
        # Poll for status
        print(f"\n⏳ Waiting for generation to complete...")
        max_attempts = 30  # 30 seconds timeout
        attempt = 0
        
        while attempt < max_attempts:
            await asyncio.sleep(1)
            
            async with session.get(
                f"{API_BASE_URL}/api/v1/styles/status/{job_id}",
                headers=headers
            ) as response:
                if response.status != 200:
                    print(f"❌ Failed to get status")
                    break
                
                status_data = await response.json()
                status = status_data.get("status")
                
                if status == "completed":
                    print(f"✅ Generation completed in {status_data.get('processing_time_ms')}ms")
                    print(f"   Preview URL: {status_data.get('preview_url')}")
                    print(f"   Result URL: {status_data.get('result_url')}")
                    
                    results.append({
                        "test": test_case['name'],
                        "status": "success",
                        "job_id": job_id,
                        "processing_time_ms": status_data.get('processing_time_ms'),
                        "preview_url": status_data.get('preview_url'),
                        "result_url": status_data.get('result_url')
                    })
                    break
                    
                elif status == "failed":
                    error = status_data.get("error", "Unknown error")
                    print(f"❌ Generation failed: {error}")
                    results.append({
                        "test": test_case['name'],
                        "status": "failed",
                        "error": error
                    })
                    break
                
                else:
                    print(f"   Status: {status}... ({attempt+1}/{max_attempts})")
            
            attempt += 1
        
        if attempt >= max_attempts:
            print(f"⏱️ Timeout waiting for generation")
            results.append({
                "test": test_case['name'],
                "status": "timeout"
            })
    
    # Print summary
    print(f"\n{'='*60}")
    print("📊 Test Summary")
    print(f"{'='*60}")
    
    success_count = sum(1 for r in results if r['status'] == 'success')
    failed_count = sum(1 for r in results if r['status'] == 'failed')
    timeout_count = sum(1 for r in results if r['status'] == 'timeout')
    
    print(f"Total tests: {len(results)}")
    print(f"✅ Successful: {success_count}")
    print(f"❌ Failed: {failed_count}")
    print(f"⏱️ Timeout: {timeout_count}")
    
    print("\nDetailed Results:")
    for result in results:
        if result['status'] == 'success':
            print(f"✅ {result['test']}")
            print(f"   Job ID: {result['job_id']}")
            print(f"   Processing time: {result['processing_time_ms']}ms")
            print(f"   Preview: {result['preview_url']}")
        elif result['status'] == 'failed':
            print(f"❌ {result['test']}")
            print(f"   Error: {result.get('error', 'Unknown')}")
        else:
            print(f"⏱️ {result['test']} - Timeout")
    
    return results

async def test_hd_download(session, token, job_id):
    """Test HD download for a completed job"""
    print(f"\n💎 Testing HD download for job {job_id}...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    async with session.post(
        f"{API_BASE_URL}/api/v1/styles/download-hd/{job_id}",
        headers=headers
    ) as response:
        if response.status == 402:
            print("❌ Insufficient points for HD download")
            return False
        elif response.status != 200:
            text = await response.text()
            print(f"❌ HD download failed: {text}")
            return False
        
        data = await response.json()
        print(f"✅ HD download successful")
        print(f"   Download URL: {data.get('download_url')}")
        print(f"   Filename: {data.get('filename')}")
        print(f"   Cost: {data.get('cost')} points")
        print(f"   Remaining points: {data.get('remaining_points')}")
        return True

async def main():
    """Main test function"""
    print("🚀 Starting Style Generation Test")
    print(f"   API URL: {API_BASE_URL}")
    print(f"   Test Image: {TEST_IMAGE_PATH}")
    
    async with aiohttp.ClientSession() as session:
        # Login
        token = await login(session)
        if not token:
            print("❌ Cannot proceed without authentication")
            return
        
        # Get available styles
        styles = await get_available_styles(session, token)
        
        # Get available models
        models = await get_available_models(session, token)
        
        # Test style generation
        results = await test_style_generation(session, token)
        
        # Test HD download with first successful job
        successful_results = [r for r in results if r['status'] == 'success']
        if successful_results:
            job_id = successful_results[0]['job_id']
            await test_hd_download(session, token, job_id)
    
    print("\n✅ Test completed!")

if __name__ == "__main__":
    # Check if we need to seed data first
    if "--seed" in sys.argv:
        print("🌱 Seeding database first...")
        import subprocess
        result = subprocess.run(
            ["python", Path(__file__).parent / "seed_styles_data.py"],
            capture_output=True,
            text=True
        )
        print(result.stdout)
        if result.returncode != 0:
            print(f"❌ Seeding failed: {result.stderr}")
            sys.exit(1)
    
    # Run the test
    asyncio.run(main())