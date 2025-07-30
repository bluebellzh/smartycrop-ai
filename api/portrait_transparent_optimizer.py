#!/usr/bin/env python3
"""
Portrait Transparent Optimizer - Preserve transparency while cleaning
====================================================================
Removes background artifacts while maintaining proper transparency.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional
from scipy.ndimage import gaussian_filter, binary_dilation, binary_erosion
from scipy.ndimage import binary_fill_holes, label
from skimage.morphology import remove_small_objects

logger = logging.getLogger("PORTRAIT-TRANSPARENT")

class PortraitTransparentOptimizer:
    """
    Optimizes portrait while preserving transparency in background areas.
    """
    
    def __init__(self):
        # Parameters for cleaning
        self.min_hair_alpha = 180  # Threshold for solid hair
        self.shadow_threshold = 150  # Gray level threshold for shadows
        self.min_component_size = 200  # Minimum size for hair components
        self.edge_smooth_radius = 3  # Edge smoothing radius
        
    def optimize_portrait(self, image_path: str, output_path: Optional[str] = None) -> Image.Image:
        """
        Optimize portrait with proper transparency handling.
        
        Args:
            image_path: Path to RGBA portrait
            output_path: Optional output path
            
        Returns:
            Optimized portrait with transparency
        """
        logger.info("🎯 Starting transparent portrait optimization")
        
        # Load image
        image = Image.open(image_path)
        if image.mode != 'RGBA':
            raise ValueError("Input must be RGBA")
            
        img_array = np.array(image)
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        
        # Step 1: Identify true foreground (person/hair)
        foreground_mask = self._identify_true_foreground(rgb, alpha)
        
        # Step 2: Detect and remove gray shadows within hair
        alpha_cleaned = self._remove_internal_shadows(
            rgb, alpha, foreground_mask
        )
        
        # Step 3: Clean up edges without filling gaps
        alpha_refined = self._refine_edges(alpha_cleaned, foreground_mask)
        
        # Step 4: Remove small disconnected fragments
        alpha_final = self._remove_fragments(alpha_refined)
        
        # Step 5: Apply minimal edge smoothing
        alpha_smooth = self._smooth_edges(alpha_final)
        
        # Combine - keep original RGB, only update alpha
        result = np.dstack((rgb, alpha_smooth))
        
        logger.info("✅ Transparent optimization complete")
        
        if output_path:
            Image.fromarray(result, 'RGBA').save(output_path)
            logger.info(f"Saved to: {output_path}")
            
        return Image.fromarray(result, 'RGBA')
    
    def _identify_true_foreground(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """
        Identify true foreground (person/hair) vs background showing through.
        """
        h, w = rgb.shape[:2]
        
        # High alpha pixels are definitely foreground
        definite_foreground = alpha > self.min_hair_alpha
        
        # Detect skin tones for face/body
        skin_mask = self._detect_skin_tones(rgb)
        
        # Hair region estimation (top portion + connected to skin)
        hair_region = np.zeros((h, w), dtype=bool)
        hair_region[:int(h * 0.65), :] = True
        
        # Combine high-confidence foreground
        foreground = definite_foreground | (skin_mask & (alpha > 100))
        
        # Expand to include connected semi-transparent regions
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        foreground_expanded = cv2.dilate(foreground.astype(np.uint8), kernel, iterations=2)
        
        # Include semi-transparent pixels connected to foreground
        semi_transparent = (alpha > 50) & (alpha <= self.min_hair_alpha)
        foreground_mask = (foreground_expanded > 0) & (semi_transparent | definite_foreground)
        
        return foreground_mask
    
    def _detect_skin_tones(self, rgb: np.ndarray) -> np.ndarray:
        """Detect skin tone regions."""
        # Convert to YCrCb for better skin detection
        ycrcb = cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb)
        
        # Skin color range in YCrCb
        lower_skin = np.array([0, 133, 77], dtype=np.uint8)
        upper_skin = np.array([255, 173, 127], dtype=np.uint8)
        
        # Create skin mask
        skin_mask = cv2.inRange(ycrcb, lower_skin, upper_skin)
        
        # Clean up the mask
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        skin_mask = cv2.morphologyEx(skin_mask, cv2.MORPH_OPEN, kernel)
        skin_mask = cv2.morphologyEx(skin_mask, cv2.MORPH_CLOSE, kernel)
        
        return skin_mask > 0
    
    def _remove_internal_shadows(self, rgb: np.ndarray, alpha: np.ndarray,
                                foreground_mask: np.ndarray) -> np.ndarray:
        """
        Remove gray shadows within hair while preserving true transparency.
        """
        alpha_cleaned = alpha.copy()
        
        # Convert to grayscale
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Detect grayish pixels (potential shadows)
        # These are pixels that are:
        # 1. Within the foreground mask
        # 2. Have grayish color
        # 3. Have moderate alpha (not fully opaque)
        
        # Check for low saturation (grayish)
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        low_saturation = hsv[:, :, 1] < 30
        
        # Gray level check
        gray_pixels = (gray > self.shadow_threshold) & (gray < 230)
        
        # Combine conditions for shadow detection
        shadow_candidates = (
            foreground_mask &  # Within foreground
            low_saturation &   # Low saturation (grayish)
            gray_pixels &      # Gray level
            (alpha > 30) &     # Some alpha
            (alpha < 200)      # Not fully opaque
        )
        
        # Set shadow pixels to transparent
        alpha_cleaned[shadow_candidates] = 0
        
        # Also check for light gray pixels with higher alpha
        light_shadows = (
            foreground_mask &
            (gray > 200) &
            (alpha > 100) &
            (alpha < 220) &
            low_saturation
        )
        
        # Reduce alpha for light shadows
        alpha_cleaned[light_shadows] = alpha_cleaned[light_shadows] * 0.3
        
        logger.info(f"Removed {np.sum(shadow_candidates)} shadow pixels")
        
        return alpha_cleaned
    
    def _refine_edges(self, alpha: np.ndarray, foreground_mask: np.ndarray) -> np.ndarray:
        """
        Refine edges without filling internal gaps.
        """
        alpha_refined = alpha.copy()
        
        # Find edge pixels
        kernel = np.ones((3, 3), np.uint8)
        foreground_dilated = cv2.dilate(foreground_mask.astype(np.uint8), kernel, iterations=2)
        foreground_eroded = cv2.erode(foreground_mask.astype(np.uint8), kernel, iterations=2)
        edge_region = foreground_dilated - foreground_eroded
        
        # For edge pixels with low alpha, check if they should be removed
        edge_pixels = edge_region > 0
        low_alpha_edges = edge_pixels & (alpha < 100)
        
        # Remove very low alpha edge pixels
        alpha_refined[low_alpha_edges & (alpha < 50)] = 0
        
        # Boost alpha for medium edge pixels that are part of hair
        medium_edges = edge_pixels & (alpha >= 100) & (alpha < 200)
        alpha_refined[medium_edges] = np.minimum(alpha_refined[medium_edges] * 1.2, 255).astype(np.uint8)
        
        return alpha_refined
    
    def _remove_fragments(self, alpha: np.ndarray) -> np.ndarray:
        """
        Remove small disconnected fragments while preserving main subject.
        """
        # Convert to binary
        binary = alpha > 50
        
        # Label connected components
        labeled, num_features = label(binary)
        
        # Find component sizes
        component_sizes = []
        for i in range(1, num_features + 1):
            size = np.sum(labeled == i)
            component_sizes.append((size, i))
        
        # Sort by size
        component_sizes.sort(reverse=True)
        
        # Keep large components
        alpha_cleaned = np.zeros_like(alpha)
        
        for size, label_id in component_sizes:
            if size >= self.min_component_size:
                component_mask = labeled == label_id
                alpha_cleaned[component_mask] = alpha[component_mask]
            else:
                logger.info(f"Removed fragment of size {size}")
        
        return alpha_cleaned
    
    def _smooth_edges(self, alpha: np.ndarray) -> np.ndarray:
        """
        Apply minimal edge smoothing for anti-aliasing.
        """
        # Detect edges
        edges = cv2.Canny(alpha, 100, 200)
        
        # Small dilation for edge region
        kernel = np.ones((self.edge_smooth_radius, self.edge_smooth_radius), np.uint8)
        edge_region = cv2.dilate(edges, kernel, iterations=1)
        
        # Apply very gentle Gaussian blur
        alpha_smooth = alpha.copy()
        blurred = cv2.GaussianBlur(alpha, (3, 3), 1)
        
        # Blend only at edges
        alpha_smooth[edge_region > 0] = (
            0.7 * alpha[edge_region > 0] + 
            0.3 * blurred[edge_region > 0]
        )
        
        return alpha_smooth


def test_transparent_optimization(image_path: str):
    """Test the transparent optimizer."""
    import matplotlib.pyplot as plt
    
    # Load original
    original = Image.open(image_path)
    
    # Process
    optimizer = PortraitTransparentOptimizer()
    result = optimizer.optimize_portrait(image_path)
    
    # Save result
    output_path = "hair_refinement_output/portrait_transparent.png"
    result.save(output_path)
    print(f"✅ Saved to: {output_path}")
    
    # Create comparison on checkered background
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
    
    # Create checkered background
    checker_size = 20
    h, w = original.size[1], original.size[0]
    checkers = np.zeros((h, w, 3), dtype=np.uint8)
    
    for i in range(0, h, checker_size * 2):
        for j in range(0, w, checker_size * 2):
            checkers[i:i+checker_size, j:j+checker_size] = 220
            checkers[i+checker_size:i+2*checker_size, j+checker_size:j+2*checker_size] = 220
    
    # Composite images on checkered background
    def composite_on_checkers(img, checkers):
        img_array = np.array(img)
        alpha = img_array[:, :, 3:4] / 255.0
        rgb = img_array[:, :, :3]
        
        composite = checkers * (1 - alpha) + rgb * alpha
        return composite.astype(np.uint8)
    
    comp1 = composite_on_checkers(original, checkers)
    comp2 = composite_on_checkers(result, checkers)
    
    ax1.imshow(comp1)
    ax1.set_title("Original on Checkers", fontsize=14)
    ax1.axis('off')
    
    ax2.imshow(comp2)
    ax2.set_title("Optimized on Checkers", fontsize=14)
    ax2.axis('off')
    
    plt.tight_layout()
    comparison_path = "hair_refinement_output/transparent_comparison.png"
    plt.savefig(comparison_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Comparison saved to: {comparison_path}")
    
    # Analyze changes
    orig_alpha = np.array(original.split()[3])
    new_alpha = np.array(result.split()[3])
    
    pixels_removed = np.sum((orig_alpha > 0) & (new_alpha == 0))
    pixels_modified = np.sum(orig_alpha != new_alpha)
    
    print(f"\n📊 Analysis:")
    print(f"  - Pixels made transparent: {pixels_removed:,}")
    print(f"  - Total pixels modified: {pixels_modified:,}")
    
    return result


if __name__ == "__main__":
    import sys
    
    # Default test image
    test_image = "background_cleaner_output/1_original.png"
    
    if len(sys.argv) > 1:
        test_image = sys.argv[1]
    
    try:
        result = test_transparent_optimization(test_image)
        print("\n✨ Transparent optimization complete!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()