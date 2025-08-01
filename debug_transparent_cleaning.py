#!/usr/bin/env python3
"""
Debug transparent cleaning to see what's being detected
"""
import os
import sys
import cv2
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from portrait_ultra_clean_transparent import PortraitUltraCleanTransparent

def debug_transparent_cleaning():
    """Debug what the transparent cleaner is detecting"""
    
    # Load input
    image = Image.open("portrait_result.png")
    img_array = np.array(image)
    rgb = img_array[:, :, :3]
    alpha = img_array[:, :, 3]
    h, w = rgb.shape[:2]
    
    print("Debugging Transparent Cleaning")
    print("=" * 60)
    
    # Create cleaner
    cleaner = PortraitUltraCleanTransparent()
    
    # Step 1: Check hair boundary detection
    hair_boundary = cleaner._find_hair_boundary(alpha, h, w)
    print(f"Hair boundary pixels: {np.sum(hair_boundary):,}")
    
    # Step 2: Check artifact detection
    internal_artifacts = cleaner._find_internal_artifacts(rgb, alpha, hair_boundary)
    print(f"Internal artifact pixels detected: {np.sum(internal_artifacts):,}")
    
    # Let's manually check what should be detected
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    saturation = hsv[:, :, 1]
    
    # Create visualization
    fig, axes = plt.subplots(3, 3, figsize=(15, 15))
    
    # Row 1: Basic analysis
    axes[0, 0].imshow(image)
    axes[0, 0].set_title("Original Image")
    axes[0, 0].axis('off')
    
    axes[0, 1].imshow(alpha, cmap='gray')
    axes[0, 1].set_title(f"Alpha Channel\nMin: {alpha.min()}, Max: {alpha.max()}")
    axes[0, 1].axis('off')
    
    axes[0, 2].imshow(gray, cmap='gray')
    axes[0, 2].set_title(f"Grayscale\nMin: {gray.min()}, Max: {gray.max()}")
    axes[0, 2].axis('off')
    
    # Row 2: Detection criteria
    axes[1, 0].imshow(hair_boundary, cmap='hot')
    axes[1, 0].set_title(f"Hair Boundary\n{np.sum(hair_boundary):,} pixels")
    axes[1, 1].axis('off')
    
    # Show what pixels meet our criteria
    light_pixels = gray > cleaner.artifact_gray_threshold
    axes[1, 1].imshow(light_pixels, cmap='hot')
    axes[1, 1].set_title(f"Light Pixels (>{cleaner.artifact_gray_threshold})\n{np.sum(light_pixels):,} pixels")
    axes[1, 1].axis('off')
    
    low_sat = saturation < cleaner.saturation_threshold
    axes[1, 2].imshow(low_sat, cmap='hot')
    axes[1, 2].set_title(f"Low Saturation (<{cleaner.saturation_threshold})\n{np.sum(low_sat):,} pixels")
    axes[1, 2].axis('off')
    
    # Row 3: Combined criteria
    semi_transparent = (alpha > 30) & (alpha < 200)
    axes[2, 0].imshow(semi_transparent, cmap='hot')
    axes[2, 0].set_title(f"Semi-transparent (30<α<200)\n{np.sum(semi_transparent):,} pixels")
    axes[2, 0].axis('off')
    
    # Manual artifact detection
    manual_artifacts = (
        hair_boundary & 
        (gray > 140) &  # Light
        (saturation < 40) &  # Low saturation
        (alpha > 30) & (alpha < 200)  # Semi-transparent
    )
    axes[2, 1].imshow(manual_artifacts, cmap='hot')
    axes[2, 1].set_title(f"Manual Detection\n{np.sum(manual_artifacts):,} pixels")
    axes[2, 1].axis('off')
    
    # Show detected artifacts
    axes[2, 2].imshow(internal_artifacts, cmap='hot')
    axes[2, 2].set_title(f"Final Detected Artifacts\n{np.sum(internal_artifacts):,} pixels")
    axes[2, 2].axis('off')
    
    plt.suptitle("Transparent Cleaning Debug", fontsize=16)
    plt.tight_layout()
    plt.savefig("debug_transparent_cleaning.png", dpi=150, bbox_inches='tight')
    plt.close()
    
    # Now let's check specific areas
    print("\nAnalyzing specific hair regions:")
    
    # Focus on top center where hair is
    hair_region = alpha[:int(h*0.5), int(w*0.3):int(w*0.7)]
    gray_region = gray[:int(h*0.5), int(w*0.3):int(w*0.7)]
    
    print(f"Hair region alpha range: {hair_region.min()} - {hair_region.max()}")
    print(f"Hair region gray range: {gray_region.min()} - {gray_region.max()}")
    
    # Try with lower thresholds
    print("\nTrying with adjusted thresholds:")
    cleaner.artifact_gray_threshold = 120  # Lower threshold
    cleaner.min_artifact_size = 10  # Smaller minimum size
    
    artifacts_adjusted = cleaner._find_internal_artifacts(rgb, alpha, hair_boundary)
    print(f"Artifacts with adjusted thresholds: {np.sum(artifacts_adjusted):,}")
    
    # Apply cleaning and show result
    if np.sum(artifacts_adjusted) > 0:
        alpha_cleaned = cleaner._remove_artifacts_transparent(alpha, artifacts_adjusted)
        result = Image.fromarray(np.dstack((rgb, alpha_cleaned)), 'RGBA')
        result.save("debug_cleaned_adjusted.png")
        print("Saved adjusted result to: debug_cleaned_adjusted.png")
        
        # Show difference
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        
        axes[0].imshow(image)
        axes[0].set_title("Original")
        axes[0].axis('off')
        
        axes[1].imshow(artifacts_adjusted, cmap='hot')
        axes[1].set_title(f"Detected Artifacts\n({np.sum(artifacts_adjusted):,} pixels)")
        axes[1].axis('off')
        
        axes[2].imshow(result)
        axes[2].set_title("Cleaned Result")
        axes[2].axis('off')
        
        plt.savefig("debug_cleaning_result.png", dpi=150, bbox_inches='tight')
        plt.close()

if __name__ == "__main__":
    debug_transparent_cleaning()