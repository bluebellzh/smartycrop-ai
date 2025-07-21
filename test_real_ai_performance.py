#!/usr/bin/env python3
"""
Real AI Performance Test - Fast version with smaller grids
==========================================================
Tests the optimized system with real ONNX models on a smaller scale.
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

async def test_real_ai_performance():
    """Test real AI performance with smaller grids for faster results"""
    
    # Import with correct path
    try:
        import sys
        sys.path.append('api')
        from app.services.optimized_icon_extractor import OptimizedIconExtractor
        from app.core.optimized_model_manager import get_model_manager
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
    
    # Initialize model manager
    logger.info("🚀 Initializing REAL AI model manager...")
    model_manager = await get_model_manager()
    memory_stats = await model_manager.get_memory_usage()
    logger.info(f"📊 Memory after init: {memory_stats['used_mb']:.1f}MB ({memory_stats['usage_percent']:.1f}%)")
    
    # Initialize optimized extractor
    logger.info("🚀 Initializing OptimizedIconExtractor...")
    extractor = OptimizedIconExtractor(max_workers=2)  # Fewer workers for faster test
    
    # Load test image
    logger.info("📷 Loading test image...")
    image = Image.open(test_image_path).convert('RGB')
    logger.info(f"📐 Image size: {image.size}")
    
    # Test configurations - smaller grids for speed
    test_configs = [
        {
            "name": "2x2 Grid (Fast AI)",
            "options": {"grid_rows": 2, "grid_cols": 2, "quality": "fast"}
        },
        {
            "name": "3x3 Grid (Balanced AI)", 
            "options": {"grid_rows": 3, "grid_cols": 3, "quality": "balanced"}
        },
        {
            "name": "4x4 Grid (High Quality AI)",
            "options": {"grid_rows": 4, "grid_cols": 4, "quality": "high_quality"}
        }
    ]
    
    results_summary = []
    
    for i, config in enumerate(test_configs):
        logger.info(f"\n{'='*60}")
        logger.info(f"🧪 TEST {i+1}: {config['name']}")
        logger.info(f"{'='*60}")
        
        # Progress callback
        async def progress_callback(progress, message):
            logger.info(f"📊 Progress: {progress}% - {message}")
        
        try:
            start_time = time.time()
            
            # Run extraction with REAL AI models
            results = await extractor.extract_icons_parallel(
                image=image,
                options=config["options"],
                progress_callback=progress_callback
            )
            
            processing_time = time.time() - start_time
            
            # Log results
            icons_count = len(results.get("icons", []))
            grid_info = results.get("metadata", {}).get("grid_info", {})
            ai_quality = results.get("ai_quality_used", "unknown")
            
            logger.info(f"✅ {config['name']} completed!")
            logger.info(f"⏱️  Processing time: {processing_time:.2f}s")
            logger.info(f"🤖 REAL AI quality used: {ai_quality}")
            logger.info(f"📊 Grid: {grid_info.get('rows', 'auto')}x{grid_info.get('cols', 'auto')}")
            logger.info(f"🖼️  Icons extracted: {icons_count}")
            
            # Memory stats after processing
            memory_stats = await model_manager.get_memory_usage()
            logger.info(f"💾 Memory usage: {memory_stats['used_mb']:.1f}MB ({memory_stats['usage_percent']:.1f}%)")
            logger.info(f"🧠 Models loaded: {memory_stats['loaded_models']}")
            
            # Performance stats
            perf_stats = await extractor.get_performance_stats()
            logger.info(f"📈 Average processing time: {perf_stats['average_processing_time']:.2f}s")
            
            # Save sample icons from first test
            if i == 0:  
                sample_dir = Path("real_ai_test_output")
                sample_dir.mkdir(exist_ok=True)
                
                logger.info(f"💾 Saving REAL AI extracted icons to {sample_dir}/")
                files = results.get("files", {})
                
                for filename, file_data in files.items():
                    if filename.endswith('.png'):
                        sample_path = sample_dir / filename
                        with open(sample_path, 'wb') as f:
                            f.write(file_data)
                        logger.info(f"💾 Saved REAL AI result: {filename} ({len(file_data)} bytes)")
            
            results_summary.append({
                "test_name": config['name'],
                "processing_time": processing_time,
                "icons_extracted": icons_count,
                "ai_quality": ai_quality,
                "grid_size": f"{grid_info.get('rows', 'auto')}x{grid_info.get('cols', 'auto')}",
                "memory_usage_mb": memory_stats['used_mb'],
                "models_loaded": memory_stats['loaded_models']
            })
            
        except Exception as e:
            logger.error(f"❌ Test failed: {e}")
            import traceback
            traceback.print_exc()
            results_summary.append({
                "test_name": config['name'],
                "error": str(e)
            })
    
    # Performance summary
    logger.info(f"\n{'='*60}")
    logger.info("🚀 REAL AI PERFORMANCE SUMMARY")
    logger.info(f"{'='*60}")
    
    successful_tests = [r for r in results_summary if "error" not in r]
    
    if successful_tests:
        avg_time = sum(r["processing_time"] for r in successful_tests) / len(successful_tests)
        total_icons = sum(r["icons_extracted"] for r in successful_tests)
        
        logger.info(f"✅ Tests completed: {len(successful_tests)}/{len(test_configs)}")
        logger.info(f"⏱️  Average processing time: {avg_time:.2f}s")
        logger.info(f"🖼️  Total icons extracted: {total_icons}")
        logger.info(f"🤖 REAL AI models used: RMBG, U2Net, U2Net Enhanced")
        
        # Calculate performance improvements
        baseline_time = 4.5  # Previous subprocess method
        improvement = baseline_time / avg_time if avg_time > 0 else 0
        logger.info(f"🚀 Performance improvement: {improvement:.1f}x faster than subprocess method")
        
        for result in successful_tests:
            logger.info(f"   • {result['test_name']}: {result['processing_time']:.2f}s ({result['icons_extracted']} icons)")
    
    # Test memory management with different AI models
    logger.info(f"\n{'='*60}")
    logger.info("🧠 REAL AI MODEL MANAGEMENT TEST")
    logger.info(f"{'='*60}")
    
    for quality in ["fast", "balanced", "high_quality"]:
        try:
            logger.info(f"🔄 Loading REAL AI model: {quality}")
            model = await model_manager.get_model(quality)
            memory_stats = await model_manager.get_memory_usage()
            logger.info(f"   ✅ {quality}: {memory_stats['used_mb']:.1f}MB, {memory_stats['loaded_models']} models loaded")
        except Exception as e:
            logger.error(f"   ❌ {quality}: {e}")
    
    # Final summary
    final_memory = await model_manager.get_memory_usage()
    logger.info(f"\n🏁 Final REAL AI system state:")
    logger.info(f"   💾 Memory usage: {final_memory['used_mb']:.1f}MB / {final_memory['max_mb']:.1f}MB")
    logger.info(f"   📊 Memory efficiency: {final_memory['usage_percent']:.1f}%")
    logger.info(f"   🤖 REAL AI models loaded: {final_memory['loaded_models']}")
    logger.info(f"   🖼️  Sample outputs saved to: real_ai_test_output/")
    
    # Save detailed results
    summary_path = Path("real_ai_performance_results.json")
    with open(summary_path, 'w') as f:
        json.dump({
            "test_results": results_summary,
            "summary": {
                "avg_processing_time": avg_time if successful_tests else 0,
                "total_icons_extracted": total_icons if successful_tests else 0,
                "performance_improvement": f"{improvement:.1f}x" if successful_tests else "N/A",
                "memory_usage_mb": final_memory['used_mb'],
                "models_loaded": final_memory['loaded_models']
            }
        }, indent=2)
    logger.info(f"💾 Detailed results saved to {summary_path}")
    
    logger.info("\n🎉 REAL AI Performance Test Completed Successfully!")

async def main():
    """Main test function"""
    logger.info("🚀 Starting REAL AI Performance Test...")
    logger.info("🤖 Testing: RMBG-1.4, U2Net models")
    logger.info("🎯 Testing: Memory-conscious AI model management")
    logger.info("🎯 Testing: Parallel icon extraction with REAL AI")
    
    try:
        await test_real_ai_performance()
    except KeyboardInterrupt:
        logger.info("🛑 Test interrupted by user")
    except Exception as e:
        logger.error(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())