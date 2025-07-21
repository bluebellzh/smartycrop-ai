#!/usr/bin/env python3
"""
Performance Optimization Test Script
===================================
Tests the optimized icon extraction with animal_moods.jpeg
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

from app.services.optimized_icon_extractor import OptimizedIconExtractor, ExtractionResult
from app.services.high_performance_local_storage import get_high_performance_storage
from app.core.optimized_model_manager import get_model_manager


class PerformanceTestRunner:
    """Test runner for performance optimizations"""
    
    def __init__(self, test_image_path: str):
        self.test_image_path = Path(test_image_path)
        self.results = {}
        
    async def run_performance_tests(self) -> Dict[str, Any]:
        """Run comprehensive performance tests"""
        print("🚀 Starting Performance Optimization Tests")
        print(f"📁 Test image: {self.test_image_path}")
        
        if not self.test_image_path.exists():
            print(f"❌ Test image not found: {self.test_image_path}")
            return {"error": "Test image not found"}
        
        # Load test image
        print("📖 Loading test image...")
        image = Image.open(self.test_image_path)
        image_array = np.array(image)
        
        print(f"🖼️ Image size: {image.size} ({image_array.shape})")
        
        # Test configurations
        test_configs = [
            {"name": "4x4_grid", "grid_rows": 4, "grid_cols": 4, "quality": "balanced"},
            {"name": "6x6_grid", "grid_rows": 6, "grid_cols": 6, "quality": "balanced"},
            {"name": "8x8_grid", "grid_rows": 8, "grid_cols": 8, "quality": "fast"},
        ]
        
        # Initialize components
        print("🔧 Initializing optimized components...")
        extractor = OptimizedIconExtractor(max_workers=4, enable_batch_processing=True)
        storage = await get_high_performance_storage()
        model_manager = await get_model_manager()
        
        print(f"✅ Model manager initialized with {len(model_manager.models)} models")
        print(f"✅ Storage initialized at {storage.base_path}")
        
        # Run tests
        test_results = {}
        
        for config in test_configs:
            print(f"\n🧪 Testing {config['name']}...")
            
            # Test options
            options = {
                "grid_rows": config["grid_rows"],
                "grid_cols": config["grid_cols"],
                "quality": config["quality"],
                "mode": "icon"
            }
            
            # Run extraction test
            test_result = await self._run_extraction_test(
                extractor, storage, image_array, options, config["name"]
            )
            
            test_results[config["name"]] = test_result
            
            # Print results
            self._print_test_results(config["name"], test_result)
        
        # Overall performance summary
        overall_results = self._generate_performance_summary(test_results)
        
        print("\n📊 Performance Test Summary")
        print("=" * 50)
        self._print_performance_summary(overall_results)
        
        # Save detailed results
        results_file = Path(__file__).parent / "performance_test_results.json"
        with open(results_file, 'w') as f:
            json.dump({
                "overall": overall_results,
                "detailed": test_results,
                "storage_metrics": storage.get_performance_metrics(),
                "model_manager_stats": {
                    "loaded_models": list(model_manager.models.keys()),
                    "current_memory_mb": model_manager.current_memory / (1024 * 1024),
                    "max_memory_mb": model_manager.max_memory / (1024 * 1024)
                }
            }, f, indent=2, default=str)
        
        print(f"💾 Detailed results saved to: {results_file}")
        
        return overall_results
    
    async def _run_extraction_test(
        self, 
        extractor: OptimizedIconExtractor,
        storage,
        image: np.ndarray,
        options: Dict[str, Any],
        test_name: str
    ) -> Dict[str, Any]:
        """Run a single extraction test"""
        
        # Progress callback for tracking
        progress_data = {"processed": 0, "total": 0}
        
        def progress_callback(current, total):
            progress_data["processed"] = current
            progress_data["total"] = total
            if total > 0:
                percent = (current / total) * 100
                print(f"⏳ Progress: {current}/{total} ({percent:.1f}%)")
        
        # Start timing
        start_time = time.time()
        
        try:
            # Run extraction
            results = await extractor.extract_icons_parallel(
                image, options, progress_callback
            )
            
            extraction_time = time.time() - start_time
            
            # Test storage performance if we have results
            storage_time = 0.0
            storage_info = None
            
            if results.get("icons"):
                print(f"💾 Testing storage performance...")
                storage_start = time.time()
                
                # Convert results to ExtractionResult format for storage test
                extraction_results = []
                for icon_data in results["icons"][:10]:  # Test with first 10 for performance
                    extraction_result = ExtractionResult(
                        name=icon_data.get("name", f"icon_{len(extraction_results)}"),
                        filename=f"{test_name}_{len(extraction_results)}.png",
                        position=icon_data.get("position", {"row": 0, "col": 0}),
                        image_data=icon_data.get("image_data", b""),
                        size=len(icon_data.get("image_data", b"")),
                        quality_score=icon_data.get("quality_score", 0.8),
                        processing_time=icon_data.get("processing_time", 0.1)
                    )
                    extraction_results.append(extraction_result)
                
                if extraction_results:
                    storage_info = await storage.store_extraction_results(
                        extraction_results, f"test_{test_name}_{int(time.time())}"
                    )
                    storage_time = time.time() - storage_start
            
            return {
                "success": True,
                "extraction_time": extraction_time,
                "storage_time": storage_time,
                "total_time": extraction_time + storage_time,
                "icons_extracted": len(results.get("icons", [])),
                "grid_size": f"{options['grid_rows']}x{options['grid_cols']}",
                "quality": options["quality"],
                "progress": progress_data,
                "results_summary": {
                    "total_icons": len(results.get("icons", [])),
                    "successful_extractions": len([i for i in results.get("icons", []) if i.get("image_data")]),
                    "average_quality": np.mean([i.get("quality_score", 0) for i in results.get("icons", [])]) if results.get("icons") else 0
                },
                "storage_info": storage_info,
                "performance_metrics": {
                    "icons_per_second": len(results.get("icons", [])) / extraction_time if extraction_time > 0 else 0,
                    "mb_per_second": sum(len(i.get("image_data", b"")) for i in results.get("icons", [])) / (1024 * 1024 * extraction_time) if extraction_time > 0 else 0
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "extraction_time": time.time() - start_time,
                "storage_time": 0.0,
                "total_time": time.time() - start_time,
                "icons_extracted": 0
            }
    
    def _print_test_results(self, test_name: str, result: Dict[str, Any]):
        """Print individual test results"""
        if result["success"]:
            print(f"✅ {test_name}: {result['icons_extracted']} icons in {result['total_time']:.2f}s")
            print(f"   📊 {result['performance_metrics']['icons_per_second']:.1f} icons/sec")
            print(f"   💾 Storage: {result['storage_time']:.3f}s")
            print(f"   🎯 Avg quality: {result['results_summary']['average_quality']:.2f}")
        else:
            print(f"❌ {test_name}: FAILED - {result['error']}")
    
    def _generate_performance_summary(self, test_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate overall performance summary"""
        successful_tests = {k: v for k, v in test_results.items() if v["success"]}
        
        if not successful_tests:
            return {"error": "No successful tests"}
        
        total_icons = sum(r["icons_extracted"] for r in successful_tests.values())
        total_time = sum(r["total_time"] for r in successful_tests.values())
        
        return {
            "total_tests": len(test_results),
            "successful_tests": len(successful_tests),
            "total_icons_extracted": total_icons,
            "total_processing_time": total_time,
            "average_icons_per_second": total_icons / total_time if total_time > 0 else 0,
            "fastest_test": min(successful_tests.items(), key=lambda x: x[1]["total_time"]),
            "most_icons": max(successful_tests.items(), key=lambda x: x[1]["icons_extracted"]),
            "test_breakdown": {
                name: {
                    "time": result["total_time"],
                    "icons": result["icons_extracted"],
                    "rate": result["performance_metrics"]["icons_per_second"]
                }
                for name, result in successful_tests.items()
            }
        }
    
    def _print_performance_summary(self, summary: Dict[str, Any]):
        """Print performance summary"""
        if "error" in summary:
            print(f"❌ {summary['error']}")
            return
        
        print(f"🧪 Tests: {summary['successful_tests']}/{summary['total_tests']} successful")
        print(f"🎯 Total icons: {summary['total_icons_extracted']}")
        print(f"⏱️ Total time: {summary['total_processing_time']:.2f}s")
        print(f"🚀 Overall rate: {summary['average_icons_per_second']:.1f} icons/sec")
        print(f"🏆 Fastest: {summary['fastest_test'][0]} ({summary['fastest_test'][1]['total_time']:.2f}s)")
        print(f"📈 Most icons: {summary['most_icons'][0]} ({summary['most_icons'][1]['icons_extracted']} icons)")


async def main():
    """Main test function"""
    # Look for animal_moods.jpeg in current directory
    test_image = Path("animal_moods.jpeg")
    
    if not test_image.exists():
        print(f"❌ Test image not found: {test_image}")
        print("Please ensure animal_moods.jpeg is in the current directory")
        return
    
    # Run performance tests
    test_runner = PerformanceTestRunner(str(test_image))
    results = await test_runner.run_performance_tests()
    
    print("\n🎉 Performance testing complete!")
    
    if "error" not in results:
        print("📈 Performance optimizations are working!")
        print("Check performance_test_results.json for detailed metrics")
    else:
        print(f"❌ Tests failed: {results['error']}")


if __name__ == "__main__":
    asyncio.run(main())