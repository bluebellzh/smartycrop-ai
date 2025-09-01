#!/usr/bin/env python3
"""
Test script for batch processing endpoints
"""
import asyncio
import httpx
import json
import base64
from PIL import Image
import io
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.config import get_settings

settings = get_settings()

# Test configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_PREFIX = "/api/v1"
TEST_TOKEN = os.getenv("TEST_AUTH_TOKEN", "")


def create_test_image(name: str = "test.png") -> bytes:
    """Create a test image"""
    img = Image.new('RGB', (100, 100), color=(255, 0, 0))
    
    # Add some text to make it unique
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    draw.text((10, 10), name, fill=(255, 255, 255))
    
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer.getvalue()


async def test_batch_upload():
    """Test batch upload endpoint"""
    print("\n" + "="*60)
    print("Testing Batch Upload Endpoint")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        # Create test images
        files = []
        for i in range(5):
            img_data = create_test_image(f"test_{i}.png")
            files.append(
                ('files', (f'test_{i}.png', img_data, 'image/png'))
            )
        
        # Prepare headers
        headers = {}
        if TEST_TOKEN:
            headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        
        try:
            # Make request
            response = await client.post(
                f"{API_BASE_URL}{API_PREFIX}/batch-extractions/upload",
                files=files,
                data={"mode": "portrait"},
                headers=headers,
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Batch upload successful!")
                print(f"   - Batch ID: {result.get('batch_id')}")
                print(f"   - Status: {result.get('status')}")
                print(f"   - Total Jobs: {result.get('total_jobs')}")
                print(f"   - Points Reserved: {result.get('points_reserved')}")
                return result.get('batch_id')
            elif response.status_code == 401:
                print("❌ Authentication required. Please set TEST_AUTH_TOKEN")
            elif response.status_code == 402:
                print("❌ Insufficient points")
            else:
                print(f"❌ Failed with status {response.status_code}")
                print(f"   Response: {response.text}")
                
        except httpx.ConnectError:
            print(f"❌ Could not connect to API at {API_BASE_URL}")
            print("   Make sure the API server is running")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    return None


async def test_batch_status(batch_id: str):
    """Test batch status endpoint"""
    print("\n" + "="*60)
    print("Testing Batch Status Endpoint")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        headers = {}
        if TEST_TOKEN:
            headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        
        try:
            response = await client.get(
                f"{API_BASE_URL}{API_PREFIX}/batch-extractions/{batch_id}",
                headers=headers
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Batch status retrieved!")
                print(f"   - Status: {result.get('status')}")
                print(f"   - Progress: {result.get('progress')}%")
                print(f"   - Completed: {result.get('completed_jobs')}/{result.get('total_jobs')}")
                print(f"   - Failed: {result.get('failed_jobs')}")
                print(f"   - Mode: {result.get('mode')}")
            elif response.status_code == 404:
                print(f"❌ Batch {batch_id} not found")
            else:
                print(f"❌ Failed with status {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")


async def test_batch_analytics(batch_id: str):
    """Test batch analytics endpoint"""
    print("\n" + "="*60)
    print("Testing Batch Analytics Endpoint")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        headers = {}
        if TEST_TOKEN:
            headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        
        try:
            response = await client.get(
                f"{API_BASE_URL}{API_PREFIX}/batch-extractions/{batch_id}/analytics",
                headers=headers
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Batch analytics retrieved!")
                
                # Show statistics
                stats = result.get('statistics', {})
                print(f"   Statistics:")
                print(f"   - Completion Rate: {stats.get('completion_rate')}%")
                print(f"   - Success Rate: {stats.get('success_rate')}%")
                
                # Show performance
                perf = result.get('performance', {})
                if perf:
                    print(f"   Performance:")
                    print(f"   - Avg Time: {perf.get('average_time_per_image', 0):.2f}s")
                    print(f"   - Min Time: {perf.get('min_processing_time', 0):.2f}s")
                    print(f"   - Max Time: {perf.get('max_processing_time', 0):.2f}s")
                
                # Show cost
                cost = result.get('cost', {})
                if cost:
                    print(f"   Cost:")
                    print(f"   - Points Reserved: {cost.get('points_reserved')}")
                    print(f"   - Points Used: {cost.get('points_used')}")
                    print(f"   - Points Refunded: {cost.get('points_refunded')}")
            else:
                print(f"❌ Failed with status {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")


async def test_batch_style_generation():
    """Test batch style generation endpoint"""
    print("\n" + "="*60)
    print("Testing Batch Style Generation Endpoint")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        # Create test images
        files = []
        for i in range(3):
            img_data = create_test_image(f"style_{i}.png")
            files.append(
                ('files', (f'style_{i}.png', img_data, 'image/png'))
            )
        
        headers = {}
        if TEST_TOKEN:
            headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        
        try:
            response = await client.post(
                f"{API_BASE_URL}{API_PREFIX}/batch-styles/generate",
                files=files,
                data={
                    "style_model": "stabilityai:1@1",
                    "style_prompt": "watercolor painting",
                    "remove_background": "true",
                    "strength": "0.8"
                },
                headers=headers,
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Batch style generation started!")
                print(f"   - Batch ID: {result.get('batch_id')}")
                print(f"   - Mode: {result.get('mode')}")
                print(f"   - Style Model: {result.get('style_model')}")
                print(f"   - Total Images: {result.get('total_images')}")
                return result.get('batch_id')
            elif response.status_code == 401:
                print("❌ Authentication required")
            else:
                print(f"❌ Failed with status {response.status_code}")
                print(f"   Response: {response.text}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    return None


async def test_style_models():
    """Test getting available style models"""
    print("\n" + "="*60)
    print("Testing Style Models Endpoint")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        headers = {}
        if TEST_TOKEN:
            headers["Authorization"] = f"Bearer {TEST_TOKEN}"
        
        try:
            response = await client.get(
                f"{API_BASE_URL}{API_PREFIX}/batch-styles/models",
                headers=headers
            )
            
            if response.status_code == 200:
                result = response.json()
                models = result.get('models', [])
                print(f"✅ Found {len(models)} style models:")
                for model in models[:3]:  # Show first 3
                    print(f"   - {model['name']} ({model['id']})")
                    print(f"     {model['description']}")
            else:
                print(f"❌ Failed with status {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")


async def test_batch_configuration():
    """Test batch configuration settings"""
    print("\n" + "="*60)
    print("Testing Batch Configuration")
    print("="*60)
    
    print("Current Configuration:")
    print(f"  - Batch API Enabled: {settings.runware_enable_batch_api}")
    print(f"  - Default Batch Size: {settings.runware_batch_size}")
    print(f"  - Min Batch Size: {settings.runware_min_batch_size}")
    print(f"  - Max Batch Size: {settings.runware_max_batch_size}")
    print(f"  - Retry Batch Size: {settings.runware_batch_retry_size}")
    print(f"  - Batch Timeout: {settings.runware_batch_timeout}s")
    
    # Test batch size optimization
    from app.services.runware_batch_service import get_runware_batch_service
    service = get_runware_batch_service()
    
    print("\nBatch Size Optimization:")
    test_cases = [
        (5, "high"),
        (20, "normal"),
        (100, "low"),
    ]
    
    for total, priority in test_cases:
        optimal = service.calculate_optimal_batch_size(total, priority)
        chunks = (total + optimal - 1) // optimal
        print(f"  - {total} items ({priority} priority): {optimal} per batch = {chunks} API calls")
    
    print("\n✅ Configuration test completed")


async def main():
    """Run all endpoint tests"""
    print("\n🚀 Batch Processing Endpoint Test Suite")
    print("="*60)
    print(f"API URL: {API_BASE_URL}")
    print(f"Auth Token: {'Set' if TEST_TOKEN else 'Not set (tests may fail)'}")
    
    # Test configuration
    await test_batch_configuration()
    
    # Test style models (doesn't require batch)
    await test_style_models()
    
    # Test batch upload
    batch_id = await test_batch_upload()
    
    if batch_id:
        # Wait a bit for processing to start
        await asyncio.sleep(2)
        
        # Test batch status
        await test_batch_status(batch_id)
        
        # Test batch analytics
        await test_batch_analytics(batch_id)
    
    # Test style generation
    style_batch_id = await test_batch_style_generation()
    
    if style_batch_id:
        await asyncio.sleep(2)
        await test_batch_status(style_batch_id)
    
    print("\n✅ All endpoint tests completed!")
    print("\nNote: For authenticated tests, set TEST_AUTH_TOKEN environment variable")
    print("Example: TEST_AUTH_TOKEN=your_token python test_batch_endpoints.py")


if __name__ == "__main__":
    # Check if API is running
    try:
        response = httpx.get(f"{API_BASE_URL}/api/v1/health")
        if response.status_code != 200:
            print(f"⚠️  API health check failed at {API_BASE_URL}")
    except:
        print(f"⚠️  Cannot connect to API at {API_BASE_URL}")
        print("   Please make sure the API server is running")
        print("   You can start it with: uvicorn app.main:app --reload")
        sys.exit(1)
    
    # Run tests
    asyncio.run(main())