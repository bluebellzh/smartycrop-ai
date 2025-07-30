#!/usr/bin/env python3
"""
Portrait Hair Deep Cleaner - Remove ALL background artifacts including internal shadows
=====================================================================================
Specifically designed to remove background showing through sparse hair regions.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict, Any
from scipy.ndimage import gaussian_filter, binary_dilation, binary_erosion, label
from scipy.ndimage import minimum_filter, maximum_filter
from skimage.morphology import remove_small_objects, remove_small_holes

logger = logging.getLogger("HAIR-DEEP-CLEAN")

class PortraitHairDeepCleaner:
    """
    Deep cleaning processor that removes ALL background artifacts,
    including those visible through sparse hair regions.
    """
    
    def __init__(self):
        # Aggressive cleaning parameters
        self.internal_shadow_threshold = 150  # Lower = more aggressive
        self.edge_smoothing_radius = 7  # Larger = smoother edges
        self.min_hair_component_size = 100  # Remove small fragments
        self.background_fill_color = (255, 255, 255)  # White background
        
    def deep_clean_portrait(self, image: Image.Image, 
                           original_image: Optional[Image.Image] = None) -> Image.Image:
        """
        Apply deep cleaning to remove all background artifacts.
        
        Args:
            image: RGBA portrait image
            original_image: Optional original for reference
            
        Returns:
            Deeply cleaned portrait
        """
        logger.info("🧹 Starting deep hair cleaning process")
        
        # Convert to numpy
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        
        # Step 1: Detect hair region with expansion
        hair_mask, hair_core = self._detect_expanded_hair_region(rgb, alpha)
        
        # Step 2: Find and remove internal shadows/background
        alpha_cleaned = self._remove_internal_shadows(
            rgb, alpha, hair_mask, hair_core
        )
        
        # Step 3: Fill sparse regions within hair
        alpha_filled = self._fill_sparse_regions(
            alpha_cleaned, hair_mask, hair_core
        )
        
        # Step 4: Smooth and consolidate edges
        alpha_smooth = self._smooth_and_consolidate_edges(
            alpha_filled, hair_mask
        )
        
        # Step 5: Clean up small fragments
        alpha_final = self._remove_small_fragments(alpha_smooth)
        
        # Step 6: Replace background-contaminated colors
        rgb_cleaned = self._clean_internal_colors(
            rgb, alpha_final, hair_mask
        )
        
        # Step 7: Final edge feathering
        alpha_final = self._apply_edge_feathering(alpha_final)
        
        # Combine results
        result = np.dstack((rgb_cleaned, alpha_final))
        
        logger.info("✅ Deep cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _detect_expanded_hair_region(self, rgb: np.ndarray, 
                                    alpha: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detect hair region with expansion to include sparse areas.
        Returns: (expanded_mask, core_mask)
        """
        h, w = rgb.shape[:2]
        
        # Initial hair detection based on position and alpha
        hair_region = np.zeros((h, w), dtype=bool)
        hair_region[:int(h * 0.6), :] = True  # Top 60%
        
        # Core hair region (high alpha)
        hair_core = (alpha > 200) & hair_region
        
        # Expand from core to include sparse areas
        # Use convex hull or dilation
        kernel_large = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
        hair_expanded = cv2.dilate(hair_core.astype(np.uint8), kernel_large, iterations=3)
        
        # Include semi-transparent pixels in expanded region
        semi_transparent = (alpha > 50) & (alpha < 200)
        hair_mask = (hair_expanded > 0) | (semi_transparent & hair_region)
        
        # Fill holes within hair region
        hair_mask = binary_fill_holes(hair_mask)
        
        return hair_mask, hair_core
    
    def _remove_internal_shadows(self, rgb: np.ndarray, alpha: np.ndarray,
                                hair_mask: np.ndarray, hair_core: np.ndarray) -> np.ndarray:
        """
        Remove internal shadows and background showing through hair.
        """
        alpha_cleaned = alpha.copy()
        
        # Identify shadow regions within hair
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # 1. Detect dark/gray regions within hair mask
        internal_shadows = hair_mask & (gray > self.internal_shadow_threshold)
        
        # 2. Exclude core hair regions (we don't want to remove actual hair)
        internal_shadows = internal_shadows & ~hair_core
        
        # 3. Check color consistency - shadows often have low saturation
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        low_saturation = hsv[:, :, 1] < 40
        
        # 4. Combine conditions
        shadows_to_remove = internal_shadows & low_saturation
        
        # 5. For semi-transparent pixels in shadow regions, reduce alpha significantly
        semi_transparent_shadows = shadows_to_remove & (alpha > 30) & (alpha < 180)
        alpha_cleaned[semi_transparent_shadows] = 0
        
        # 6. For higher alpha shadows, reduce but don't eliminate
        high_alpha_shadows = shadows_to_remove & (alpha >= 180) & (alpha < 240)
        alpha_cleaned[high_alpha_shadows] = alpha_cleaned[high_alpha_shadows] * 0.3
        
        logger.info(f"Removed {np.sum(shadows_to_remove)} internal shadow pixels")
        
        return alpha_cleaned
    
    def _fill_sparse_regions(self, alpha: np.ndarray, hair_mask: np.ndarray,
                            hair_core: np.ndarray) -> np.ndarray:
        """
        Fill sparse regions within hair to create solid appearance.
        """
        alpha_filled = alpha.copy()
        
        # Find regions that are within hair mask but have low alpha
        sparse_regions = hair_mask & (alpha < 150) & ~hair_core
        
        # Use morphological closing to connect nearby hair regions
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        
        # Create a filled version
        hair_solid = hair_mask.astype(np.uint8) * 255
        hair_closed = cv2.morphologyEx(hair_solid, cv2.MORPH_CLOSE, kernel)
        
        # Identify fill regions
        fill_regions = (hair_closed > 128) & sparse_regions
        
        # Gradually increase alpha in fill regions
        # Use distance transform for smooth transition
        dist_to_hair = cv2.distanceTransform(
            (~hair_core).astype(np.uint8), cv2.DIST_L2, 5
        )
        
        # Normalize distance
        max_dist = 20
        dist_norm = np.clip(dist_to_hair / max_dist, 0, 1)
        
        # Apply graduated fill
        fill_alpha = 255 * (1 - dist_norm * 0.5)  # Closer to hair = higher alpha
        
        # Update alpha in fill regions
        alpha_filled[fill_regions] = np.maximum(
            alpha_filled[fill_regions],
            fill_alpha[fill_regions].astype(np.uint8)
        )
        
        return alpha_filled
    
    def _smooth_and_consolidate_edges(self, alpha: np.ndarray, 
                                      hair_mask: np.ndarray) -> np.ndarray:
        """
        Smooth edges and consolidate fragmented regions.
        """
        # 1. Apply median filter to reduce noise
        alpha_smooth = cv2.medianBlur(alpha, 5)
        
        # 2. Use morphological operations to consolidate
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, 
                                          (self.edge_smoothing_radius, 
                                           self.edge_smoothing_radius))
        
        # Close small gaps
        alpha_closed = cv2.morphologyEx(alpha_smooth, cv2.MORPH_CLOSE, kernel)
        
        # 3. Apply bilateral filter for edge-preserving smoothing
        # More compatible than guided filter
        alpha_guided = cv2.bilateralFilter(
            alpha_closed,
            d=9,
            sigmaColor=75,
            sigmaSpace=75
        )
        
        # 4. Ensure hair mask constraints
        # Don't smooth away from hair region
        alpha_smooth = np.where(hair_mask, alpha_guided, 0)
        
        return alpha_smooth
    
    def _remove_small_fragments(self, alpha: np.ndarray) -> np.ndarray:
        """
        Remove small disconnected fragments.
        """
        # Convert to binary
        _, binary = cv2.threshold(alpha, 127, 255, cv2.THRESH_BINARY)
        
        # Find connected components
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
            binary, connectivity=8
        )
        
        # Remove small components
        alpha_cleaned = alpha.copy()
        
        for i in range(1, num_labels):
            area = stats[i, cv2.CC_STAT_AREA]
            if area < self.min_hair_component_size:
                alpha_cleaned[labels == i] = 0
                
        logger.info(f"Removed {num_labels - 1} small fragments")
        
        return alpha_cleaned
    
    def _clean_internal_colors(self, rgb: np.ndarray, alpha: np.ndarray,
                              hair_mask: np.ndarray) -> np.ndarray:
        """
        Replace background-contaminated colors within hair.
        """
        rgb_cleaned = rgb.copy()
        
        # Find pixels that need color correction
        # These are semi-transparent pixels within hair region
        needs_correction = hair_mask & (alpha > 50) & (alpha < 240)
        
        if not np.any(needs_correction):
            return rgb_cleaned
            
        # Sample good hair colors from high-alpha regions
        good_hair_mask = hair_mask & (alpha > 240)
        
        if np.any(good_hair_mask):
            # Get median hair color
            hair_colors = rgb[good_hair_mask]
            median_hair_color = np.median(hair_colors, axis=0).astype(np.uint8)
            
            # For each pixel needing correction, blend towards hair color
            # based on its alpha value
            for y, x in zip(*np.where(needs_correction)):
                alpha_norm = alpha[y, x] / 255.0
                
                # Blend current color with median hair color
                # Higher alpha = less correction needed
                blend_factor = 1.0 - alpha_norm
                rgb_cleaned[y, x] = (
                    rgb[y, x] * alpha_norm + 
                    median_hair_color * blend_factor
                ).astype(np.uint8)
        
        return rgb_cleaned
    
    def _apply_edge_feathering(self, alpha: np.ndarray) -> np.ndarray:
        """
        Apply gentle feathering to edges for natural look.
        """
        # Detect edges
        edges = cv2.Canny(alpha, 50, 150)
        
        # Create feather region (slightly dilated edges)
        kernel = np.ones((self.edge_smoothing_radius, self.edge_smoothing_radius), np.uint8)
        feather_region = cv2.dilate(edges, kernel, iterations=1)
        
        # Apply Gaussian blur only to feather region
        alpha_feathered = alpha.copy()
        blurred = cv2.GaussianBlur(alpha, (5, 5), 1.5)
        
        # Blend only at edges
        alpha_feathered[feather_region > 0] = (
            0.5 * alpha[feather_region > 0] + 
            0.5 * blurred[feather_region > 0]
        )
        
        return alpha_feathered


def binary_fill_holes(binary_mask: np.ndarray) -> np.ndarray:
    """Fill holes in binary mask."""
    # Pad array to ensure border pixels are background
    padded = np.pad(binary_mask, 1, mode='constant', constant_values=0)
    
    # Fill from edges
    filled = cv2.floodFill(
        padded.astype(np.uint8), 
        None, 
        (0, 0), 
        255
    )[1]
    
    # Invert and remove padding
    filled = filled[1:-1, 1:-1]
    return ~filled.astype(bool) | binary_mask


def deep_clean_portrait(image_path: str, output_path: Optional[str] = None) -> Image.Image:
    """
    Apply deep cleaning to portrait.
    
    Args:
        image_path: Input RGBA portrait
        output_path: Optional output path
        
    Returns:
        Cleaned portrait
    """
    # Load image
    image = Image.open(image_path)
    
    # Create cleaner
    cleaner = PortraitHairDeepCleaner()
    
    # Process
    result = cleaner.deep_clean_portrait(image)
    
    # Save if requested
    if output_path:
        result.save(output_path)
        logger.info(f"Saved to: {output_path}")
    
    return result


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python portrait_hair_deep_cleaner.py <image_path> [output_path]")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        result = deep_clean_portrait(input_path, output_path)
        print("✅ Deep cleaning complete!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)