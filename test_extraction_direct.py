#!/usr/bin/env python3
"""
Direct Extraction Performance Test
==================================
Tests the extraction performance without Celery dependencies
"""
import time
import sys
import json
import tempfile
from pathlib import Path
import cv2

# Add API to path
sys.path.insert(0, "api")

from production_optimized_extractor import ProductionOptimizedExtractor


def test_extraction_performance():
    """Test extraction performance with different configurations"""
    print("🚀 Direct Extraction Performance Test")
    print("=" * 60)
    
    test_image = "animal_moods.jpeg"
    
    if not Path(test_image).exists():
        print(f"❌ Test image not found: {test_image}")
        return
    
    # Load image to get dimensions
    img = cv2.imread(test_image)
    h, w = img.shape[:2]
    print(f"📁 Test image: {test_image} ({w}x{h})")
    
    # Test configurations
    configs = [
        {"name": "3x3 Grid", "grid_size": (3, 3), "quality": "balanced"},
        {"name": "4x4 Grid", "grid_size": (4, 4), "quality": "balanced"},
        {"name": "6x6 Grid", "grid_size": (6, 6), "quality": "balanced"},
        {"name": "6x6 Fast", "grid_size": (6, 6), "quality": "fast"},
    ]
    
    results = []
    
    for config in configs:
        print(f"\n🧪 Testing: {config['name']}")
        print("-" * 40)
        
        try:
            # Initialize extractor
            extractor = ProductionOptimizedExtractor(
                grid_size=config["grid_size"],
                ai_quality=config["quality"]
            )
            
            # Run 3 times
            times = []
            icon_counts = []
            
            with tempfile.TemporaryDirectory() as temp_dir:
                for i in range(3):
                    print(f"  Run {i+1}/3: ", end="", flush=True)
                    
                    start = time.time()
                    result = extractor.extract_icons(test_image, temp_dir)
                    elapsed = time.time() - start
                    
                    times.append(elapsed)
                    icon_count = len(result.get("icon_paths", []))
                    icon_counts.append(icon_count)
                    
                    print(f"{elapsed:.2f}s ({icon_count} icons)")
                    
                    # Clean for next run
                    if i < 2:
                        for f in Path(temp_dir).glob("*.png"):
                            f.unlink()
            
            # Calculate stats
            avg_time = sum(times) / len(times)
            avg_icons = sum(icon_counts) / len(icon_counts)
            
            result_data = {
                "config": config["name"],
                "grid_size": config["grid_size"],
                "quality": config["quality"],
                "avg_time": avg_time,
                "min_time": min(times),
                "max_time": max(times),
                "icon_count": int(avg_icons),
                "rate": avg_icons / avg_time,
                "times": times
            }
            
            results.append(result_data)
            
            print(f"  Average: {avg_time:.2f}s ({result_data['rate']:.1f} icons/s)")
            
        except Exception as e:
            print(f"  ❌ Error: {e}")
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 PERFORMANCE SUMMARY")
    print("=" * 60)
    
    if results:
        # Sort by speed
        results.sort(key=lambda x: x["avg_time"])
        
        print(f"\n🏆 Fastest: {results[0]['config']} ({results[0]['avg_time']:.2f}s)")
        
        print("\nDetailed Results:")
        for i, result in enumerate(results):
            print(f"\n{i+1}. {result['config']}:")
            print(f"   Grid: {result['grid_size'][0]}x{result['grid_size'][1]}, Quality: {result['quality']}")
            print(f"   Time: {result['avg_time']:.2f}s (min: {result['min_time']:.2f}s, max: {result['max_time']:.2f}s)")
            print(f"   Icons: {result['icon_count']}")
            print(f"   Rate: {result['rate']:.1f} icons/s")
            
            if i > 0:
                speedup = results[-1]["avg_time"] / result["avg_time"]
                print(f"   Speedup vs slowest: {speedup:.1f}x")
        
        # Performance insights
        print("\n💡 Performance Insights:")
        
        # Grid size impact
        grid_6x6 = [r for r in results if r["grid_size"] == (6, 6)]
        if len(grid_6x6) > 1:
            balanced = next((r for r in grid_6x6 if r["quality"] == "balanced"), None)
            fast = next((r for r in grid_6x6 if r["quality"] == "fast"), None)
            if balanced and fast:
                quality_speedup = balanced["avg_time"] / fast["avg_time"]
                print(f"   • Fast mode is {quality_speedup:.1f}x faster than balanced mode")
        
        # Icon density
        best_density = max(results, key=lambda x: x["rate"])
        print(f"   • Best throughput: {best_density['config']} ({best_density['rate']:.1f} icons/s)")
        
        # Time per icon
        for result in results:
            time_per_icon = result["avg_time"] / result["icon_count"] if result["icon_count"] > 0 else 0
            print(f"   • {result['config']}: {time_per_icon*1000:.1f}ms per icon")
    
    # Save results
    output_file = "extraction_performance_direct.json"
    with open(output_file, "w") as f:
        json.dump({
            "test_image": test_image,
            "image_size": f"{w}x{h}",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "results": results
        }, f, indent=2)
    
    print(f"\n💾 Results saved to {output_file}")
    print("✅ Performance test complete!")


if __name__ == "__main__":
    test_extraction_performance()