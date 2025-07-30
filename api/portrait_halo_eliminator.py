#!/usr/bin/env python3
"""
Portrait Halo Eliminator - Complete removal of ALL hair halos
=============================================================
Specifically targets and removes all gray/light halos in hair regions.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional
from scipy.ndimage import gaussian_filter, binary_dilation
from skimage.morphology import remove_small_objects

logger = logging.getLogger("HALO-ELIMINATOR")

class PortraitHaloEliminator:
    """
    Aggressively eliminates ALL halos while preserving dark hair.
    """
    
    def __init__(self):
        # Very aggressive parameters for halo removal
        self.halo_brightness_threshold = 140  # Any pixel brighter than this in hair region
        self.halo_saturation_threshold = 40   # Low saturation = gray/white
        self.hair_darkness_threshold = 100    # Dark pixels are likely real hair
        self.min_hair_alpha = 240             # Only very solid pixels are trusted
        
    def eliminate_halos(self, image_path: str, output_path: Optional[str] = None) -> Image.Image:
        """
        Eliminate all halos from portrait.
        
        Args:
            image_path: Path to RGBA portrait
            output_path: Optional output path
            
        Returns:
            Portrait with halos eliminated
        """
        logger.info("🎯 Starting aggressive halo elimination")
        
        # Load image
        image = Image.open(image_path)
        if image.mode != 'RGBA':
            raise ValueError("Input must be RGBA")
            
        img_array = np.array(image)
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        
        # Step 1: Define hair region very broadly
        hair_region = self._define_broad_hair_region(rgb, alpha)
        
        # Step 2: Identify ALL halo pixels
        halo_mask = self._identify_all_halos(rgb, alpha, hair_region)
        
        # Step 3: Protect dark hair
        protected_mask = self._protect_dark_hair(rgb, alpha)
        
        # Step 4: Remove halos aggressively
        alpha_cleaned = self._eliminate_halos_aggressively(
            alpha, halo_mask, protected_mask
        )
        
        # Step 5: Clean up results
        alpha_final = self._cleanup_results(alpha_cleaned)
        
        # Combine
        result = np.dstack((rgb, alpha_final))
        
        # Report results
        pixels_removed = np.sum((alpha > 0) & (alpha_final == 0))
        logger.info(f"✅ Eliminated {pixels_removed:,} halo pixels")
        
        if output_path:
            Image.fromarray(result, 'RGBA').save(output_path)
            logger.info(f"Saved to: {output_path}")
            
        return Image.fromarray(result, 'RGBA')
    
    def _define_broad_hair_region(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Define hair region very broadly to catch all halos."""
        h, w = rgb.shape[:2]
        
        # Start with top 70% of image
        hair_region = np.zeros((h, w), dtype=bool)
        hair_region[:int(h * 0.7), :] = True
        
        # Include any semi-transparent areas in upper region
        semi_transparent = (alpha > 20) & (alpha < 250)
        hair_candidates = hair_region & semi_transparent
        
        # Expand significantly from any hair candidates
        if np.any(hair_candidates):
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51))
            hair_expanded = cv2.dilate(hair_candidates.astype(np.uint8), kernel, iterations=2)
            hair_region = hair_region | (hair_expanded > 0)
        
        # Also include regions around high-alpha pixels in upper area
        high_alpha = (alpha > 200) & (hair_region)
        if np.any(high_alpha):
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))
            high_alpha_expanded = cv2.dilate(high_alpha.astype(np.uint8), kernel, iterations=3)
            hair_region = hair_region | (high_alpha_expanded > 0)
        
        return hair_region
    
    def _identify_all_halos(self, rgb: np.ndarray, alpha: np.ndarray, 
                           hair_region: np.ndarray) -> np.ndarray:
        """Identify ALL halo pixels aggressively."""
        halo_mask = np.zeros(rgb.shape[:2], dtype=bool)
        
        # Convert to different color spaces
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
        
        # 1. Any bright pixels in hair region
        bright_pixels = (gray > self.halo_brightness_threshold) & hair_region
        halo_mask |= bright_pixels
        
        # 2. Low saturation (grayish) pixels
        low_saturation = (hsv[:, :, 1] < self.halo_saturation_threshold) & hair_region
        halo_mask |= low_saturation
        
        # 3. High lightness in LAB space
        high_lightness = (lab[:, :, 0] > 180) & hair_region  # L channel
        halo_mask |= high_lightness
        
        # 4. Near-white pixels (all channels high)
        r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        near_white = (r > 180) & (g > 180) & (b > 180) & hair_region
        halo_mask |= near_white
        
        # 5. Gray detection (similar RGB values)
        max_diff = np.maximum(np.maximum(np.abs(r - g), np.abs(g - b)), np.abs(r - b))
        gray_pixels = (max_diff < 25) & (gray > 120) & hair_region
        halo_mask |= gray_pixels
        
        # 6. Semi-transparent light pixels
        semi_transparent = (alpha > 30) & (alpha < 200)
        light_semi = semi_transparent & (gray > 120) & hair_region
        halo_mask |= light_semi
        
        # 7. Pixels with blue-ish or green-ish tint (common in halos)
        blue_tint = (b > r * 1.1) & (b > g * 1.1) & hair_region & (gray > 100)
        halo_mask |= blue_tint
        
        # 8. Expand halo mask slightly to catch edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        halo_mask = cv2.dilate(halo_mask.astype(np.uint8), kernel, iterations=1) > 0
        
        logger.info(f"Identified {np.sum(halo_mask):,} potential halo pixels")
        
        return halo_mask
    
    def _protect_dark_hair(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Identify and protect dark hair pixels."""
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Dark pixels with high alpha are likely real hair
        dark_pixels = gray < self.hair_darkness_threshold
        high_alpha = alpha > self.min_hair_alpha
        
        protected = dark_pixels & high_alpha
        
        # Also protect pixels with strong texture (likely hair)
        # Calculate local variance
        local_mean = cv2.blur(gray.astype(float), (5, 5))
        local_var = cv2.blur(gray.astype(float)**2, (5, 5)) - local_mean**2
        high_texture = local_var > 100
        
        protected |= (high_texture & (alpha > 150) & (gray < 150))
        
        logger.info(f"Protected {np.sum(protected):,} dark hair pixels")
        
        return protected
    
    def _eliminate_halos_aggressively(self, alpha: np.ndarray, halo_mask: np.ndarray,
                                     protected_mask: np.ndarray) -> np.ndarray:
        """Aggressively eliminate halos while protecting hair."""
        alpha_cleaned = alpha.copy()
        
        # Remove all halo pixels that aren't protected
        remove_mask = halo_mask & ~protected_mask
        alpha_cleaned[remove_mask] = 0
        
        # For pixels near removed halos, reduce alpha if they're also lightish
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        removed_dilated = cv2.dilate(remove_mask.astype(np.uint8), kernel, iterations=1)
        
        # Near removed pixels, be more aggressive
        near_removed = (removed_dilated > 0) & ~remove_mask & ~protected_mask
        weak_near = near_removed & (alpha < 180)
        alpha_cleaned[weak_near] = 0
        
        # Medium alpha near removed pixels
        medium_near = near_removed & (alpha >= 180) & (alpha < 220)
        alpha_cleaned[medium_near] = alpha_cleaned[medium_near] * 0.5
        
        logger.info(f"Eliminated {np.sum(remove_mask):,} halo pixels")
        
        return alpha_cleaned.astype(np.uint8)
    
    def _cleanup_results(self, alpha: np.ndarray) -> np.ndarray:
        """Clean up the results."""
        # Remove small isolated components
        binary = alpha > 50
        binary_cleaned = remove_small_objects(binary, min_size=100)
        
        # Keep alpha values only for remaining components
        alpha_cleaned = np.zeros_like(alpha)
        alpha_cleaned[binary_cleaned] = alpha[binary_cleaned]
        
        # Very minimal edge smoothing
        edges = cv2.Canny(alpha_cleaned, 100, 200)
        edge_region = cv2.dilate(edges, np.ones((3, 3), np.uint8))
        
        blurred = cv2.GaussianBlur(alpha_cleaned, (3, 3), 1)
        alpha_cleaned[edge_region > 0] = (
            0.9 * alpha_cleaned[edge_region > 0] + 
            0.1 * blurred[edge_region > 0]
        )
        
        return alpha_cleaned


def test_halo_elimination(image_path: str):
    """Test halo elimination with detailed visualization."""
    import matplotlib.pyplot as plt
    
    # Load original
    original = Image.open(image_path)
    
    # Process
    eliminator = PortraitHaloEliminator()
    result = eliminator.eliminate_halos(image_path)
    
    # Save result
    output_path = "hair_refinement_output/portrait_no_halos.png"
    result.save(output_path)
    print(f"✅ Saved to: {output_path}")
    
    # Create visualization
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    # Original vs Result
    axes[0, 0].imshow(original)
    axes[0, 0].set_title("Original with Halos", fontsize=14)
    axes[0, 0].axis('off')
    
    axes[0, 1].imshow(result)
    axes[0, 1].set_title("Halos Eliminated", fontsize=14)
    axes[0, 1].axis('off')
    
    # Show on black background to see halos clearly
    black_bg = np.zeros((original.size[1], original.size[0], 3), dtype=np.uint8)
    
    # Composite on black
    def composite_on_black(img):
        img_array = np.array(img)
        alpha = img_array[:, :, 3:4] / 255.0
        rgb = img_array[:, :, :3]
        return (rgb * alpha).astype(np.uint8)
    
    axes[0, 2].imshow(composite_on_black(original))
    axes[0, 2].set_title("Original on Black", fontsize=14)
    axes[0, 2].axis('off')
    
    axes[1, 0].imshow(composite_on_black(result))
    axes[1, 0].set_title("Result on Black", fontsize=14)
    axes[1, 0].axis('off')
    
    # Show what was removed
    orig_alpha = np.array(original.split()[3])
    new_alpha = np.array(result.split()[3])
    removed = (orig_alpha > 0) & (new_alpha == 0)
    
    axes[1, 1].imshow(removed, cmap='Reds')
    axes[1, 1].set_title("Removed Pixels", fontsize=14)
    axes[1, 1].axis('off')
    
    # Hair detail
    h, w = original.size[1], original.size[0]
    crop = (w//4, 0, 3*w//4, h//3)
    detail = result.crop(crop)
    
    axes[1, 2].imshow(detail)
    axes[1, 2].set_title("Hair Detail (No Halos)", fontsize=14)
    axes[1, 2].axis('off')
    
    plt.tight_layout()
    comparison_path = "hair_refinement_output/halo_elimination_comparison.png"
    plt.savefig(comparison_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    print(f"✅ Comparison saved to: {comparison_path}")
    
    # Statistics
    pixels_removed = np.sum(removed)
    total_pixels = np.sum(orig_alpha > 0)
    print(f"\n📊 Halo Elimination Statistics:")
    print(f"  - Halo pixels removed: {pixels_removed:,}")
    print(f"  - Removal rate: {pixels_removed/total_pixels*100:.1f}%")
    
    return result


if __name__ == "__main__":
    import sys
    
    # Use the balanced result as input
    test_image = "hair_refinement_output/portrait_balanced.png"
    
    if len(sys.argv) > 1:
        test_image = sys.argv[1]
    
    try:
        result = test_halo_elimination(test_image)
        print("\n🎯 Halo elimination complete!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()