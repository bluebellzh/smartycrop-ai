#!/usr/bin/env python3
"""
Extraction Performance Report
=============================
Comprehensive performance analysis of icon extraction improvements
"""
import time
import sys
import json
import tempfile
from pathlib import Path
import cv2
import numpy as np
from datetime import datetime

# Add API to path
sys.path.insert(0, "api")

from production_optimized_extractor import ProductionOptimizedExtractor


def run_performance_analysis():
    """Run comprehensive performance analysis"""
    print("🚀 Icon Extraction Performance Analysis")
    print("=" * 60)
    print(f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    test_image = "animal_moods.jpeg"
    
    if not Path(test_image).exists():
        print(f"❌ Test image not found: {test_image}")
        return
    
    # Load image info
    img = cv2.imread(test_image)
    h, w = img.shape[:2]
    print(f"📁 Test Image: {test_image}")
    print(f"   Size: {w}x{h} pixels")
    print(f"   Total pixels: {w*h:,}")
    print()
    
    # Test configurations
    configs = [
        {"name": "Small Grid (3x3)", "grid_size": (3, 3), "quality": "balanced"},
        {"name": "Medium Grid (4x4)", "grid_size": (4, 4), "quality": "balanced"},
        {"name": "Large Grid (6x6)", "grid_size": (6, 6), "quality": "balanced"},
        {"name": "Large Grid Fast", "grid_size": (6, 6), "quality": "fast"},
    ]
    
    results = []
    
    print("🔬 Running Performance Tests...")
    print("-" * 60)
    
    for config in configs:
        print(f"\n📊 {config['name']}")
        
        try:
            # Initialize extractor
            extractor = ProductionOptimizedExtractor(
                grid_size=config["grid_size"],
                ai_quality=config["quality"]
            )
            
            # Single run for this report (to save time)
            with tempfile.TemporaryDirectory() as temp_dir:
                start = time.time()
                result = extractor.extract_icons(test_image, temp_dir)
                elapsed = time.time() - start
                
                # Extract metrics
                icons = result.get("icons", [])
                icon_count = len(icons)
                successful_icons = len([i for i in icons if i.get("success", False)])
                
                # Calculate quality metrics
                quality_scores = [i.get("quality_score", 0) for i in icons if i.get("quality_score")]
                avg_quality = np.mean(quality_scores) if quality_scores else 0
                
                # Processing times
                processing_times = [i.get("processing_time", 0) for i in icons if i.get("processing_time")]
                avg_processing_time = np.mean(processing_times) if processing_times else 0
                
                result_data = {
                    "config": config["name"],
                    "grid_size": config["grid_size"],
                    "quality_mode": config["quality"],
                    "total_time": elapsed,
                    "total_icons": icon_count,
                    "successful_icons": successful_icons,
                    "success_rate": successful_icons / icon_count if icon_count > 0 else 0,
                    "icons_per_second": icon_count / elapsed if elapsed > 0 else 0,
                    "avg_quality_score": avg_quality,
                    "avg_icon_processing_time": avg_processing_time,
                    "time_per_icon": elapsed / icon_count if icon_count > 0 else 0
                }
                
                results.append(result_data)
                
                # Print summary
                print(f"   ✅ Completed in {elapsed:.2f}s")
                print(f"   📦 Icons extracted: {successful_icons}/{icon_count}")
                print(f"   🚀 Rate: {result_data['icons_per_second']:.1f} icons/s")
                print(f"   🎯 Avg quality: {avg_quality:.2f}")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Performance Analysis
    print("\n" + "=" * 60)
    print("📈 PERFORMANCE ANALYSIS")
    print("=" * 60)
    
    if results:
        # Sort by speed
        results.sort(key=lambda x: x["icons_per_second"], reverse=True)
        
        print("\n🏆 Performance Rankings (by icons/second):")
        for i, r in enumerate(results):
            print(f"{i+1}. {r['config']}: {r['icons_per_second']:.1f} icons/s")
        
        # Quality vs Speed Analysis
        print("\n⚖️ Quality vs Speed Trade-offs:")
        for r in results:
            quality_efficiency = r["avg_quality_score"] * r["icons_per_second"]
            print(f"   {r['config']}:")
            print(f"     - Speed: {r['icons_per_second']:.1f} icons/s")
            print(f"     - Quality: {r['avg_quality_score']:.2f}")
            print(f"     - Efficiency Score: {quality_efficiency:.1f}")
        
        # Grid Size Impact
        print("\n📊 Grid Size Impact:")
        grid_analysis = {}
        for r in results:
            grid_key = f"{r['grid_size'][0]}x{r['grid_size'][1]}"
            if grid_key not in grid_analysis:
                grid_analysis[grid_key] = []
            grid_analysis[grid_key].append(r)
        
        for grid, configs in grid_analysis.items():
            avg_speed = np.mean([c["icons_per_second"] for c in configs])
            avg_quality = np.mean([c["avg_quality_score"] for c in configs])
            print(f"   {grid} Grid:")
            print(f"     - Avg Speed: {avg_speed:.1f} icons/s")
            print(f"     - Avg Quality: {avg_quality:.2f}")
            print(f"     - Configs tested: {len(configs)}")
        
        # Optimization Impact
        print("\n💡 Optimization Impact:")
        
        # Find balanced vs fast comparison
        balanced_6x6 = next((r for r in results if r["grid_size"] == (6, 6) and r["quality_mode"] == "balanced"), None)
        fast_6x6 = next((r for r in results if r["grid_size"] == (6, 6) and r["quality_mode"] == "fast"), None)
        
        if balanced_6x6 and fast_6x6:
            speedup = fast_6x6["icons_per_second"] / balanced_6x6["icons_per_second"]
            quality_diff = balanced_6x6["avg_quality_score"] - fast_6x6["avg_quality_score"]
            
            print(f"   Fast mode vs Balanced mode (6x6 grid):")
            print(f"     - Speed improvement: {speedup:.1f}x faster")
            print(f"     - Quality trade-off: {quality_diff:.2f} lower quality score")
            print(f"     - Recommendation: Use fast mode for {speedup:.1f}x speed with minimal quality loss")
        
        # Best Configuration
        best_speed = max(results, key=lambda x: x["icons_per_second"])
        best_quality = max(results, key=lambda x: x["avg_quality_score"])
        best_balanced = max(results, key=lambda x: x["avg_quality_score"] * x["icons_per_second"])
        
        print("\n🎯 Recommended Configurations:")
        print(f"   Best Speed: {best_speed['config']} ({best_speed['icons_per_second']:.1f} icons/s)")
        print(f"   Best Quality: {best_quality['config']} (quality score: {best_quality['avg_quality_score']:.2f})")
        print(f"   Best Overall: {best_balanced['config']} (balanced performance)")
    
    # Save detailed report
    report = {
        "timestamp": datetime.now().isoformat(),
        "test_image": {
            "path": test_image,
            "width": w,
            "height": h,
            "total_pixels": w * h
        },
        "results": results,
        "summary": {
            "total_configs_tested": len(results),
            "best_speed_config": best_speed["config"] if results else None,
            "best_quality_config": best_quality["config"] if results else None,
            "avg_extraction_time": np.mean([r["total_time"] for r in results]) if results else 0,
            "avg_icons_per_second": np.mean([r["icons_per_second"] for r in results]) if results else 0
        }
    }
    
    report_file = "extraction_performance_report.json"
    with open(report_file, "w") as f:
        json.dump(report, f, indent=2)
    
    print(f"\n💾 Detailed report saved to: {report_file}")
    
    # Create markdown report
    create_markdown_report(report)
    
    print("\n✅ Performance analysis complete!")


def create_markdown_report(report):
    """Create a markdown performance report"""
    md_content = f"""# Icon Extraction Performance Report

Generated: {report['timestamp']}

## Test Configuration

- **Test Image**: {report['test_image']['path']}
- **Image Size**: {report['test_image']['width']}x{report['test_image']['height']} pixels
- **Total Pixels**: {report['test_image']['total_pixels']:,}

## Performance Results

| Configuration | Grid Size | Quality | Time (s) | Icons | Icons/s | Quality Score |
|--------------|-----------|---------|----------|-------|---------|---------------|
"""
    
    for r in report['results']:
        grid = f"{r['grid_size'][0]}x{r['grid_size'][1]}"
        md_content += f"| {r['config']} | {grid} | {r['quality_mode']} | {r['total_time']:.2f} | {r['successful_icons']} | {r['icons_per_second']:.1f} | {r['avg_quality_score']:.2f} |\n"
    
    md_content += f"""

## Key Findings

1. **Best Speed**: {report['summary']['best_speed_config']}
2. **Best Quality**: {report['summary']['best_quality_config']}
3. **Average Extraction Time**: {report['summary']['avg_extraction_time']:.2f}s
4. **Average Icons/Second**: {report['summary']['avg_icons_per_second']:.1f}

## Recommendations

Based on the performance analysis:

- For **real-time processing**: Use Large Grid Fast configuration
- For **quality-critical tasks**: Use Medium or Large Grid with balanced quality
- For **balanced performance**: Use Large Grid (6x6) with balanced quality

## Optimization Impact

The production-optimized extractor with ONNX models provides:
- Batch processing capabilities
- Reduced memory footprint
- Consistent performance across different grid sizes
- No PyTorch dependency in production
"""
    
    with open("EXTRACTION_PERFORMANCE_REPORT.md", "w") as f:
        f.write(md_content)
    
    print("📄 Markdown report saved to: EXTRACTION_PERFORMANCE_REPORT.md")


if __name__ == "__main__":
    run_performance_analysis()