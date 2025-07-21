#!/usr/bin/env python3
"""
Final Extraction Performance Test
=================================
Tests the production-ready extraction performance improvements
"""
import time
import json
import tempfile
import shutil
from pathlib import Path
from typing import Dict, Any
import cv2
import numpy as np

# Test with different extractors
test_configs = [
    {
        "name": "Production Optimized (ONNX)",
        "module": "api.production_optimized_extractor",
        "class": "ProductionOptimizedExtractor",
        "args": {"grid_rows": 6, "grid_cols": 6}
    },
    {
        "name": "Enhanced Icon Extractor",
        "module": "api.app.services.extraction",
        "class": "EnhancedIconExtractor",
        "args": {}
    }
]


def test_extractor_performance(config: Dict, test_image: str) -> Dict[str, Any]:
    """Test a single extractor configuration"""
    print(f"\n🧪 Testing: {config['name']}")
    print("-" * 50)
    
    results = {}
    
    try:
        # Import and initialize extractor
        import importlib
        module = importlib.import_module(config["module"])
        extractor_class = getattr(module, config["class"])
        extractor = extractor_class(**config.get("args", {}))
        
        # Create temporary output directory
        with tempfile.TemporaryDirectory() as temp_dir:
            # Run extraction 3 times for consistency
            times = []
            icon_counts = []
            
            for i in range(3):
                print(f"  Run {i+1}/3...", end="", flush=True)
                
                start_time = time.time()
                
                if hasattr(extractor, 'extract_icons'):
                    # File-based extraction
                    result = extractor.extract_icons(test_image, temp_dir)
                else:
                    # Image-based extraction
                    image = cv2.imread(test_image)
                    result = extractor.extract(image, {"mode": "icon"})
                
                extraction_time = time.time() - start_time
                times.append(extraction_time)
                
                # Count icons
                if isinstance(result, dict):
                    if "icons" in result:
                        icon_count = len(result["icons"])
                    elif "icon_paths" in result:
                        icon_count = len(result["icon_paths"])
                    else:
                        icon_count = len([f for f in Path(temp_dir).glob("*.png")])
                else:
                    icon_count = 0
                
                icon_counts.append(icon_count)
                print(f" {extraction_time:.2f}s ({icon_count} icons)")
                
                # Clean output for next run
                if i < 2:
                    for f in Path(temp_dir).glob("*"):
                        if f.is_file():
                            f.unlink()
        
        # Calculate statistics
        avg_time = np.mean(times)
        min_time = min(times)
        max_time = max(times)
        std_time = np.std(times)
        avg_icons = np.mean(icon_counts)
        
        results = {
            "success": True,
            "extractor": config["name"],
            "times": times,
            "avg_time": avg_time,
            "min_time": min_time,
            "max_time": max_time,
            "std_time": std_time,
            "icon_count": int(avg_icons),
            "icons_per_second": avg_icons / avg_time if avg_time > 0 else 0
        }
        
    except Exception as e:
        results = {
            "success": False,
            "extractor": config["name"],
            "error": str(e)
        }
        print(f"  ❌ Error: {e}")
    
    return results


def run_performance_comparison():
    """Run performance comparison between extractors"""
    print("🚀 Icon Extraction Performance Comparison")
    print("=" * 60)
    
    # Test images
    test_images = [
        ("animal_moods.jpeg", "Complex grid with many icons"),
        ("portrait.jpeg", "Single subject portrait"),
        ("test-image.png", "General test image")
    ]
    
    all_results = {}
    
    for image_path, description in test_images:
        if not Path(image_path).exists():
            print(f"\n⚠️  Skipping {image_path} (not found)")
            continue
        
        print(f"\n📁 Test Image: {image_path}")
        print(f"   {description}")
        
        # Get image info
        img = cv2.imread(image_path)
        if img is not None:
            h, w = img.shape[:2]
            print(f"   Size: {w}x{h} pixels")
        
        # Test each extractor
        image_results = []
        for config in test_configs:
            result = test_extractor_performance(config, image_path)
            image_results.append(result)
        
        all_results[image_path] = image_results
        
        # Print comparison
        print("\n📊 Performance Comparison:")
        successful_results = [r for r in image_results if r["success"]]
        
        if successful_results:
            # Sort by average time
            successful_results.sort(key=lambda x: x["avg_time"])
            
            fastest = successful_results[0]
            print(f"   🏆 Fastest: {fastest['extractor']} ({fastest['avg_time']:.2f}s)")
            
            for i, result in enumerate(successful_results):
                speedup = successful_results[-1]["avg_time"] / result["avg_time"] if i < len(successful_results) - 1 else 1.0
                print(f"   {i+1}. {result['extractor']}: {result['avg_time']:.2f}s "
                      f"({result['icon_count']} icons, {result['icons_per_second']:.1f} icons/s)")
                if speedup > 1.0:
                    print(f"      → {speedup:.1f}x faster than slowest")
    
    # Overall summary
    print("\n" + "=" * 60)
    print("🎯 OVERALL PERFORMANCE SUMMARY")
    print("=" * 60)
    
    # Calculate average performance across all images
    extractor_stats = {}
    
    for image_results in all_results.values():
        for result in image_results:
            if result["success"]:
                name = result["extractor"]
                if name not in extractor_stats:
                    extractor_stats[name] = {
                        "times": [],
                        "rates": []
                    }
                extractor_stats[name]["times"].append(result["avg_time"])
                extractor_stats[name]["rates"].append(result["icons_per_second"])
    
    # Print summary statistics
    for extractor_name, stats in extractor_stats.items():
        avg_time = np.mean(stats["times"])
        avg_rate = np.mean(stats["rates"])
        print(f"\n{extractor_name}:")
        print(f"  Average time: {avg_time:.2f}s")
        print(f"  Average rate: {avg_rate:.1f} icons/s")
    
    # Save detailed results
    output_file = Path("extraction_performance_results.json")
    with open(output_file, 'w') as f:
        json.dump({
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "results": all_results,
            "summary": {
                name: {
                    "avg_time": np.mean(stats["times"]),
                    "avg_rate": np.mean(stats["rates"]),
                    "test_count": len(stats["times"])
                }
                for name, stats in extractor_stats.items()
            }
        }, f, indent=2, default=str)
    
    print(f"\n💾 Detailed results saved to: {output_file}")
    print("\n✅ Performance testing complete!")


if __name__ == "__main__":
    run_performance_comparison()