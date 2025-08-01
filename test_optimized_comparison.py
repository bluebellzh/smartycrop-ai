#!/usr/bin/env python3
"""
Test and compare optimized vs original ultra clean
"""
import os
import sys
import time
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from portrait_ultra_clean import PortraitUltraClean
from portrait_ultra_clean_optimized import PortraitUltraCleanOptimized

def test_performance_comparison():
    """Compare performance between original and optimized versions"""
    
    # Test image
    image_path = "portrait_result.png"
    image = Image.open(image_path)
    
    print("Performance Comparison: Original vs Optimized")
    print("=" * 60)
    print(f"Image size: {image.size}")
    print()
    
    # Test original
    print("Testing Original Ultra Clean...")
    cleaner_orig = PortraitUltraClean()
    
    times_orig = []
    for i in range(5):
        start = time.time()
        result_orig = cleaner_orig.ultra_clean(image)
        elapsed = time.time() - start
        times_orig.append(elapsed)
        print(f"  Run {i+1}: {elapsed:.3f}s")
    
    avg_orig = np.mean(times_orig)
    std_orig = np.std(times_orig)
    print(f"  Average: {avg_orig:.3f} ± {std_orig:.3f}s")
    
    # Test optimized
    print("\nTesting Optimized Ultra Clean...")
    cleaner_opt = PortraitUltraCleanOptimized()
    
    times_opt = []
    for i in range(5):
        start = time.time()
        result_opt = cleaner_opt.ultra_clean_fast(image)
        elapsed = time.time() - start
        times_opt.append(elapsed)
        print(f"  Run {i+1}: {elapsed:.3f}s")
    
    avg_opt = np.mean(times_opt)
    std_opt = np.std(times_opt)
    print(f"  Average: {avg_opt:.3f} ± {std_opt:.3f}s")
    
    # Calculate speedup
    speedup = avg_orig / avg_opt
    print(f"\n🚀 Speedup: {speedup:.2f}x faster")
    print(f"Time saved: {avg_orig - avg_opt:.3f}s per image")
    
    # Save results
    result_orig.save("result_ultra_original.png")
    result_opt.save("result_ultra_optimized.png")
    
    return result_orig, result_opt, speedup

def test_quality_comparison(original, optimized):
    """Compare quality between original and optimized results"""
    
    # Load input for reference
    input_image = Image.open("portrait_result.png")
    
    # Create comparison figure
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    
    # Row 1: Full images
    axes[0, 0].imshow(input_image)
    axes[0, 0].set_title("Input Image", fontsize=14)
    axes[0, 0].axis('off')
    
    axes[0, 1].imshow(original)
    axes[0, 1].set_title("Original Ultra Clean", fontsize=14)
    axes[0, 1].axis('off')
    
    axes[0, 2].imshow(optimized)
    axes[0, 2].set_title("Optimized Ultra Clean", fontsize=14)
    axes[0, 2].axis('off')
    
    # Row 2: Hair region zoom
    w, h = input_image.size
    crop_box = (int(w*0.25), 0, int(w*0.75), int(h*0.4))
    
    axes[1, 0].imshow(input_image.crop(crop_box))
    axes[1, 0].set_title("Input - Hair Detail", fontsize=14)
    axes[1, 0].axis('off')
    
    axes[1, 1].imshow(original.crop(crop_box))
    axes[1, 1].set_title("Original - Hair Detail", fontsize=14)
    axes[1, 1].axis('off')
    
    axes[1, 2].imshow(optimized.crop(crop_box))
    axes[1, 2].set_title("Optimized - Hair Detail", fontsize=14)
    axes[1, 2].axis('off')
    
    plt.suptitle("Quality Comparison: Original vs Optimized", fontsize=16)
    plt.tight_layout()
    plt.savefig("quality_comparison_optimized.png", dpi=200, bbox_inches='tight')
    plt.close()

def test_different_optimization_levels():
    """Test different optimization settings"""
    
    image = Image.open("portrait_result.png")
    
    print("\nTesting Different Optimization Levels")
    print("=" * 60)
    
    # Create cleaners with different settings
    configs = [
        ("Maximum Speed", {
            "use_fast_morphology": True,
            "skip_convex_hull": True,
            "use_simple_gap_fill": True,
            "downsample_for_detection": True
        }),
        ("Balanced", {
            "use_fast_morphology": True,
            "skip_convex_hull": True,
            "use_simple_gap_fill": False,
            "downsample_for_detection": False
        }),
        ("Quality Priority", {
            "use_fast_morphology": False,
            "skip_convex_hull": False,
            "use_simple_gap_fill": False,
            "downsample_for_detection": False
        })
    ]
    
    results = []
    
    for name, config in configs:
        print(f"\nTesting {name}...")
        cleaner = PortraitUltraCleanOptimized()
        
        # Apply configuration
        for key, value in config.items():
            setattr(cleaner, key, value)
        
        # Time it
        start = time.time()
        result = cleaner.ultra_clean_fast(image)
        elapsed = time.time() - start
        
        print(f"  Time: {elapsed:.3f}s")
        
        # Save result
        filename = f"result_opt_{name.lower().replace(' ', '_')}.png"
        result.save(filename)
        
        results.append((name, result, elapsed))
    
    # Create comparison of optimization levels
    create_optimization_comparison(image, results)
    
    return results

def create_optimization_comparison(input_image, results):
    """Create visual comparison of optimization levels"""
    
    fig, axes = plt.subplots(1, len(results) + 1, figsize=(20, 5))
    
    # Input
    axes[0].imshow(input_image)
    axes[0].set_title("Input", fontsize=14)
    axes[0].axis('off')
    
    # Results
    for i, (name, result, elapsed) in enumerate(results):
        axes[i+1].imshow(result)
        axes[i+1].set_title(f"{name}\n({elapsed:.2f}s)", fontsize=14)
        axes[i+1].axis('off')
    
    plt.suptitle("Optimization Levels Comparison", fontsize=16)
    plt.tight_layout()
    plt.savefig("optimization_levels_comparison.png", dpi=150, bbox_inches='tight')
    plt.close()

def create_performance_chart(speedup):
    """Create performance improvement visualization"""
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # Bar chart
    methods = ['Original\nUltra Clean', 'Optimized\nUltra Clean']
    times = [1.0, 1.0/speedup]  # Normalized times
    
    bars = ax1.bar(methods, times, color=['#FF6B6B', '#51CF66'])
    ax1.set_ylabel('Relative Time', fontsize=12)
    ax1.set_title('Processing Time Comparison', fontsize=14)
    ax1.set_ylim(0, 1.2)
    
    # Add speedup label
    for bar, time in zip(bars, times):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                f'{time:.2f}x', ha='center', va='bottom', fontsize=12)
    
    # Speedup visualization
    ax2.text(0.5, 0.5, f'{speedup:.1f}x\nFASTER', 
             ha='center', va='center', fontsize=48, fontweight='bold',
             color='#51CF66', transform=ax2.transAxes)
    ax2.axis('off')
    ax2.set_title('Performance Improvement', fontsize=14)
    
    plt.tight_layout()
    plt.savefig('performance_improvement.png', dpi=150, bbox_inches='tight')
    plt.close()

if __name__ == "__main__":
    print("Testing Optimized Ultra Clean")
    print("=" * 60)
    
    # Performance comparison
    original, optimized, speedup = test_performance_comparison()
    
    # Quality comparison
    test_quality_comparison(original, optimized)
    
    # Different optimization levels
    opt_results = test_different_optimization_levels()
    
    # Create performance chart
    create_performance_chart(speedup)
    
    print("\n" + "=" * 60)
    print("✅ Testing complete!")
    print("\nGenerated files:")
    print("- result_ultra_original.png (Original algorithm)")
    print("- result_ultra_optimized.png (Optimized algorithm)")
    print("- result_opt_*.png (Different optimization levels)")
    print("\nComparison charts:")
    print("- quality_comparison_optimized.png")
    print("- optimization_levels_comparison.png")
    print("- performance_improvement.png")