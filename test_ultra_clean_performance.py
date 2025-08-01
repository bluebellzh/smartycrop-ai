#!/usr/bin/env python3
"""
Performance test for portrait_ultra_clean.py
"""
import os
import sys
import time
import psutil
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from memory_profiler import profile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from portrait_ultra_clean import PortraitUltraClean
from portrait_hair_internal_cleaner import PortraitHairInternalCleaner
from portrait_hair_deep_cleaner import PortraitHairDeepCleaner

def measure_performance():
    """Measure performance of different cleaning methods"""
    
    # Test image
    image_path = "portrait_result.png"
    image = Image.open(image_path)
    
    # Get image info
    width, height = image.size
    total_pixels = width * height
    print(f"Image size: {width}x{height} = {total_pixels:,} pixels")
    print(f"Image mode: {image.mode}")
    print("-" * 60)
    
    # Test configurations
    methods = [
        ("Ultra Clean", PortraitUltraClean(), lambda c, img: c.ultra_clean(img)),
        ("Internal Cleaner", PortraitHairInternalCleaner(), lambda c, img: c.clean_hair_internal(img)),
        ("Deep Cleaner", PortraitHairDeepCleaner(), lambda c, img: c.deep_clean_portrait(img)),
    ]
    
    results = []
    
    for name, cleaner, process_func in methods:
        print(f"\nTesting {name}...")
        
        # Memory before
        process = psutil.Process(os.getpid())
        mem_before = process.memory_info().rss / 1024 / 1024  # MB
        
        # Time measurement
        start_time = time.time()
        
        # Process image
        result = process_func(cleaner, image)
        
        # Time taken
        elapsed_time = time.time() - start_time
        
        # Memory after
        mem_after = process.memory_info().rss / 1024 / 1024  # MB
        mem_used = mem_after - mem_before
        
        # Pixels per second
        pixels_per_sec = total_pixels / elapsed_time
        
        results.append({
            'name': name,
            'time': elapsed_time,
            'memory': mem_used,
            'pixels_per_sec': pixels_per_sec
        })
        
        print(f"  Time: {elapsed_time:.3f} seconds")
        print(f"  Memory used: {mem_used:.1f} MB")
        print(f"  Speed: {pixels_per_sec:,.0f} pixels/second")
    
    # Create comparison chart
    create_performance_chart(results)
    
    return results

def test_different_image_sizes():
    """Test performance with different image sizes"""
    
    # Load original image
    original = Image.open("portrait_result.png")
    
    # Test sizes
    sizes = [
        (512, 512),
        (1024, 1024),
        (2048, 2048),
        (4096, 4096)
    ]
    
    cleaner = PortraitUltraClean()
    results = []
    
    print("\nTesting Ultra Clean with different image sizes:")
    print("-" * 60)
    
    for size in sizes:
        # Resize image
        test_img = original.resize(size, Image.Resampling.LANCZOS)
        
        # Ensure RGBA
        if test_img.mode != 'RGBA':
            test_img = test_img.convert('RGBA')
        
        total_pixels = size[0] * size[1]
        
        # Measure time
        start_time = time.time()
        try:
            result = cleaner.ultra_clean(test_img)
            elapsed_time = time.time() - start_time
            
            results.append({
                'size': f"{size[0]}x{size[1]}",
                'pixels': total_pixels,
                'time': elapsed_time,
                'pixels_per_sec': total_pixels / elapsed_time
            })
            
            print(f"{size[0]}x{size[1]}: {elapsed_time:.3f}s ({total_pixels/elapsed_time:,.0f} pixels/s)")
        except Exception as e:
            print(f"{size[0]}x{size[1]}: Failed - {str(e)}")
    
    return results

def profile_memory_usage():
    """Profile memory usage of ultra clean"""
    
    @profile
    def run_ultra_clean():
        image = Image.open("portrait_result.png")
        cleaner = PortraitUltraClean()
        result = cleaner.ultra_clean(image)
        return result
    
    print("\nMemory profiling Ultra Clean:")
    print("-" * 60)
    result = run_ultra_clean()

def analyze_bottlenecks():
    """Analyze performance bottlenecks"""
    
    import cProfile
    import pstats
    from io import StringIO
    
    print("\nProfiling Ultra Clean for bottlenecks:")
    print("-" * 60)
    
    # Create profiler
    profiler = cProfile.Profile()
    
    # Profile the function
    profiler.enable()
    
    image = Image.open("portrait_result.png")
    cleaner = PortraitUltraClean()
    result = cleaner.ultra_clean(image)
    
    profiler.disable()
    
    # Get statistics
    s = StringIO()
    ps = pstats.Stats(profiler, stream=s).sort_stats('cumulative')
    ps.print_stats(20)  # Top 20 functions
    
    print(s.getvalue())

def create_performance_chart(results):
    """Create performance comparison chart"""
    
    methods = [r['name'] for r in results]
    times = [r['time'] for r in results]
    memory = [r['memory'] for r in results]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # Time comparison
    bars1 = ax1.bar(methods, times, color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
    ax1.set_ylabel('Time (seconds)')
    ax1.set_title('Processing Time Comparison')
    
    # Add value labels
    for bar, time in zip(bars1, times):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{time:.2f}s', ha='center', va='bottom')
    
    # Memory comparison
    bars2 = ax2.bar(methods, memory, color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
    ax2.set_ylabel('Memory (MB)')
    ax2.set_title('Memory Usage Comparison')
    
    # Add value labels
    for bar, mem in zip(bars2, memory):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{mem:.1f}MB', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig('performance_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()

def optimize_ultra_clean():
    """Test optimized version of ultra clean"""
    
    print("\nTesting optimization strategies:")
    print("-" * 60)
    
    image = Image.open("portrait_result.png")
    
    # Original
    cleaner1 = PortraitUltraClean()
    start = time.time()
    result1 = cleaner1.ultra_clean(image)
    time1 = time.time() - start
    print(f"Original Ultra Clean: {time1:.3f}s")
    
    # Test with reduced operations
    # You could modify the cleaner to skip certain steps
    # For example, skip convex hull calculation, use simpler filters, etc.
    
    print("\nOptimization suggestions:")
    print("1. Use numpy operations instead of loops where possible")
    print("2. Reduce kernel sizes for morphological operations")
    print("3. Use approximate algorithms (e.g., skip convex hull)")
    print("4. Process in chunks for very large images")
    print("5. Use numba JIT compilation for critical loops")

if __name__ == "__main__":
    print("Performance Analysis for Portrait Ultra Clean")
    print("=" * 60)
    
    # Basic performance test
    results = measure_performance()
    
    # Test different sizes
    size_results = test_different_image_sizes()
    
    # Memory profiling (requires memory_profiler: pip install memory-profiler)
    try:
        profile_memory_usage()
    except:
        print("\nMemory profiling skipped (install memory-profiler)")
    
    # Bottleneck analysis
    analyze_bottlenecks()
    
    # Optimization test
    optimize_ultra_clean()
    
    print("\n" + "=" * 60)
    print("Performance analysis complete!")
    print("Check performance_comparison.png for visual results")