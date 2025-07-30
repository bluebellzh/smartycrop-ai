#!/usr/bin/env python3
"""
Portrait Ultra Clean - Aggressive hair internal background removal
================================================================
Extremely aggressive cleaning specifically for removing ALL gray/white
artifacts inside hair regions. Designed for maximum cleanliness.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional
from scipy.ndimage import gaussian_filter, binary_dilation, distance_transform_edt
from skimage.morphology import convex_hull_image

logger = logging.getLogger("ULTRA-CLEAN")

class PortraitUltraClean:
    """
    Ultra aggressive cleaner - removes ALL background artifacts from hair.
    May be too aggressive for some cases but ensures clean results.
    """
    
    def __init__(self):
        # Very aggressive parameters
        self.background_threshold = 120  # Much lower - anything light gets removed
        self.saturation_threshold = 50  # Higher - remove more desaturated pixels
        self.alpha_cutoff = 180  # Below this in hair region gets zeroed
        self.hair_region_expand = 0.7  # Larger hair region
        
    def ultra_clean(self, image: Image.Image) -> Image.Image:
        """Apply ultra aggressive cleaning to portrait."""
        
        logger.info("🔥 Starting ULTRA aggressive hair cleaning")
        
        # Convert to arrays
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = rgb.shape[:2]
        
        # Step 1: Define expanded hair region
        hair_mask = self._define_hair_region_aggressive(alpha, h, w)
        
        # Step 2: Find ALL potential background pixels
        bg_pixels = self._find_all_background_pixels(rgb, alpha, hair_mask)
        
        # Step 3: Aggressively remove them
        alpha_cleaned = self._aggressive_removal(alpha, bg_pixels, hair_mask)
        
        # Step 4: Fill ALL gaps in hair region
        alpha_filled = self._fill_all_gaps(alpha_cleaned, hair_mask)
        
        # Step 5: Create clean edges
        alpha_final = self._create_clean_edges(alpha_filled)
        
        # Step 6: Replace colors in transparent areas
        rgb_final = self._replace_transparent_colors(rgb, alpha_final, hair_mask)
        
        # Combine
        result = np.dstack((rgb_final, alpha_final))
        
        logger.info("✅ Ultra cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _define_hair_region_aggressive(self, alpha: np.ndarray, h: int, w: int) -> np.ndarray:
        """Define hair region very aggressively."""
        
        # Basic region - top 70% of image
        hair_region = np.zeros((h, w), dtype=bool)
        hair_region[:int(h * self.hair_region_expand), :] = True
        
        # Find any foreground pixels
        foreground = alpha > 30
        
        # Find the convex hull of foreground in top region
        top_foreground = foreground & hair_region
        
        if np.any(top_foreground):
            # Use convex hull to include all hair area
            hull = convex_hull_image(top_foreground)
            
            # Expand significantly
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
            hair_mask = cv2.dilate(hull.astype(np.uint8), kernel, iterations=2)
            
            # Limit to top portion
            hair_mask = hair_mask & hair_region
        else:
            hair_mask = hair_region
            
        return hair_mask > 0
    
    def _find_all_background_pixels(self, rgb: np.ndarray, alpha: np.ndarray, 
                                   hair_mask: np.ndarray) -> np.ndarray:
        """Find ALL pixels that might be background."""
        
        # Convert to grayscale and HSV
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        
        # Multiple criteria for background detection
        # 1. Light pixels
        is_light = gray > self.background_threshold
        
        # 2. Low saturation (grayish)
        low_sat = hsv[:, :, 1] < self.saturation_threshold
        
        # 3. Not fully opaque in hair region
        not_opaque = alpha < 250
        
        # 4. Very light pixels get removed regardless
        very_light = gray > 180
        
        # Combine all criteria
        background = hair_mask & (
            (is_light & low_sat & not_opaque) |  # Normal background
            (very_light & not_opaque) |  # Very light pixels
            (alpha < self.alpha_cutoff)  # Low alpha in hair
        )
        
        logger.info(f"Found {np.sum(background)} background pixels to remove")
        
        return background
    
    def _aggressive_removal(self, alpha: np.ndarray, bg_pixels: np.ndarray, 
                           hair_mask: np.ndarray) -> np.ndarray:
        """Aggressively remove background pixels."""
        
        alpha_cleaned = alpha.copy()
        
        # Zero out all detected background pixels
        alpha_cleaned[bg_pixels] = 0
        
        # Also reduce alpha near background pixels
        # Create influence zone around background pixels
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        bg_influence = cv2.dilate(bg_pixels.astype(np.uint8), kernel, iterations=1)
        
        # Reduce alpha in influence zone
        influence_mask = (bg_influence > 0) & ~bg_pixels & hair_mask
        alpha_cleaned[influence_mask] = (alpha_cleaned[influence_mask] * 0.5).astype(np.uint8)
        
        return alpha_cleaned
    
    def _fill_all_gaps(self, alpha: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """Fill ALL gaps within hair region."""
        
        # Find solid hair areas (high alpha)
        solid_hair = (alpha > 200) & hair_mask
        
        if not np.any(solid_hair):
            return alpha
        
        # Use morphological closing with large kernel
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
        hair_filled = cv2.morphologyEx(solid_hair.astype(np.uint8), 
                                      cv2.MORPH_CLOSE, kernel, iterations=2)
        
        # Fill everything within the closed region
        fill_mask = (hair_filled > 0) & hair_mask
        
        # Use distance transform for smooth filling
        dist_to_edge = distance_transform_edt(fill_mask)
        max_dist = np.max(dist_to_edge)
        
        if max_dist > 0:
            # Create smooth alpha based on distance
            fill_alpha = 255 * np.sqrt(dist_to_edge / max_dist)
            fill_alpha = np.clip(fill_alpha, 0, 255).astype(np.uint8)
            
            # Only fill where alpha is currently low
            needs_fill = fill_mask & (alpha < 150)
            alpha[needs_fill] = np.maximum(alpha[needs_fill], fill_alpha[needs_fill])
        
        return alpha
    
    def _create_clean_edges(self, alpha: np.ndarray) -> np.ndarray:
        """Create clean, smooth edges."""
        
        # First, apply median filter to remove noise
        alpha_clean = cv2.medianBlur(alpha, 7)
        
        # Then apply bilateral filter for edge-preserving smoothing
        alpha_smooth = cv2.bilateralFilter(alpha_clean, 9, 75, 75)
        
        # Find edges
        edges = cv2.Canny(alpha_smooth, 50, 150)
        
        # Create smooth transition at edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        edge_region = cv2.dilate(edges, kernel, iterations=1)
        
        # Apply Gaussian blur only to edge region
        blurred = cv2.GaussianBlur(alpha_smooth, (7, 7), 2.0)
        
        # Blend at edges
        alpha_final = alpha_smooth.copy()
        alpha_final[edge_region > 0] = (
            0.3 * alpha_smooth[edge_region > 0] + 
            0.7 * blurred[edge_region > 0]
        )
        
        return alpha_final
    
    def _replace_transparent_colors(self, rgb: np.ndarray, alpha: np.ndarray, 
                                   hair_mask: np.ndarray) -> np.ndarray:
        """Replace colors in transparent/semi-transparent areas."""
        
        rgb_final = rgb.copy()
        
        # Find good hair color from opaque regions
        opaque_hair = hair_mask & (alpha > 240)
        
        if np.any(opaque_hair):
            # Get median hair color
            hair_pixels = rgb[opaque_hair]
            hair_color = np.median(hair_pixels, axis=0).astype(np.uint8)
            
            # Replace colors in semi-transparent areas
            semi_transparent = hair_mask & (alpha > 0) & (alpha < 200)
            
            if np.any(semi_transparent):
                # Blend based on alpha
                for c in range(3):
                    alpha_norm = alpha[semi_transparent] / 255.0
                    rgb_final[semi_transparent, c] = (
                        rgb[semi_transparent, c] * alpha_norm + 
                        hair_color[c] * (1 - alpha_norm)
                    ).astype(np.uint8)
        
        return rgb_final


def ultra_clean_portrait(image_path: str, output_path: Optional[str] = None) -> Image.Image:
    """
    Apply ultra aggressive cleaning to portrait.
    
    Args:
        image_path: Input RGBA portrait path
        output_path: Optional output path
        
    Returns:
        Ultra cleaned portrait
    """
    # Load image
    image = Image.open(image_path)
    
    # Create cleaner
    cleaner = PortraitUltraClean()
    
    # Process
    result = cleaner.ultra_clean(image)
    
    # Save if requested
    if output_path:
        result.save(output_path)
        logger.info(f"Saved ultra cleaned portrait to: {output_path}")
    
    return result


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python portrait_ultra_clean.py <image_path> [output_path]")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_ultra_cleaned.png"
    
    try:
        result = ultra_clean_portrait(input_path, output_path)
        print("✅ Ultra cleaning complete!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)