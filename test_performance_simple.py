#!/usr/bin/env python3
"""
Simple Performance Test for Icon Extraction
==========================================
Direct performance comparison of extraction methods
"""
import time
import sys
import json
import tempfile
import shutil
from pathlib import Path

# Add API to path
sys.path.insert(0, "api")

# Import extractors
from production_optimized_extractor import ProductionOptimizedExtractor
from worker.tasks.extraction import extract_icons_task


def test_production_extractor(image_path: str):
    """Test production optimized extractor"""
    print("\n🧪 Testing Production Optimized Extractor (ONNX)")
    print("-" * 50)
    
    extractor = ProductionOptimizedExtractor(grid_size="6x6", ai_quality="balanced")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        times = []
        
        for i in range(3):
            print(f"Run {i+1}/3: ", end="", flush=True)
            start = time.time()
            
            result = extractor.extract_icons(image_path, temp_dir)
            
            elapsed = time.time() - start
            times.append(elapsed)
            
            icon_count = len(result.get("icon_paths", []))
            print(f"{elapsed:.2f}s ({icon_count} icons)")
            
            # Clean for next run
            if i < 2:
                for f in Path(temp_dir).glob("*.png"):
                    f.unlink()
        
        avg_time = sum(times) / len(times)
        print(f"\nAverage: {avg_time:.2f}s")
        print(f"Icons/sec: {icon_count / avg_time:.1f}")
        
        return {
            "method": "Production Optimized (ONNX)",
            "avg_time": avg_time,
            "icon_count": icon_count,
            "rate": icon_count / avg_time
        }


def test_worker_task(image_path: str):
    """Test worker task extraction"""
    print("\n🧪 Testing Worker Task Extraction")
    print("-" * 50)
    
    with tempfile.TemporaryDirectory() as temp_dir:
        times = []
        
        for i in range(3):
            print(f"Run {i+1}/3: ", end="", flush=True)
            
            # Prepare extraction data
            extraction_data = {
                "id": f"test_{i}",
                "image_path": image_path,
                "output_dir": temp_dir,
                "options": {
                    "mode": "icon",
                    "grid_rows": 6,
                    "grid_cols": 6,
                    "quality": "balanced"
                }
            }
            
            start = time.time()
            
            # Run extraction
            result = extract_icons_task(
                extraction_data["id"],
                extraction_data["image_path"],
                extraction_data["output_dir"],
                extraction_data["options"]
            )
            
            elapsed = time.time() - start
            times.append(elapsed)
            
            icon_count = result.get("total_icons", 0)
            print(f"{elapsed:.2f}s ({icon_count} icons)")
            
            # Clean for next run
            if i < 2:
                for f in Path(temp_dir).glob("*.png"):
                    f.unlink()
        
        avg_time = sum(times) / len(times)
        print(f"\nAverage: {avg_time:.2f}s")
        if icon_count > 0:
            print(f"Icons/sec: {icon_count / avg_time:.1f}")
        
        return {
            "method": "Worker Task",
            "avg_time": avg_time,
            "icon_count": icon_count,
            "rate": icon_count / avg_time if icon_count > 0 else 0
        }


def main():
    """Run performance tests"""
    print("🚀 Icon Extraction Performance Test")
    print("=" * 60)
    
    # Test with animal_moods.jpeg
    test_image = "animal_moods.jpeg"
    
    if not Path(test_image).exists():
        print(f"❌ Test image not found: {test_image}")
        return
    
    print(f"📁 Test image: {test_image}")
    
    results = []
    
    # Test production extractor
    try:
        result1 = test_production_extractor(test_image)
        results.append(result1)
    except Exception as e:
        print(f"❌ Production extractor failed: {e}")
    
    # Test worker task
    try:
        result2 = test_worker_task(test_image)
        results.append(result2)
    except Exception as e:
        print(f"❌ Worker task failed: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 PERFORMANCE SUMMARY")
    print("=" * 60)
    
    if results:
        # Sort by speed
        results.sort(key=lambda x: x["avg_time"])
        
        print(f"\n🏆 Fastest: {results[0]['method']} ({results[0]['avg_time']:.2f}s)")
        
        for i, result in enumerate(results):
            print(f"\n{i+1}. {result['method']}:")
            print(f"   Time: {result['avg_time']:.2f}s")
            print(f"   Icons: {result['icon_count']}")
            print(f"   Rate: {result['rate']:.1f} icons/s")
            
            if i > 0:
                speedup = results[-1]["avg_time"] / result["avg_time"]
                print(f"   Speedup: {speedup:.1f}x")
    
    # Save results
    with open("simple_performance_results.json", "w") as f:
        json.dump({
            "test_image": test_image,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "results": results
        }, f, indent=2)
    
    print("\n💾 Results saved to simple_performance_results.json")
    print("✅ Performance test complete!")


if __name__ == "__main__":
    main()