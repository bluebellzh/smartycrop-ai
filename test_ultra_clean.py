#!/usr/bin/env python3
"""Test ultra aggressive cleaning"""
import sys
import os
from PIL import Image
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from portrait_ultra_clean import PortraitUltraClean
from portrait_hair_internal_cleaner import PortraitHairInternalCleaner

def test_ultra_vs_normal():
    """Compare ultra cleaning with normal cleaning"""
    
    # Load processed portrait
    image_path = "portrait_result.png"
    image = Image.open(image_path)
    
    # Method 1: Ultra Clean
    print("Testing Ultra Clean...")
    cleaner_ultra = PortraitUltraClean()
    result_ultra = cleaner_ultra.ultra_clean(image)
    result_ultra.save("portrait_ultra_cleaned.png")
    
    # Method 2: Ultra Clean with adjusted parameters
    print("\nTesting Ultra Clean with custom parameters...")
    cleaner_custom = PortraitUltraClean()
    cleaner_custom.background_threshold = 100  # Even more aggressive
    cleaner_custom.saturation_threshold = 60  # Remove more colors
    cleaner_custom.alpha_cutoff = 200  # Higher cutoff
    result_custom = cleaner_custom.ultra_clean(image)
    result_custom.save("portrait_ultra_custom.png")
    
    # Create visual comparison
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    axes[0].imshow(image)
    axes[0].set_title("Original Processed")
    axes[0].axis('off')
    
    axes[1].imshow(result_ultra)
    axes[1].set_title("Ultra Clean (Default)")
    axes[1].axis('off')
    
    axes[2].imshow(result_custom)
    axes[2].set_title("Ultra Clean (Custom)")
    axes[2].axis('off')
    
    plt.tight_layout()
    plt.savefig("ultra_clean_comparison.png", dpi=150, bbox_inches='tight')
    plt.show()
    
    # Also create a zoomed view of hair region
    create_hair_zoom_comparison(image, result_ultra, result_custom)
    
    print("\n✅ Results saved:")
    print("- portrait_ultra_cleaned.png")
    print("- portrait_ultra_custom.png")
    print("- ultra_clean_comparison.png")
    print("- hair_region_zoom.png")

def create_hair_zoom_comparison(original, ultra, custom):
    """Create zoomed comparison of hair region"""
    
    # Get dimensions
    w, h = original.size
    
    # Define hair region to zoom (top-center)
    left = int(w * 0.3)
    top = 0
    right = int(w * 0.7)
    bottom = int(h * 0.35)
    
    # Crop all images
    orig_crop = original.crop((left, top, right, bottom))
    ultra_crop = ultra.crop((left, top, right, bottom))
    custom_crop = custom.crop((left, top, right, bottom))
    
    # Create figure
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    axes[0].imshow(orig_crop)
    axes[0].set_title("Original - Hair Region", fontsize=16)
    axes[0].axis('off')
    
    axes[1].imshow(ultra_crop)
    axes[1].set_title("Ultra Clean - Hair Region", fontsize=16)
    axes[1].axis('off')
    
    axes[2].imshow(custom_crop)
    axes[2].set_title("Ultra Custom - Hair Region", fontsize=16)
    axes[2].axis('off')
    
    plt.suptitle("Hair Region Detail Comparison", fontsize=18)
    plt.tight_layout()
    plt.savefig("hair_region_zoom.png", dpi=200, bbox_inches='tight')

if __name__ == "__main__":
    test_ultra_vs_normal()