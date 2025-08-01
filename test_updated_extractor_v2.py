#!/usr/bin/env python3
"""
Test the updated production_optimized_extractor_v2.py
with ultra-clean hair as default for portrait mode
"""
import os
import sys
import time
import shutil
from PIL import Image

# Add API directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from production_optimized_extractor_v2 import ProductionOptimizedExtractorV2

def test_portrait_with_ultra_clean():
    """Test portrait extraction with ultra-clean as default"""
    
    input_image = "portrait_result.png"
    
    if not os.path.exists(input_image):
        print(f"Error: {input_image} not found!")
        return
    
    print("Testing Updated Production Extractor V2")
    print("=" * 60)
    
    # Test 1: Portrait mode with default settings (ultra_clean_hair=True)
    print("\nTest 1: Portrait mode with default settings")
    print("-" * 40)
    
    output_dir = "test_v2_portrait_default"
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    
    extractor = ProductionOptimizedExtractorV2(
        grid_size=(1, 1),
        mode="portrait",
        ai_quality="balanced"
        # ultra_clean_hair defaults to True
    )
    
    start = time.time()
    result = extractor.extract_icons(input_image, output_dir)
    elapsed = time.time() - start
    
    print(f"✅ Processed in {elapsed:.2f}s")
    if 'quality_stats' in result:
        print(f"   Quality score: {result['quality_stats']['avg_score']:.3f}")
    else:
        print(f"   Result keys: {list(result.keys())}")
    
    # Test 2: Portrait mode with ultra_clean_hair explicitly disabled
    print("\nTest 2: Portrait mode with ultra_clean disabled")
    print("-" * 40)
    
    output_dir2 = "test_v2_portrait_no_ultra"
    if os.path.exists(output_dir2):
        shutil.rmtree(output_dir2)
    
    extractor2 = ProductionOptimizedExtractorV2(
        grid_size=(1, 1),
        mode="portrait",
        ai_quality="balanced",
        ultra_clean_hair=False  # Explicitly disable
    )
    
    start = time.time()
    result2 = extractor2.extract_icons(input_image, output_dir2)
    elapsed2 = time.time() - start
    
    print(f"✅ Processed in {elapsed2:.2f}s")
    if 'quality_stats' in result2:
        print(f"   Quality score: {result2['quality_stats']['avg_score']:.3f}")
    
    # Test 3: Icon mode (should not use ultra clean)
    print("\nTest 3: Icon mode (no hair processing)")
    print("-" * 40)
    
    output_dir3 = "test_v2_icon_mode"
    if os.path.exists(output_dir3):
        shutil.rmtree(output_dir3)
    
    extractor3 = ProductionOptimizedExtractorV2(
        grid_size=(1, 1),
        mode="icon",
        ai_quality="balanced"
    )
    
    start = time.time()
    result3 = extractor3.extract_icons(input_image, output_dir3)
    elapsed3 = time.time() - start
    
    print(f"✅ Processed in {elapsed3:.2f}s")
    if 'quality_stats' in result3:
        print(f"   Quality score: {result3['quality_stats']['avg_score']:.3f}")
    
    # Create comparison
    create_visual_comparison()
    
    print("\n" + "=" * 60)
    print("✅ All tests complete!")
    print("\nGenerated directories:")
    print("- test_v2_portrait_default/ (with ultra-clean)")
    print("- test_v2_portrait_no_ultra/ (without ultra-clean)")
    print("- test_v2_icon_mode/ (icon mode)")

def create_visual_comparison():
    """Create a visual comparison of the results"""
    import matplotlib.pyplot as plt
    
    # Load images
    original = Image.open("portrait_result.png")
    
    # Try to load results
    results = []
    
    if os.path.exists("test_v2_portrait_default/ai_icon_r01_c01.png"):
        img1 = Image.open("test_v2_portrait_default/ai_icon_r01_c01.png")
        results.append(("Portrait with Ultra-Clean\n(Default)", img1))
    
    if os.path.exists("test_v2_portrait_no_ultra/ai_icon_r01_c01.png"):
        img2 = Image.open("test_v2_portrait_no_ultra/ai_icon_r01_c01.png")
        results.append(("Portrait without Ultra-Clean", img2))
    
    if os.path.exists("test_v2_icon_mode/ai_icon_r01_c01.png"):
        img3 = Image.open("test_v2_icon_mode/ai_icon_r01_c01.png")
        results.append(("Icon Mode", img3))
    
    if not results:
        print("No results to compare")
        return
    
    # Create figure
    fig, axes = plt.subplots(1, len(results) + 1, figsize=(5 * (len(results) + 1), 5))
    
    # Show original
    axes[0].imshow(original)
    axes[0].set_title("Original", fontsize=14)
    axes[0].axis('off')
    
    # Show results
    for i, (title, img) in enumerate(results):
        axes[i+1].imshow(img)
        axes[i+1].set_title(title, fontsize=12)
        axes[i+1].axis('off')
    
    plt.suptitle("Updated Extractor V2 Comparison", fontsize=16)
    plt.tight_layout()
    plt.savefig("updated_extractor_v2_comparison.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("\nSaved comparison to: updated_extractor_v2_comparison.png")

if __name__ == "__main__":
    test_portrait_with_ultra_clean()