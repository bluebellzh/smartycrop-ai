#!/usr/bin/env python3
"""
Portrait Aggressive Cleaner - Remove ALL gray backgrounds in hair
=================================================================
Aggressively removes any gray/light pixels within hair regions.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional
from scipy.ndimage import gaussian_filter, binary_dilation, label
from scipy.ndimage import binary_fill_holes

logger = logging.getLogger("PORTRAIT-AGGRESSIVE")

class PortraitAggressiveCleaner:
    """
    Aggressively clean portrait to remove ALL background showing through hair.
    """
    
    def __init__(self):
        # Very aggressive parameters
        self.gray_threshold = 120  # Much lower - anything above this is suspicious
        self.saturation_threshold = 50  # Higher - more colors considered "gray"
        self.min_solid_alpha = 250  # Only very solid pixels are kept
        self.hair_region_top = 0.7  # Check top 70% for hair
        
    def clean_portrait(self, image_path: str, output_path: Optional[str] = None) -> Image.Image:
        """
        Aggressively clean portrait.
        
        Args:
            image_path: Path to RGBA portrait
            output_path: Optional output path
            
        Returns:
            Cleaned portrait
        """
        logger.info("🔥 Starting aggressive portrait cleaning")
        
        # Load image
        image = Image.open(image_path)
        if image.mode != 'RGBA':
            raise ValueError("Input must be RGBA")
            
        img_array = np.array(image)
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        
        # Step 1: Define hair region broadly
        hair_region = self._define_hair_region(rgb, alpha)
        
        # Step 2: Find all suspicious pixels in hair region
        suspicious_mask = self._find_suspicious_pixels(rgb, alpha, hair_region)
        
        # Step 3: Aggressively remove suspicious pixels
        alpha_cleaned = self._aggressive_removal(alpha, suspicious_mask)
        
        # Step 4: Clean up edges
        alpha_final = self._cleanup_edges(alpha_cleaned)
        
        # Combine
        result = np.dstack((rgb, alpha_final))
        
        # Analysis
        pixels_removed = np.sum((alpha > 0) & (alpha_final == 0))
        logger.info(f"✅ Removed {pixels_removed:,} pixels")
        
        if output_path:
            Image.fromarray(result, 'RGBA').save(output_path)
            logger.info(f"Saved to: {output_path}")
            
        return Image.fromarray(result, 'RGBA')
    
    def _define_hair_region(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Define hair region very broadly."""
        h, w = rgb.shape[:2]
        
        # Top portion of image
        hair_region = np.zeros((h, w), dtype=bool)
        hair_region[:int(h * self.hair_region_top), :] = True
        
        # Expand from any semi-transparent pixels in top region
        semi_transparent = (alpha > 20) & (alpha < 250)
        hair_seeds = hair_region & semi_transparent
        
        if np.any(hair_seeds):
            # Dilate significantly
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
            hair_expanded = cv2.dilate(hair_seeds.astype(np.uint8), kernel, iterations=3)
            hair_region = hair_region | (hair_expanded > 0)
        
        return hair_region
    
    def _find_suspicious_pixels(self, rgb: np.ndarray, alpha: np.ndarray, 
                               hair_region: np.ndarray) -> np.ndarray:
        """Find ALL pixels that might be background showing through."""
        suspicious = np.zeros(rgb.shape[:2], dtype=bool)
        
        # Convert to different color spaces
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        
        # 1. Any light gray pixels in hair region
        light_gray = (gray > self.gray_threshold) & hair_region
        suspicious |= light_gray
        
        # 2. Low saturation pixels (grayish colors)
        low_saturation = (hsv[:, :, 1] < self.saturation_threshold) & hair_region
        suspicious |= low_saturation
        
        # 3. Any semi-transparent pixels in hair region that are lightish
        semi_transparent = (alpha > 10) & (alpha < self.min_solid_alpha)
        lightish = gray > 100  # Even lower threshold for semi-transparent
        suspicious |= (semi_transparent & lightish & hair_region)
        
        # 4. Check RGB channels for grayish colors
        # Gray colors have similar R, G, B values
        r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        max_diff = np.maximum(np.maximum(np.abs(r - g), np.abs(g - b)), np.abs(r - b))
        grayish = (max_diff < 30) & hair_region  # Small difference = gray
        suspicious |= grayish
        
        # 5. Specific targeting of common background colors
        # Light grays, whites, and similar
        for threshold in [140, 160, 180, 200, 220]:
            light_pixels = (gray > threshold) & hair_region
            suspicious |= light_pixels
        
        logger.info(f"Found {np.sum(suspicious):,} suspicious pixels")
        
        return suspicious
    
    def _aggressive_removal(self, alpha: np.ndarray, suspicious_mask: np.ndarray) -> np.ndarray:
        """Aggressively remove suspicious pixels."""
        alpha_cleaned = alpha.copy()
        
        # Remove ALL suspicious pixels
        alpha_cleaned[suspicious_mask] = 0
        
        # Also check neighbors of suspicious pixels
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        suspicious_dilated = cv2.dilate(suspicious_mask.astype(np.uint8), kernel, iterations=1)
        
        # For dilated region, remove if not very solid
        neighbor_region = (suspicious_dilated > 0) & ~suspicious_mask
        weak_neighbors = neighbor_region & (alpha < 200)
        alpha_cleaned[weak_neighbors] = 0
        
        return alpha_cleaned
    
    def _cleanup_edges(self, alpha: np.ndarray) -> np.ndarray:
        """Clean up edges after aggressive removal."""
        # Remove small isolated components
        binary = alpha > 50
        
        # Label components
        labeled, num_features = label(binary)
        
        # Keep only large components
        min_size = 500
        alpha_final = np.zeros_like(alpha)
        
        for i in range(1, num_features + 1):
            component_mask = labeled == i
            size = np.sum(component_mask)
            
            if size >= min_size:
                alpha_final[component_mask] = alpha[component_mask]
            else:
                logger.info(f"Removed component of size {size}")
        
        # Minimal edge smoothing
        edges = cv2.Canny(alpha_final, 100, 200)
        edge_region = cv2.dilate(edges, np.ones((3, 3), np.uint8), iterations=1)
        
        blurred = cv2.GaussianBlur(alpha_final, (3, 3), 1)
        alpha_final[edge_region > 0] = (
            0.7 * alpha_final[edge_region > 0] + 
            0.3 * blurred[edge_region > 0]
        )
        
        return alpha_final


def test_aggressive_cleaning(image_path: str):
    """Test aggressive cleaning with visualization."""
    import matplotlib.pyplot as plt
    
    # Load original
    original = Image.open(image_path)
    
    # Clean
    cleaner = PortraitAggressiveCleaner()
    result = cleaner.clean_portrait(image_path)
    
    # Save
    output_path = "hair_refinement_output/portrait_aggressive.png"
    result.save(output_path)
    print(f"✅ Saved to: {output_path}")
    
    # Create detailed comparison
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    # Row 1: Full images
    axes[0, 0].imshow(original)
    axes[0, 0].set_title("Original", fontsize=14)
    axes[0, 0].axis('off')
    
    axes[0, 1].imshow(result)
    axes[0, 1].set_title("Aggressive Cleaned", fontsize=14)
    axes[0, 1].axis('off')
    
    # Alpha difference
    orig_alpha = np.array(original.split()[3])
    new_alpha = np.array(result.split()[3])
    diff = np.abs(orig_alpha.astype(float) - new_alpha.astype(float))
    
    axes[0, 2].imshow(diff, cmap='hot')
    axes[0, 2].set_title("Changes (Red = Removed)", fontsize=14)
    axes[0, 2].axis('off')
    
    # Row 2: Hair detail
    h, w = original.size[1], original.size[0]
    crop = (w//4, 0, 3*w//4, h//3)
    
    orig_crop = original.crop(crop)
    result_crop = result.crop(crop)
    
    # Show on checkered background
    checker_size = 10
    ch, cw = orig_crop.size[1], orig_crop.size[0]
    checkers = np.zeros((ch, cw, 3), dtype=np.uint8)
    
    for i in range(0, ch, checker_size * 2):
        for j in range(0, cw, checker_size * 2):
            checkers[i:i+checker_size, j:j+checker_size] = 200
            checkers[i+checker_size:i+2*checker_size, j+checker_size:j+2*checker_size] = 200
    
    # Composite
    def composite(img, bg):
        img_array = np.array(img)
        alpha = img_array[:, :, 3:4] / 255.0
        rgb = img_array[:, :, :3]
        return (bg * (1 - alpha) + rgb * alpha).astype(np.uint8)
    
    axes[1, 0].imshow(composite(orig_crop, checkers))
    axes[1, 0].set_title("Original Hair Detail", fontsize=12)
    axes[1, 0].axis('off')
    
    axes[1, 1].imshow(composite(result_crop, checkers))
    axes[1, 1].set_title("Cleaned Hair Detail", fontsize=12)
    axes[1, 1].axis('off')
    
    # Show what was removed
    removed_mask = (orig_alpha > 0) & (new_alpha == 0)
    axes[1, 2].imshow(removed_mask[crop[1]:crop[3], crop[0]:crop[2]], cmap='Reds')
    axes[1, 2].set_title("Removed Pixels", fontsize=12)
    axes[1, 2].axis('off')
    
    plt.tight_layout()
    comparison_path = "hair_refinement_output/aggressive_comparison.png"
    plt.savefig(comparison_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Comparison saved to: {comparison_path}")
    
    # Statistics
    pixels_removed = np.sum((orig_alpha > 0) & (new_alpha == 0))
    pixels_modified = np.sum(orig_alpha != new_alpha)
    
    print(f"\n📊 Statistics:")
    print(f"  - Pixels removed: {pixels_removed:,}")
    print(f"  - Total modified: {pixels_modified:,}")
    print(f"  - Removal rate: {pixels_removed / np.sum(orig_alpha > 0) * 100:.1f}%")
    
    return result


if __name__ == "__main__":
    import sys
    
    test_image = "background_cleaner_output/1_original.png"
    
    if len(sys.argv) > 1:
        test_image = sys.argv[1]
    
    try:
        result = test_aggressive_cleaning(test_image)
        print("\n🔥 Aggressive cleaning complete!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()