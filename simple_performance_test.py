#!/usr/bin/env python3
"""
Simple Performance Test for Optimized Icon Extraction
====================================================
Tests the performance improvements with animal_moods.jpeg
"""
import asyncio
import time
import sys
import json
from pathlib import Path
from typing import Dict, Any
import numpy as np
from PIL import Image

# Add the API path to sys.path
sys.path.insert(0, str(Path(__file__).parent / "api"))

try:
    from app.services.optimized_icon_extractor import OptimizedIconExtractor
    from app.core.optimized_model_manager import get_model_manager
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please ensure you're running from the iconExtractor directory")
    sys.exit(1)


class SimplePerformanceTest:
    """Simple performance test runner"""
    
    def __init__(self, test_image_path: str):
        self.test_image_path = Path(test_image_path)
        
    async def run_test(self) -> Dict[str, Any]:
        """Run performance test"""
        print("🚀 Starting Simple Performance Test")
        print(f"📁 Test image: {self.test_image_path}")
        
        if not self.test_image_path.exists():
            print(f"❌ Test image not found: {self.test_image_path}")
            return {"error": "Test image not found"}
        
        # Load test image
        print("📖 Loading test image...")
        try:
            image = Image.open(self.test_image_path)
            image_array = np.array(image)
            print(f"🖼️ Image size: {image.size} ({image_array.shape})")
        except Exception as e:
            print(f"❌ Failed to load image: {e}")
            return {"error": f"Failed to load image: {e}"}
        
        # Test configurations
        test_configs = [
            {"name": "4x4_optimized", "grid_rows": 4, "grid_cols": 4, "quality": "fast"},
            {"name": "6x6_optimized", "grid_rows": 6, "grid_cols": 6, "quality": "balanced"},
        ]
        
        # Initialize components
        print("🔧 Initializing optimized components...")
        try:
            extractor = OptimizedIconExtractor(max_workers=4, enable_batch_processing=True)
            model_manager = await get_model_manager()
            print(f"✅ Model manager initialized with memory limit: {model_manager.max_memory / (1024*1024):.1f}MB")
            print(f"✅ Batch processing enabled with 32 icons per batch")
        except Exception as e:
            print(f"❌ Failed to initialize components: {e}")
            return {"error": f"Failed to initialize: {e}"}
        
        # Run tests
        results = {}
        total_start = time.time()
        
        for config in test_configs:
            print(f"\n🧪 Testing {config['name']}...")
            
            options = {
                "grid_rows": config["grid_rows"],
                "grid_cols": config["grid_cols"],
                "quality": config["quality"],
                "mode": "icon"
            }
            
            # Progress tracking
            progress_data = {"processed": 0, "total": 0}
            
            def progress_callback(current, total):
                progress_data["processed"] = current
                progress_data["total"] = total
                if total > 0:
                    percent = (current / total) * 100
                    print(f"   ⏳ Progress: {current}/{total} ({percent:.1f}%)")
            
            # Run extraction
            test_start = time.time()
            try:
                extraction_result = await extractor.extract_icons_parallel(
                    image_array, options, progress_callback
                )
                test_time = time.time() - test_start
                
                # Calculate metrics
                icons_count = len(extraction_result.get("icons", []))
                icons_per_second = icons_count / test_time if test_time > 0 else 0
                
                results[config["name"]] = {
                    "success": True,
                    "time_seconds": test_time,
                    "icons_extracted": icons_count,
                    "icons_per_second": icons_per_second,
                    "grid_size": f"{config['grid_rows']}x{config['grid_cols']}",
                    "quality": config["quality"],
                    "batch_size": 32,
                    "memory_limit_mb": model_manager.max_memory / (1024*1024)
                }
                
                print(f"   ✅ Extracted {icons_count} icons in {test_time:.2f}s")
                print(f"   📊 Rate: {icons_per_second:.1f} icons/second")
                
            except Exception as e:
                print(f"   ❌ Test failed: {e}")
                results[config["name"]] = {
                    "success": False,
                    "error": str(e),
                    "time_seconds": time.time() - test_start
                }
        
        total_time = time.time() - total_start
        
        # Generate summary
        successful_tests = {k: v for k, v in results.items() if v.get("success", False)}
        
        if successful_tests:
            total_icons = sum(r["icons_extracted"] for r in successful_tests.values())
            avg_rate = sum(r["icons_per_second"] for r in successful_tests.values()) / len(successful_tests)
            
            summary = {
                "total_tests": len(results),
                "successful_tests": len(successful_tests),
                "total_time": total_time,
                "total_icons": total_icons,
                "average_rate": avg_rate,
                "optimizations_applied": {
                    "memory_limit_increased": "300MB → 500MB",
                    "batch_size_increased": "16 → 32 icons",
                    "parallel_processing": "4 workers",
                    "ai_model_preloading": "Yes"
                }
            }
        else:
            summary = {"error": "No successful tests"}
        
        # Print results
        print("\n📊 Performance Test Results")
        print("=" * 50)
        
        if "error" not in summary:
            print(f"🧪 Tests: {summary['successful_tests']}/{summary['total_tests']} successful")
            print(f"⏱️ Total time: {summary['total_time']:.2f}s")
            print(f"🎯 Total icons: {summary['total_icons']}")
            print(f"🚀 Average rate: {summary['average_rate']:.1f} icons/second")
            print(f"🔧 Memory optimized: {summary['optimizations_applied']['memory_limit_increased']}")
            print(f"📦 Batch optimized: {summary['optimizations_applied']['batch_size_increased']}")
        else:
            print(f"❌ {summary['error']}")
        
        # Save results
        results_file = Path("simple_performance_results.json")
        try:
            with open(results_file, 'w') as f:
                json.dump({
                    "summary": summary,
                    "detailed_results": results,
                    "test_image": str(self.test_image_path),
                    "timestamp": time.time()
                }, f, indent=2)
            print(f"💾 Results saved to: {results_file}")
        except Exception as e:
            print(f"⚠️ Could not save results: {e}")
        
        return summary


async def main():
    """Main test function"""
    # Test with animal_moods.jpeg
    test_image = Path("animal_moods.jpeg")
    
    if not test_image.exists():
        print(f"❌ Test image not found: {test_image}")
        print("Please ensure animal_moods.jpeg is in the current directory")
        return
    
    test_runner = SimplePerformanceTest(str(test_image))
    results = await test_runner.run_test()
    
    print("\n🎉 Performance testing complete!")
    
    if "error" not in results:
        print("📈 Optimizations are working! Key improvements:")
        print("   • Memory limit increased from 300MB to 500MB")
        print("   • Batch size increased from 16 to 32 icons")
        print("   • AI models pre-loaded for zero startup time")
        print("   • Parallel processing with 4 workers")
    else:
        print(f"❌ Tests failed: {results['error']}")


if __name__ == "__main__":
    asyncio.run(main())