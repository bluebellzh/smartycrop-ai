#!/usr/bin/env python3
"""
Test all hair cleaning methods on portrait_result.png
"""
import os
import sys
from PIL import Image
import numpy as np
import matplotlib.pyplot as plt

# Add API directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from portrait_hair_internal_cleaner import PortraitHairInternalCleaner
from portrait_hair_refinement_v2 import PortraitHairRefinementV2
from portrait_hair_deep_cleaner import PortraitHairDeepCleaner
from portrait_ultra_clean import PortraitUltraClean

def test_all_methods():
    """Test all hair cleaning methods"""
    
    # Input image
    input_image = "portrait_result.png"
    
    if not os.path.exists(input_image):
        print(f"Error: {input_image} not found!")
        return
    
    # Load image
    image = Image.open(input_image)
    print(f"Loaded image: {image.size}, mode: {image.mode}")
    
    # Method 1: Internal Cleaner (moderate)
    print("\n1. Testing Internal Cleaner...")
    cleaner1 = PortraitHairInternalCleaner()
    # Adjust for more aggressive cleaning
    cleaner1.gray_threshold_low = 130
    cleaner1.gray_threshold_high = 200
    result1 = cleaner1.clean_hair_internal(image)
    result1.save("result_internal_clean.png")
    
    # Method 2: Deep Cleaner (aggressive)
    print("\n2. Testing Deep Cleaner...")
    cleaner2 = PortraitHairDeepCleaner()
    cleaner2.internal_shadow_threshold = 140  # More aggressive
    result2 = cleaner2.deep_clean_portrait(image)
    result2.save("result_deep_clean.png")
    
    # Method 3: Ultra Clean (very aggressive)
    print("\n3. Testing Ultra Clean...")
    cleaner3 = PortraitUltraClean()
    result3 = cleaner3.ultra_clean(image)
    result3.save("result_ultra_clean.png")
    
    # Method 4: Ultra Clean with extreme parameters
    print("\n4. Testing Ultra Clean Extreme...")
    cleaner4 = PortraitUltraClean()
    cleaner4.background_threshold = 90  # Extremely aggressive
    cleaner4.saturation_threshold = 70
    cleaner4.alpha_cutoff = 220
    result4 = cleaner4.ultra_clean(image)
    result4.save("result_ultra_extreme.png")
    
    # Method 5: Combined approach - Deep then Ultra
    print("\n5. Testing Combined (Deep + Ultra)...")
    intermediate = cleaner2.deep_clean_portrait(image)
    result5 = cleaner3.ultra_clean(intermediate)
    result5.save("result_combined.png")
    
    # Create comprehensive comparison
    create_comprehensive_comparison(image, result1, result2, result3, result4, result5)
    
    # Create detailed hair region comparison
    create_hair_detail_comparison(image, result3, result4, result5)
    
    print("\n✅ All methods tested successfully!")
    print("\nOutput files:")
    print("- result_internal_clean.png (Internal Cleaner)")
    print("- result_deep_clean.png (Deep Cleaner)")
    print("- result_ultra_clean.png (Ultra Clean)")
    print("- result_ultra_extreme.png (Ultra Extreme)")
    print("- result_combined.png (Combined)")
    print("- comprehensive_comparison.png")
    print("- hair_detail_comparison.png")

def create_comprehensive_comparison(original, r1, r2, r3, r4, r5):
    """Create comprehensive visual comparison"""
    
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    
    # Original
    axes[0, 0].imshow(original)
    axes[0, 0].set_title("Original AI Result", fontsize=14, fontweight='bold')
    axes[0, 0].axis('off')
    
    # Internal Clean
    axes[0, 1].imshow(r1)
    axes[0, 1].set_title("Internal Cleaner\n(Moderate)", fontsize=14)
    axes[0, 1].axis('off')
    
    # Deep Clean
    axes[0, 2].imshow(r2)
    axes[0, 2].set_title("Deep Cleaner\n(Aggressive)", fontsize=14)
    axes[0, 2].axis('off')
    
    # Ultra Clean
    axes[1, 0].imshow(r3)
    axes[1, 0].set_title("Ultra Clean\n(Very Aggressive)", fontsize=14)
    axes[1, 0].axis('off')
    
    # Ultra Extreme
    axes[1, 1].imshow(r4)
    axes[1, 1].set_title("Ultra Extreme\n(Maximum)", fontsize=14)
    axes[1, 1].axis('off')
    
    # Combined
    axes[1, 2].imshow(r5)
    axes[1, 2].set_title("Combined\n(Deep + Ultra)", fontsize=14)
    axes[1, 2].axis('off')
    
    plt.suptitle("Hair Internal Background Removal - All Methods", fontsize=18, fontweight='bold')
    plt.tight_layout()
    plt.savefig("comprehensive_comparison.png", dpi=200, bbox_inches='tight')
    plt.close()

def create_hair_detail_comparison(original, ultra, extreme, combined):
    """Create detailed hair region comparison"""
    
    # Define hair region (top portion)
    w, h = original.size
    left = int(w * 0.25)
    top = 0
    right = int(w * 0.75)
    bottom = int(h * 0.4)
    
    # Crop all images
    orig_crop = original.crop((left, top, right, bottom))
    ultra_crop = ultra.crop((left, top, right, bottom))
    extreme_crop = extreme.crop((left, top, right, bottom))
    combined_crop = combined.crop((left, top, right, bottom))
    
    # Create figure
    fig, axes = plt.subplots(2, 2, figsize=(12, 12))
    
    axes[0, 0].imshow(orig_crop)
    axes[0, 0].set_title("Original - Hair Detail", fontsize=14)
    axes[0, 0].axis('off')
    
    axes[0, 1].imshow(ultra_crop)
    axes[0, 1].set_title("Ultra Clean - Hair Detail", fontsize=14)
    axes[0, 1].axis('off')
    
    axes[1, 0].imshow(extreme_crop)
    axes[1, 0].set_title("Ultra Extreme - Hair Detail", fontsize=14)
    axes[1, 0].axis('off')
    
    axes[1, 1].imshow(combined_crop)
    axes[1, 1].set_title("Combined - Hair Detail", fontsize=14)
    axes[1, 1].axis('off')
    
    plt.suptitle("Hair Region Detail Analysis", fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig("hair_detail_comparison.png", dpi=250, bbox_inches='tight')
    plt.close()

def analyze_alpha_changes():
    """Analyze and visualize alpha channel changes"""
    
    # Load images
    original = np.array(Image.open("portrait_result.png"))
    ultra = np.array(Image.open("result_ultra_clean.png"))
    extreme = np.array(Image.open("result_ultra_extreme.png"))
    
    # Extract alpha channels
    alpha_orig = original[:, :, 3]
    alpha_ultra = ultra[:, :, 3]
    alpha_extreme = extreme[:, :, 3]
    
    # Create difference maps
    diff_ultra = alpha_orig.astype(float) - alpha_ultra.astype(float)
    diff_extreme = alpha_orig.astype(float) - alpha_extreme.astype(float)
    
    # Visualize
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    # Alpha channels
    axes[0, 0].imshow(alpha_orig, cmap='gray')
    axes[0, 0].set_title("Original Alpha")
    axes[0, 0].axis('off')
    
    axes[0, 1].imshow(alpha_ultra, cmap='gray')
    axes[0, 1].set_title("Ultra Clean Alpha")
    axes[0, 1].axis('off')
    
    axes[0, 2].imshow(alpha_extreme, cmap='gray')
    axes[0, 2].set_title("Ultra Extreme Alpha")
    axes[0, 2].axis('off')
    
    # Difference maps
    axes[1, 0].imshow(diff_ultra > 0, cmap='hot')
    axes[1, 0].set_title("Pixels Removed (Ultra)")
    axes[1, 0].axis('off')
    
    axes[1, 1].imshow(diff_extreme > 0, cmap='hot')
    axes[1, 1].set_title("Pixels Removed (Extreme)")
    axes[1, 1].axis('off')
    
    # Statistics
    removed_ultra = np.sum(diff_ultra > 0)
    removed_extreme = np.sum(diff_extreme > 0)
    
    axes[1, 2].text(0.1, 0.7, f"Ultra Clean:\n{removed_ultra:,} pixels removed", 
                    fontsize=14, transform=axes[1, 2].transAxes)
    axes[1, 2].text(0.1, 0.4, f"Ultra Extreme:\n{removed_extreme:,} pixels removed", 
                    fontsize=14, transform=axes[1, 2].transAxes)
    axes[1, 2].axis('off')
    
    plt.suptitle("Alpha Channel Analysis", fontsize=16)
    plt.tight_layout()
    plt.savefig("alpha_analysis.png", dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"\nAlpha Analysis:")
    print(f"- Ultra Clean removed: {removed_ultra:,} pixels")
    print(f"- Ultra Extreme removed: {removed_extreme:,} pixels")

if __name__ == "__main__":
    print("Testing all hair cleaning methods on portrait_result.png...")
    
    # Run all tests
    test_all_methods()
    
    # Analyze alpha changes
    print("\nAnalyzing alpha channel changes...")
    analyze_alpha_changes()
    
    print("\nAll tests completed!")