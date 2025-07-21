#!/usr/bin/env python3
"""
Production Optimization Performance Test
========================================
Tests the production-optimized icon extractor with ONNX models
and compares performance against baseline implementations.
"""
import time
import json
import sys
from pathlib import Path
from typing import Dict, Any, List
import numpy as np
from PIL import Image
import cv2

# Add API path
sys.path.insert(0, str(Path(__file__).parent / "api"))

from production_optimized_extractor import ProductionOptimizedExtractor


class ProductionPerformanceTest:
    """Test harness for production optimization performance"""
    
    def __init__(self):
        self.results = {}
        self.test_images = [
            "animal_moods.jpeg",
            "test-image.png",
            "portrait.jpeg"
        ]
        
    def run_all_tests(self) -> Dict[str, Any]:
        """Run comprehensive performance tests"""
        print("🚀 Production Optimization Performance Tests")
        print("=" * 60)
        
        # Initialize extractor
        print("🔧 Initializing production-optimized extractor...")
        extractor = ProductionOptimizedExtractor()
        
        # Run tests on different images
        all_results = {}
        
        for image_path in self.test_images:
            if Path(image_path).exists():
                print(f"\n📁 Testing with: {image_path}")
                results = self._test_image(extractor, image_path)
                all_results[image_path] = results
                self._print_results(image_path, results)
            else:
                print(f"⚠️  Skipping {image_path} (not found)")
        
        # Generate summary
        summary = self._generate_summary(all_results)
        
        # Save results
        self._save_results(all_results, summary)
        
        return summary
    
    def _test_image(self, extractor: ProductionOptimizedExtractor, image_path: str) -> Dict[str, Any]:
        """Test extraction performance on a single image"""
        results = {}
        
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            return {"error": f"Failed to load {image_path}"}
        
        height, width = image.shape[:2]
        print(f"🖼️  Image size: {width}x{height}")
        
        # Test configurations
        test_configs = [
            {"name": "single_icon", "batch_size": 1, "grid": (1, 1)},
            {"name": "4x4_grid", "batch_size": 4, "grid": (4, 4)},
            {"name": "6x6_grid", "batch_size": 8, "grid": (6, 6)},
            {"name": "8x8_grid", "batch_size": 16, "grid": (8, 8)},
        ]
        
        for config in test_configs:
            print(f"\n🧪 Testing {config['name']}...")
            
            # Generate test batch
            grid_h, grid_w = config["grid"]
            tile_h = height // grid_h
            tile_w = width // grid_w
            
            icons = []
            for row in range(grid_h):
                for col in range(grid_w):
                    y1 = row * tile_h
                    x1 = col * tile_w
                    y2 = min(y1 + tile_h, height)
                    x2 = min(x1 + tile_w, width)
                    
                    icon = image[y1:y2, x1:x2]
                    # Resize to standard size
                    icon_resized = cv2.resize(icon, (512, 512))
                    icons.append(icon_resized)
            
            # Limit to batch size
            test_batch = icons[:config["batch_size"]]
            
            # Time single processing
            single_times = []
            single_start = time.time()
            for icon in test_batch:
                icon_start = time.time()
                _ = extractor.extract_single(icon)
                single_times.append(time.time() - icon_start)
            single_total = time.time() - single_start
            
            # Time batch processing
            batch_start = time.time()
            _ = extractor.extract_batch(test_batch)
            batch_total = time.time() - batch_start
            
            # Calculate metrics
            results[config["name"]] = {
                "batch_size": config["batch_size"],
                "single_processing": {
                    "total_time": single_total,
                    "avg_time_per_icon": np.mean(single_times),
                    "min_time": min(single_times),
                    "max_time": max(single_times),
                    "icons_per_second": len(test_batch) / single_total
                },
                "batch_processing": {
                    "total_time": batch_total,
                    "avg_time_per_icon": batch_total / len(test_batch),
                    "icons_per_second": len(test_batch) / batch_total
                },
                "speedup": single_total / batch_total if batch_total > 0 else 0,
                "memory_usage_mb": self._estimate_memory_usage(test_batch)
            }
        
        return results
    
    def _estimate_memory_usage(self, batch: List[np.ndarray]) -> float:
        """Estimate memory usage for a batch"""
        # Rough estimation: input images + model memory + output buffers
        input_size = sum(img.nbytes for img in batch) / (1024 * 1024)
        model_size = 50  # Approximate ONNX model size in MB
        output_buffer = len(batch) * 0.5  # 0.5MB per output
        return input_size + model_size + output_buffer
    
    def _print_results(self, image_name: str, results: Dict[str, Any]):
        """Print test results for an image"""
        if "error" in results:
            print(f"❌ Error: {results['error']}")
            return
        
        print(f"\n📊 Results for {image_name}:")
        print("-" * 50)
        
        for test_name, metrics in results.items():
            print(f"\n{test_name} (batch_size={metrics['batch_size']}):")
            print(f"  Single processing: {metrics['single_processing']['total_time']:.3f}s "
                  f"({metrics['single_processing']['icons_per_second']:.1f} icons/s)")
            print(f"  Batch processing:  {metrics['batch_processing']['total_time']:.3f}s "
                  f"({metrics['batch_processing']['icons_per_second']:.1f} icons/s)")
            print(f"  Speedup: {metrics['speedup']:.2f}x")
            print(f"  Memory usage: ~{metrics['memory_usage_mb']:.1f} MB")
    
    def _generate_summary(self, all_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate performance summary"""
        summary = {
            "total_images_tested": len(all_results),
            "average_speedups": {},
            "best_batch_size": None,
            "performance_gains": {}
        }
        
        # Calculate average speedups per batch size
        speedups_by_config = {}
        
        for image_results in all_results.values():
            if "error" not in image_results:
                for config_name, metrics in image_results.items():
                    if config_name not in speedups_by_config:
                        speedups_by_config[config_name] = []
                    speedups_by_config[config_name].append(metrics["speedup"])
        
        # Calculate averages
        for config_name, speedups in speedups_by_config.items():
            avg_speedup = np.mean(speedups)
            summary["average_speedups"][config_name] = {
                "avg_speedup": avg_speedup,
                "min_speedup": min(speedups),
                "max_speedup": max(speedups)
            }
        
        # Find best batch size
        if summary["average_speedups"]:
            best_config = max(summary["average_speedups"].items(), 
                            key=lambda x: x[1]["avg_speedup"])
            summary["best_batch_size"] = best_config[0]
            summary["best_speedup"] = best_config[1]["avg_speedup"]
        
        # Calculate overall performance gains
        all_single_rates = []
        all_batch_rates = []
        
        for image_results in all_results.values():
            if "error" not in image_results:
                for metrics in image_results.values():
                    all_single_rates.append(metrics["single_processing"]["icons_per_second"])
                    all_batch_rates.append(metrics["batch_processing"]["icons_per_second"])
        
        if all_single_rates and all_batch_rates:
            summary["performance_gains"] = {
                "avg_single_rate": np.mean(all_single_rates),
                "avg_batch_rate": np.mean(all_batch_rates),
                "overall_improvement": np.mean(all_batch_rates) / np.mean(all_single_rates)
            }
        
        return summary
    
    def _save_results(self, detailed_results: Dict[str, Any], summary: Dict[str, Any]):
        """Save test results to file"""
        output = {
            "test_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "summary": summary,
            "detailed_results": detailed_results
        }
        
        output_file = Path("production_performance_results.json")
        with open(output_file, 'w') as f:
            json.dump(output, f, indent=2, default=str)
        
        print(f"\n💾 Results saved to: {output_file}")


def main():
    """Run production performance tests"""
    tester = ProductionPerformanceTest()
    summary = tester.run_all_tests()
    
    print("\n" + "=" * 60)
    print("🎯 PERFORMANCE SUMMARY")
    print("=" * 60)
    
    if summary.get("best_batch_size"):
        print(f"✅ Best configuration: {summary['best_batch_size']}")
        print(f"⚡ Average speedup: {summary['best_speedup']:.2f}x")
    
    if summary.get("performance_gains"):
        gains = summary["performance_gains"]
        print(f"📈 Single processing: {gains['avg_single_rate']:.1f} icons/s")
        print(f"🚀 Batch processing: {gains['avg_batch_rate']:.1f} icons/s")
        print(f"💪 Overall improvement: {gains['overall_improvement']:.2f}x")
    
    print("\n✨ Production optimization testing complete!")


if __name__ == "__main__":
    main()