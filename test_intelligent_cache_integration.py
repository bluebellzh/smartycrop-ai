#!/usr/bin/env python3
"""
Test Intelligent Cache Integration
=================================
Tests the complete intelligent cache system with the stateless processing service.
"""
import asyncio
import time
import logging
from pathlib import Path
import json
from PIL import Image

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def test_intelligent_cache_integration():
    """Test intelligent cache with real processing"""
    
    # Import components
    try:
        import sys
        sys.path.append('api')
        from app.services.stateless_processing import StatelessProcessingService
        logger.info("✅ Successfully imported stateless processing service")
    except ImportError as e:
        logger.error(f"❌ Import failed: {e}")
        return
    
    # Check if test image exists
    test_image_path = Path("animal_moods.jpeg")
    if not test_image_path.exists():
        logger.error(f"❌ Test image not found: {test_image_path}")
        return
    
    logger.info(f"🖼️  Found test image: {test_image_path}")
    
    # Load test image
    with open(test_image_path, 'rb') as f:
        image_data = f.read()
    
    logger.info(f"📐 Image size: {len(image_data)} bytes")
    
    # Test configurations
    test_config = {
        "mode": "icon",
        "options": {
            "grid_rows": 3,
            "grid_cols": 3,
            "quality": "balanced",
            "grid_spacing": 2,
            "grid_padding": 5
        }
    }
    
    async with StatelessProcessingService() as service:
        logger.info(f"\n{'='*80}")
        logger.info("🧠 INTELLIGENT CACHE INTEGRATION TEST")
        logger.info(f"{'='*80}")
        
        # Progress callback
        async def progress_callback(progress, message):
            logger.info(f"📊 Progress: {progress}% - {message}")
        
        # Test 1: First request (cache miss)
        logger.info(f"\n🔥 TEST 1: First Request (Cache Miss)")
        logger.info(f"{'─'*40}")
        
        start_time = time.time()
        try:
            result1 = await service.process_image(
                file_data=image_data,
                mode=test_config["mode"],
                options=test_config["options"],
                progress_callback=progress_callback
            )
            first_request_time = time.time() - start_time
            
            logger.info(f"✅ First request completed: {first_request_time:.2f}s")
            logger.info(f"📊 Icons extracted: {len(result1.get('icons', []))}")
            
        except Exception as e:
            logger.error(f"❌ First request failed: {e}")
            import traceback
            traceback.print_exc()
            return
        
        # Test 2: Second request (cache hit)
        logger.info(f"\n🚀 TEST 2: Second Request (Cache Hit)")
        logger.info(f"{'─'*40}")
        
        start_time = time.time()
        try:
            result2 = await service.process_image(
                file_data=image_data,
                mode=test_config["mode"],
                options=test_config["options"],
                progress_callback=progress_callback
            )
            second_request_time = time.time() - start_time
            
            logger.info(f"✅ Second request completed: {second_request_time:.2f}s")
            logger.info(f"📊 Icons extracted: {len(result2.get('icons', []))}")
            
        except Exception as e:
            logger.error(f"❌ Second request failed: {e}")
            import traceback
            traceback.print_exc()
            return
        
        # Test 3: Third request with different options (cache miss)
        logger.info(f"\n🔄 TEST 3: Different Options (Cache Miss)")
        logger.info(f"{'─'*40}")
        
        different_options = test_config["options"].copy()
        different_options["grid_rows"] = 4
        different_options["grid_cols"] = 4
        
        start_time = time.time()
        try:
            result3 = await service.process_image(
                file_data=image_data,
                mode=test_config["mode"],
                options=different_options,
                progress_callback=progress_callback
            )
            third_request_time = time.time() - start_time
            
            logger.info(f"✅ Third request completed: {third_request_time:.2f}s")
            logger.info(f"📊 Icons extracted: {len(result3.get('icons', []))}")
            
        except Exception as e:
            logger.error(f"❌ Third request failed: {e}")
            import traceback
            traceback.print_exc()
            return
        
        # Test 4: Repeat third request (cache hit)
        logger.info(f"\n⚡ TEST 4: Repeat Different Options (Cache Hit)")
        logger.info(f"{'─'*40}")
        
        start_time = time.time()
        try:
            result4 = await service.process_image(
                file_data=image_data,
                mode=test_config["mode"],
                options=different_options,
                progress_callback=progress_callback
            )
            fourth_request_time = time.time() - start_time
            
            logger.info(f"✅ Fourth request completed: {fourth_request_time:.2f}s")
            logger.info(f"📊 Icons extracted: {len(result4.get('icons', []))}")
            
        except Exception as e:
            logger.error(f"❌ Fourth request failed: {e}")
            import traceback
            traceback.print_exc()
            return
        
        # Get cache statistics
        logger.info(f"\n📊 CACHE STATISTICS")
        logger.info(f"{'─'*40}")
        
        try:
            cache_stats = await service.get_cache_stats()
            logger.info(f"🧠 Intelligent Cache:")
            
            intel_cache = cache_stats.get("intelligent_cache", {})
            logger.info(f"   Hit Rate: {intel_cache.get('hit_rate_percent', 0):.1f}%")
            logger.info(f"   Total Requests: {intel_cache.get('total_requests', 0)}")
            logger.info(f"   Cache Hits: {intel_cache.get('cache_hits', 0)}")
            logger.info(f"   L1 Hits: {intel_cache.get('l1_hits', 0)}")
            logger.info(f"   L2 Hits: {intel_cache.get('l2_hits', 0)}")
            logger.info(f"   L3 Hits: {intel_cache.get('l3_hits', 0)}")
            logger.info(f"   Memory Usage: {intel_cache.get('l1_memory_usage_mb', 0):.1f}MB")
            logger.info(f"   Time Saved: {intel_cache.get('total_time_saved_seconds', 0):.1f}s")
            
            popular_patterns = intel_cache.get('popular_patterns', {})
            if popular_patterns:
                logger.info(f"   Popular Patterns:")
                for pattern, count in popular_patterns.items():
                    logger.info(f"     • {pattern}: {count} times")
            
        except Exception as e:
            logger.error(f"❌ Failed to get cache stats: {e}")
        
        # Performance analysis
        logger.info(f"\n🚀 PERFORMANCE ANALYSIS")
        logger.info(f"{'─'*40}")
        
        if second_request_time > 0:
            cache_speedup = first_request_time / second_request_time
            time_saved = first_request_time - second_request_time
            
            logger.info(f"📊 First Request (Miss): {first_request_time:.2f}s")
            logger.info(f"📊 Second Request (Hit): {second_request_time:.2f}s")
            logger.info(f"🚀 Cache Speedup: {cache_speedup:.1f}x faster")
            logger.info(f"⏱️  Time Saved: {time_saved:.2f}s")
            
            if cache_speedup > 5:
                logger.info(f"🎉 EXCELLENT cache performance!")
            elif cache_speedup > 2:
                logger.info(f"✅ GOOD cache performance!")
            else:
                logger.info(f"⚠️  Cache performance could be improved")
        
        if fourth_request_time > 0:
            cache_speedup_2 = third_request_time / fourth_request_time
            time_saved_2 = third_request_time - fourth_request_time
            
            logger.info(f"📊 Third Request (Miss): {third_request_time:.2f}s")
            logger.info(f"📊 Fourth Request (Hit): {fourth_request_time:.2f}s")
            logger.info(f"🚀 Cache Speedup 2: {cache_speedup_2:.1f}x faster")
            logger.info(f"⏱️  Time Saved 2: {time_saved_2:.2f}s")
        
        # Save sample results
        sample_dir = Path("intelligent_cache_samples")
        sample_dir.mkdir(exist_ok=True)
        
        logger.info(f"\n💾 SAVING SAMPLES")
        logger.info(f"{'─'*40}")
        
        # Save first result
        if result1.get("files"):
            sample_count = 0
            for filename, file_data in result1["files"].items():
                if filename.endswith('.png') and sample_count < 3:
                    sample_path = sample_dir / f"cache_test_{filename}"
                    with open(sample_path, 'wb') as f:
                        f.write(file_data)
                    logger.info(f"💾 Saved: {filename} ({len(file_data)} bytes)")
                    sample_count += 1
        
        # Save test results
        test_results = {
            "test_timestamp": time.time(),
            "performance": {
                "first_request_time": first_request_time,
                "second_request_time": second_request_time,
                "third_request_time": third_request_time,
                "fourth_request_time": fourth_request_time,
                "cache_speedup_1": first_request_time / second_request_time if second_request_time > 0 else 0,
                "cache_speedup_2": third_request_time / fourth_request_time if fourth_request_time > 0 else 0
            },
            "cache_stats": cache_stats
        }
        
        results_path = Path("intelligent_cache_test_results.json")
        with open(results_path, 'w') as f:
            json.dump(test_results, f, indent=2)
        logger.info(f"💾 Test results saved to {results_path}")
    
    logger.info(f"\n🎉 Intelligent cache integration test completed!")

async def main():
    """Main test function"""
    logger.info("🚀 Starting Intelligent Cache Integration Test...")
    logger.info("🧠 Testing: Multi-level intelligent caching system")
    logger.info("🎯 Goal: Demonstrate dramatic cache performance improvements")
    
    try:
        await test_intelligent_cache_integration()
    except KeyboardInterrupt:
        logger.info("🛑 Test interrupted by user")
    except Exception as e:
        logger.error(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())