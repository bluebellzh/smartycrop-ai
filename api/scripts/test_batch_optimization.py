#!/usr/bin/env python3
"""
Test script for optimized Runware batch processing
"""
import asyncio
import time
import sys
import os
from pathlib import Path
from typing import List, Tuple
import base64
from PIL import Image
import io
import random

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.services.runware_batch_service import get_runware_batch_service
from app.core.config import get_settings

settings = get_settings()


def create_test_images(count: int = 10) -> List[Tuple[str, bytes]]:
    """Create test images for batch processing"""
    images = []
    
    for i in range(count):
        # Create a simple test image with random colors
        width, height = 512, 512
        color = (
            random.randint(100, 255),
            random.randint(100, 255),
            random.randint(100, 255)
        )
        
        img = Image.new('RGB', (width, height), color=color)
        
        # Add some text or pattern to make each image unique
        from PIL import ImageDraw
        draw = ImageDraw.Draw(img)
        draw.text((10, 10), f"Test Image {i+1}", fill=(255, 255, 255))
        
        # Convert to bytes
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        images.append((f"test_image_{i+1}", buffer.getvalue()))
    
    return images


async def test_background_removal_batch():
    """Test batch background removal"""
    print("\n" + "="*60)
    print("Testing Batch Background Removal")
    print("="*60)
    
    service = get_runware_batch_service()
    
    # Test different batch sizes
    batch_sizes = [1, 5, 10, 20]
    
    for size in batch_sizes:
        print(f"\n📊 Testing with {size} images...")
        
        # Create test images
        test_images = create_test_images(size)
        
        # Measure time
        start_time = time.time()
        
        try:
            # Process batch
            results = await service.process_background_removal_batch(test_images)
            
            # Calculate statistics
            elapsed_time = time.time() - start_time
            successful = sum(1 for r in results if r.success)
            failed = sum(1 for r in results if not r.success)
            total_cost = sum(r.cost for r in results)
            
            print(f"✅ Completed in {elapsed_time:.2f} seconds")
            print(f"   - Successful: {successful}/{size}")
            print(f"   - Failed: {failed}/{size}")
            print(f"   - Total cost: ${total_cost:.4f}")
            print(f"   - Avg time per image: {elapsed_time/size:.2f}s")
            print(f"   - Images per second: {size/elapsed_time:.2f}")
            
            # Check results
            for i, result in enumerate(results[:3]):  # Show first 3 results
                if result.success:
                    print(f"   - Image {i+1}: ✅ {len(result.image_data)} bytes")
                else:
                    print(f"   - Image {i+1}: ❌ {result.error}")
            
        except Exception as e:
            print(f"❌ Error: {e}")


async def test_style_generation_batch():
    """Test batch style generation"""
    print("\n" + "="*60)
    print("Testing Batch Style Generation")
    print("="*60)
    
    service = get_runware_batch_service()
    
    # Create test images
    test_images = create_test_images(5)
    
    # Prepare style configurations
    style_configs = [
        (img_id, img_data, "stabilityai:1@1", "watercolor painting style", {"strength": 0.8})
        for img_id, img_data in test_images
    ]
    
    print(f"\n📊 Testing style generation with {len(style_configs)} images...")
    
    start_time = time.time()
    
    try:
        # Process batch
        results = await service.process_style_generation_batch(style_configs)
        
        # Calculate statistics
        elapsed_time = time.time() - start_time
        successful = sum(1 for r in results if r.success)
        
        print(f"✅ Completed in {elapsed_time:.2f} seconds")
        print(f"   - Successful: {successful}/{len(style_configs)}")
        print(f"   - Avg time per image: {elapsed_time/len(style_configs):.2f}s")
        
    except Exception as e:
        print(f"❌ Error: {e}")


async def test_two_phase_pipeline():
    """Test two-phase pipeline (background removal + style)"""
    print("\n" + "="*60)
    print("Testing Two-Phase Pipeline (BG Removal + Style)")
    print("="*60)
    
    service = get_runware_batch_service()
    
    # Create test images
    test_images = create_test_images(5)
    
    print(f"\n📊 Testing two-phase pipeline with {len(test_images)} images...")
    
    start_time = time.time()
    
    try:
        # Process through two-phase pipeline
        results = await service.process_two_phase_pipeline(
            test_images,
            style_model="stabilityai:1@1",
            style_prompt="oil painting masterpiece",
            style_params={"strength": 0.9}
        )
        
        # Calculate statistics
        elapsed_time = time.time() - start_time
        successful = sum(1 for r in results if r.success)
        
        print(f"✅ Completed in {elapsed_time:.2f} seconds")
        print(f"   - Successful: {successful}/{len(test_images)}")
        print(f"   - Avg time per image: {elapsed_time/len(test_images):.2f}s")
        
        # Show details for each result
        for i, result in enumerate(results):
            if result.success:
                print(f"   - Image {i+1}: ✅ Final size: {len(result.image_data)} bytes")
            else:
                print(f"   - Image {i+1}: ❌ {result.error}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


async def test_batch_size_optimization():
    """Test optimal batch size calculation"""
    print("\n" + "="*60)
    print("Testing Batch Size Optimization")
    print("="*60)
    
    service = get_runware_batch_service()
    
    test_cases = [
        (5, "high", "High priority - small batch"),
        (50, "normal", "Normal priority - medium batch"),
        (150, "low", "Low priority - large batch"),
        (3, "normal", "Very small batch"),
    ]
    
    for total_items, priority, description in test_cases:
        optimal_size = service.calculate_optimal_batch_size(total_items, priority)
        chunks = (total_items + optimal_size - 1) // optimal_size
        
        print(f"\n📊 {description}:")
        print(f"   - Total items: {total_items}")
        print(f"   - Priority: {priority}")
        print(f"   - Optimal batch size: {optimal_size}")
        print(f"   - Number of API calls: {chunks}")
        print(f"   - Efficiency gain: {total_items/chunks:.1f}x")


async def compare_performance():
    """Compare single vs batch processing performance"""
    print("\n" + "="*60)
    print("Performance Comparison: Single vs Batch Processing")
    print("="*60)
    
    service = get_runware_batch_service()
    
    # Test with 10 images
    test_images = create_test_images(10)
    
    # Test 1: Single processing (batch_size=1)
    print("\n🔄 Single Processing (10 separate API calls):")
    original_batch_size = settings.runware_batch_size
    settings.runware_batch_size = 1
    
    start_time = time.time()
    single_results = []
    
    for img_id, img_data in test_images:
        try:
            results = await service.process_background_removal_batch([(img_id, img_data)])
            single_results.extend(results)
        except Exception as e:
            print(f"Error processing {img_id}: {e}")
    
    single_time = time.time() - start_time
    
    # Test 2: Batch processing
    print("\n⚡ Batch Processing (1 API call for 10 images):")
    settings.runware_batch_size = 10
    
    start_time = time.time()
    batch_results = await service.process_background_removal_batch(test_images)
    batch_time = time.time() - start_time
    
    # Restore original setting
    settings.runware_batch_size = original_batch_size
    
    # Compare results
    print("\n📈 Performance Comparison:")
    print(f"   Single Processing: {single_time:.2f}s")
    print(f"   Batch Processing: {batch_time:.2f}s")
    print(f"   Speed improvement: {single_time/batch_time:.1f}x faster")
    print(f"   Time saved: {single_time - batch_time:.2f}s")
    print(f"   API calls reduced: 10 → 1")


async def main():
    """Run all tests"""
    print("\n🚀 Runware Batch Processing Test Suite")
    print("="*60)
    print(f"Batch Size Configuration:")
    print(f"  - Default: {settings.runware_batch_size}")
    print(f"  - Min: {settings.runware_min_batch_size}")
    print(f"  - Max: {settings.runware_max_batch_size}")
    print(f"  - Retry: {settings.runware_batch_retry_size}")
    print(f"  - Timeout: {settings.runware_batch_timeout}s")
    print(f"  - Enabled: {settings.runware_enable_batch_api}")
    
    if not settings.runware_api_key:
        print("\n❌ Error: RUNWARE_API_KEY not configured")
        print("Please set your Runware API key in the environment variables")
        return
    
    # Run tests
    await test_batch_size_optimization()
    
    # Only run API tests if explicitly requested
    if "--run-api-tests" in sys.argv:
        await test_background_removal_batch()
        await test_style_generation_batch()
        await test_two_phase_pipeline()
        await compare_performance()
    else:
        print("\n💡 To run API tests, use: python test_batch_optimization.py --run-api-tests")
    
    print("\n✅ All tests completed!")


if __name__ == "__main__":
    asyncio.run(main())