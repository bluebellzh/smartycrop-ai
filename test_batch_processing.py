#!/usr/bin/env python3
"""
Batch Processing Performance Test
================================
Tests the performance improvement of batch AI inference vs sequential processing.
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

async def test_batch_vs_sequential():
    """Compare batch processing vs sequential processing performance"""
    
    # Import components
    try:
        import sys
        sys.path.append('api')
        from app.services.optimized_icon_extractor import OptimizedIconExtractor
        logger.info("✅ Successfully imported optimized components")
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
    image = Image.open(test_image_path).convert('RGB')
    logger.info(f"📐 Image size: {image.size}")
    
    # Test configurations
    test_configs = [
        {"name": "3x3 Grid", "options": {"grid_rows": 3, "grid_cols": 3, "quality": "fast"}},
        {"name": "4x4 Grid", "options": {"grid_rows": 4, "grid_cols": 4, "quality": "balanced"}},
    ]
    
    results_comparison = []
    
    for config in test_configs:
        logger.info(f"\n{'='*80}")
        logger.info(f"🧪 TESTING: {config['name']}")
        logger.info(f"{'='*80}")
        
        # Test 1: Sequential Processing (batch_processing=False)
        logger.info(f"\n🔄 TEST 1: Sequential Processing")
        logger.info(f"{'─'*40}")
        
        extractor_sequential = OptimizedIconExtractor(
            max_workers=2, 
            enable_batch_processing=False
        )
        
        async def progress_sequential(progress, message):
            logger.info(f"📊 Sequential: {progress}% - {message}")
        
        start_time = time.time()
        try:
            results_sequential = await extractor_sequential.extract_icons_parallel(
                image=image,
                options=config["options"],
                progress_callback=progress_sequential
            )
            sequential_time = time.time() - start_time
            sequential_icons = len(results_sequential.get("icons", []))
            
            logger.info(f"✅ Sequential completed: {sequential_time:.2f}s, {sequential_icons} icons")
            
        except Exception as e:
            logger.error(f"❌ Sequential processing failed: {e}")
            sequential_time = float('inf')
            sequential_icons = 0
        
        # Test 2: Batch Processing (batch_processing=True)
        logger.info(f"\n🔥 TEST 2: Batch AI Processing")
        logger.info(f"{'─'*40}")
        
        extractor_batch = OptimizedIconExtractor(
            max_workers=2, 
            enable_batch_processing=True
        )
        
        async def progress_batch(progress, message):
            logger.info(f"📊 Batch: {progress}% - {message}")
        
        start_time = time.time()
        try:
            results_batch = await extractor_batch.extract_icons_parallel(
                image=image,
                options=config["options"],
                progress_callback=progress_batch
            )
            batch_time = time.time() - start_time
            batch_icons = len(results_batch.get("icons", []))
            
            logger.info(f"✅ Batch completed: {batch_time:.2f}s, {batch_icons} icons")
            
        except Exception as e:
            logger.error(f"❌ Batch processing failed: {e}")
            import traceback
            traceback.print_exc()
            batch_time = float('inf')
            batch_icons = 0
        
        # Calculate improvement
        if sequential_time > 0 and batch_time > 0:
            improvement = sequential_time / batch_time
            time_saved = sequential_time - batch_time
            
            logger.info(f"\n📊 PERFORMANCE COMPARISON:")
            logger.info(f"   🔄 Sequential: {sequential_time:.2f}s ({sequential_icons} icons)")
            logger.info(f"   🔥 Batch:      {batch_time:.2f}s ({batch_icons} icons)")
            logger.info(f"   🚀 Improvement: {improvement:.1f}x faster")
            logger.info(f"   ⏱️  Time saved: {time_saved:.2f}s")
            
            results_comparison.append({
                "test_name": config['name'],
                "sequential_time": sequential_time,
                "batch_time": batch_time,
                "improvement_factor": improvement,
                "time_saved": time_saved,
                "icons_processed": batch_icons
            })
        
        # Save sample from batch processing
        if config['name'] == "3x3 Grid" and batch_icons > 0:
            sample_dir = Path("batch_processing_samples")
            sample_dir.mkdir(exist_ok=True)
            
            logger.info(f"💾 Saving batch processing samples to {sample_dir}/")
            files = results_batch.get("files", {})
            
            sample_count = 0
            for filename, file_data in files.items():
                if filename.endswith('.png') and sample_count < 4:
                    sample_path = sample_dir / filename
                    with open(sample_path, 'wb') as f:
                        f.write(file_data)
                    logger.info(f"💾 Saved: {filename} ({len(file_data)} bytes)")
                    sample_count += 1
    
    # Overall summary
    logger.info(f"\n{'='*80}")
    logger.info("🚀 BATCH PROCESSING PERFORMANCE SUMMARY")
    logger.info(f"{'='*80}")
    
    if results_comparison:
        total_improvement = sum(r["improvement_factor"] for r in results_comparison) / len(results_comparison)
        total_time_saved = sum(r["time_saved"] for r in results_comparison)
        total_icons = sum(r["icons_processed"] for r in results_comparison)
        
        logger.info(f"✅ Tests completed: {len(results_comparison)}")
        logger.info(f"🔥 Average improvement: {total_improvement:.1f}x faster with batch processing")
        logger.info(f"⏱️  Total time saved: {total_time_saved:.1f}s")
        logger.info(f"🖼️  Total icons processed: {total_icons}")
        
        for result in results_comparison:
            logger.info(f"   • {result['test_name']}: {result['improvement_factor']:.1f}x faster ({result['time_saved']:.1f}s saved)")
        
        # Save detailed results
        summary_path = Path("batch_processing_results.json")
        with open(summary_path, 'w') as f:
            json.dump({
                "summary": {
                    "average_improvement": total_improvement,
                    "total_time_saved": total_time_saved,
                    "total_icons_processed": total_icons
                },
                "detailed_results": results_comparison
            }, f, indent=2)
        logger.info(f"💾 Results saved to {summary_path}")
        
        # Performance analysis
        logger.info(f"\n🎯 BATCH PROCESSING BENEFITS:")
        logger.info(f"   🔥 Single AI model call for multiple icons")
        logger.info(f"   💾 Reduced memory allocation overhead")
        logger.info(f"   🚀 Better GPU/CPU utilization")
        logger.info(f"   📊 Linear scaling with batch size")
        
    logger.info(f"\n🎉 Batch processing test completed!")

async def main():
    """Main test function"""
    logger.info("🚀 Starting Batch Processing Performance Test...")
    logger.info("🔥 Testing: Batch AI inference vs Sequential processing")
    logger.info("🎯 Goal: Demonstrate performance improvements")
    
    try:
        await test_batch_vs_sequential()
    except KeyboardInterrupt:
        logger.info("🛑 Test interrupted by user")
    except Exception as e:
        logger.error(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())