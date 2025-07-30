#!/usr/bin/env python3
"""
Portrait Ultra Clean Optimized V2 - Better gap filling
=====================================================
Improved version that more aggressively fills transparent areas in hair.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional
from scipy.ndimage import binary_dilation, distance_transform_edt, binary_fill_holes
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger("ULTRA-CLEAN-OPT-V2")

class PortraitUltraCleanOptimizedV2:
    """
    Optimized ultra clean with improved gap filling.
    More aggressive in filling transparent areas within hair regions.
    """
    
    def __init__(self):
        # Optimized parameters
        self.background_threshold = 120
        self.saturation_threshold = 50
        self.alpha_cutoff = 180
        self.hair_region_expand = 0.7
        
        # Performance optimizations
        self.use_fast_morphology = True
        self.skip_convex_hull = True
        self.use_aggressive_fill = True  # New: more aggressive gap filling
        self.downsample_for_detection = True
        
    def ultra_clean_fast(self, image: Image.Image) -> Image.Image:
        """Apply optimized ultra aggressive cleaning to portrait."""
        
        logger.info("⚡ Starting OPTIMIZED ultra hair cleaning V2")
        
        # Convert to arrays
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = rgb.shape[:2]
        
        # Step 1: Fast hair region detection
        hair_mask = self._define_hair_region_fast(alpha, h, w)
        
        # Step 2: Fast background detection
        bg_pixels = self._find_background_pixels_fast(rgb, alpha, hair_mask)
        
        # Step 3: Aggressive removal
        alpha_cleaned = self._aggressive_removal_fast(alpha, bg_pixels, hair_mask)
        
        # Step 4: Aggressive gap filling (improved)
        alpha_filled = self._fill_gaps_aggressive(alpha_cleaned, hair_mask)
        
        # Step 5: Fast edge cleaning
        alpha_final = self._create_clean_edges_fast(alpha_filled)
        
        # Step 6: Fast color replacement
        rgb_final = self._replace_colors_fast(rgb, alpha_final, hair_mask)
        
        # Combine
        result = np.dstack((rgb_final, alpha_final))
        
        logger.info("✅ Optimized ultra cleaning V2 complete")
        return Image.fromarray(result, 'RGBA')
    
    def _define_hair_region_fast(self, alpha: np.ndarray, h: int, w: int) -> np.ndarray:
        """Fast hair region detection without convex hull."""
        
        # Basic region - top 70% of image
        hair_region = np.zeros((h, w), dtype=bool)
        hair_region[:int(h * self.hair_region_expand), :] = True
        
        # Find foreground pixels
        foreground = alpha > 30
        
        # Simple expansion without convex hull
        if self.skip_convex_hull:
            top_foreground = foreground & hair_region
            
            if np.any(top_foreground):
                # Use smaller kernel for speed
                kernel_size = 15 if self.use_fast_morphology else 31
                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
                
                # Fewer iterations
                iterations = 1 if self.use_fast_morphology else 2
                hair_mask = cv2.dilate(top_foreground.astype(np.uint8), kernel, iterations=iterations)
                
                # Limit to top portion
                hair_mask = hair_mask & hair_region
            else:
                hair_mask = hair_region
        else:
            # Original method (slower)
            from skimage.morphology import convex_hull_image
            top_foreground = foreground & hair_region
            if np.any(top_foreground):
                hull = convex_hull_image(top_foreground)
                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
                hair_mask = cv2.dilate(hull.astype(np.uint8), kernel, iterations=2)
                hair_mask = hair_mask & hair_region
            else:
                hair_mask = hair_region
            
        return hair_mask > 0
    
    def _find_background_pixels_fast(self, rgb: np.ndarray, alpha: np.ndarray, 
                                    hair_mask: np.ndarray) -> np.ndarray:
        """Fast background pixel detection using vectorized operations."""
        
        # Downsample for faster processing if enabled
        if self.downsample_for_detection and rgb.shape[0] > 512:
            # Process at half resolution
            scale = 0.5
            h_small = int(rgb.shape[0] * scale)
            w_small = int(rgb.shape[1] * scale)
            
            rgb_small = cv2.resize(rgb, (w_small, h_small), interpolation=cv2.INTER_LINEAR)
            alpha_small = cv2.resize(alpha, (w_small, h_small), interpolation=cv2.INTER_LINEAR)
            hair_mask_small = cv2.resize(hair_mask.astype(np.uint8), (w_small, h_small), 
                                        interpolation=cv2.INTER_NEAREST) > 0
            
            # Detect on smaller image
            bg_small = self._detect_background_vectorized(rgb_small, alpha_small, hair_mask_small)
            
            # Upsample result
            background = cv2.resize(bg_small.astype(np.uint8), (rgb.shape[1], rgb.shape[0]),
                                   interpolation=cv2.INTER_NEAREST) > 0
        else:
            # Process at full resolution
            background = self._detect_background_vectorized(rgb, alpha, hair_mask)
        
        return background
    
    def _detect_background_vectorized(self, rgb: np.ndarray, alpha: np.ndarray,
                                     hair_mask: np.ndarray) -> np.ndarray:
        """Vectorized background detection for speed."""
        
        # Convert to grayscale using numpy (faster than cv2)
        gray = np.dot(rgb[...,:3], [0.299, 0.587, 0.114]).astype(np.uint8)
        
        # Vectorized HSV conversion for saturation
        # Approximate saturation using max-min of RGB channels
        rgb_max = np.max(rgb, axis=2)
        rgb_min = np.min(rgb, axis=2)
        rgb_delta = rgb_max - rgb_min
        saturation = np.where(rgb_max > 0, 
                             (rgb_delta * 255) / rgb_max,
                             0).astype(np.uint8)
        
        # Vectorized criteria
        is_light = gray > self.background_threshold
        low_sat = saturation < self.saturation_threshold
        not_opaque = alpha < 250
        very_light = gray > 180
        low_alpha = alpha < self.alpha_cutoff
        
        # Combine criteria using numpy operations
        background = hair_mask & (
            (is_light & low_sat & not_opaque) |
            (very_light & not_opaque) |
            low_alpha
        )
        
        return background
    
    def _aggressive_removal_fast(self, alpha: np.ndarray, bg_pixels: np.ndarray, 
                                hair_mask: np.ndarray) -> np.ndarray:
        """Fast aggressive removal with optimized operations."""
        
        alpha_cleaned = alpha.copy()
        
        # Zero out background pixels
        alpha_cleaned[bg_pixels] = 0
        
        # Fast influence zone using smaller kernel
        if self.use_fast_morphology:
            kernel = np.ones((3, 3), np.uint8)  # Smaller kernel
        else:
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            
        bg_influence = cv2.dilate(bg_pixels.astype(np.uint8), kernel, iterations=1)
        
        # Reduce alpha in influence zone
        influence_mask = (bg_influence > 0) & ~bg_pixels & hair_mask
        alpha_cleaned[influence_mask] = (alpha_cleaned[influence_mask] * 0.5).astype(np.uint8)
        
        return alpha_cleaned
    
    def _fill_gaps_aggressive(self, alpha: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """More aggressive gap filling to eliminate all transparent areas."""
        
        if not self.use_aggressive_fill:
            # Fall back to simple method
            return self._fill_gaps_simple(alpha, hair_mask)
        
        # Find solid hair areas
        solid_hair = (alpha > 200) & hair_mask
        
        if not np.any(solid_hair):
            return alpha
        
        # Step 1: Aggressive morphological closing
        # Use larger kernel to bridge bigger gaps
        kernel_size = 25 if self.use_fast_morphology else 35
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
        
        # Multiple iterations for better closure
        hair_filled = cv2.morphologyEx(solid_hair.astype(np.uint8), 
                                      cv2.MORPH_CLOSE, kernel, iterations=2)
        
        # Step 2: Fill holes inside the mask
        hair_filled = binary_fill_holes(hair_filled).astype(np.uint8)
        
        # Step 3: Include all semi-transparent areas within hair region
        # More aggressive - fill everything within the closed region
        fill_mask = (hair_filled > 0) & hair_mask
        
        # Step 4: Use gradient fill for smoother appearance
        dist_to_edge = distance_transform_edt(fill_mask)
        max_dist = np.max(dist_to_edge)
        
        if max_dist > 0:
            # Create gradient from edge to center
            # More aggressive - higher minimum alpha
            min_alpha = 220  # Higher minimum for better coverage
            fill_alpha = min_alpha + (255 - min_alpha) * np.sqrt(dist_to_edge / max_dist)
            fill_alpha = np.clip(fill_alpha, 0, 255).astype(np.uint8)
            
            # Fill all areas with low alpha
            needs_fill = fill_mask & (alpha < 240)  # Higher threshold
            alpha[needs_fill] = np.maximum(alpha[needs_fill], fill_alpha[needs_fill])
        else:
            # Fallback - fill with constant high value
            needs_fill = fill_mask & (alpha < 240)
            alpha[needs_fill] = 240
        
        return alpha
    
    def _fill_gaps_simple(self, alpha: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """Simple gap filling fallback."""
        solid_hair = (alpha > 200) & hair_mask
        
        if not np.any(solid_hair):
            return alpha
        
        kernel_size = 15 if self.use_fast_morphology else 25
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
        
        hair_filled = cv2.morphologyEx(solid_hair.astype(np.uint8), 
                                      cv2.MORPH_CLOSE, kernel, iterations=1)
        
        fill_mask = (hair_filled > 0) & hair_mask & (alpha < 150)
        alpha[fill_mask] = 200
        
        return alpha
    
    def _create_clean_edges_fast(self, alpha: np.ndarray) -> np.ndarray:
        """Fast edge cleaning with reduced operations."""
        
        # Skip median blur for speed, go straight to bilateral
        if self.use_fast_morphology:
            # Smaller bilateral filter parameters
            alpha_smooth = cv2.bilateralFilter(alpha, 5, 50, 50)
        else:
            # Original parameters
            alpha_clean = cv2.medianBlur(alpha, 7)
            alpha_smooth = cv2.bilateralFilter(alpha_clean, 9, 75, 75)
        
        # Simple edge smoothing without Canny detection
        if self.use_fast_morphology:
            # Just apply slight gaussian blur to all edges
            alpha_final = cv2.GaussianBlur(alpha_smooth, (3, 3), 1.0)
        else:
            # Original method
            edges = cv2.Canny(alpha_smooth, 50, 150)
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            edge_region = cv2.dilate(edges, kernel, iterations=1)
            blurred = cv2.GaussianBlur(alpha_smooth, (7, 7), 2.0)
            
            alpha_final = alpha_smooth.copy()
            alpha_final[edge_region > 0] = (
                0.3 * alpha_smooth[edge_region > 0] + 
                0.7 * blurred[edge_region > 0]
            )
        
        return alpha_final
    
    def _replace_colors_fast(self, rgb: np.ndarray, alpha: np.ndarray, 
                            hair_mask: np.ndarray) -> np.ndarray:
        """Fast color replacement using vectorized operations."""
        
        rgb_final = rgb.copy()
        
        # Find opaque hair regions
        opaque_hair = hair_mask & (alpha > 240)
        
        if not np.any(opaque_hair):
            return rgb_final
        
        # Fast median calculation
        hair_pixels = rgb[opaque_hair]
        if len(hair_pixels) > 1000:
            # Sample for speed on large regions
            indices = np.random.choice(len(hair_pixels), 1000, replace=False)
            hair_pixels = hair_pixels[indices]
        
        hair_color = np.median(hair_pixels, axis=0).astype(np.uint8)
        
        # Vectorized color replacement
        semi_transparent = hair_mask & (alpha > 0) & (alpha < 200)
        
        if np.any(semi_transparent):
            # Vectorized blending
            alpha_norm = alpha[semi_transparent] / 255.0
            alpha_norm = alpha_norm[:, np.newaxis]  # Add dimension for broadcasting
            
            rgb_final[semi_transparent] = (
                rgb[semi_transparent] * alpha_norm + 
                hair_color * (1 - alpha_norm)
            ).astype(np.uint8)
        
        return rgb_final


def ultra_clean_optimized_v2(image_path: str, output_path: Optional[str] = None) -> Image.Image:
    """
    Apply optimized ultra cleaning V2 to portrait.
    
    Args:
        image_path: Input RGBA portrait path
        output_path: Optional output path
        
    Returns:
        Ultra cleaned portrait (optimized version V2)
    """
    # Load image
    image = Image.open(image_path)
    
    # Create optimized cleaner V2
    cleaner = PortraitUltraCleanOptimizedV2()
    
    # Process
    result = cleaner.ultra_clean_fast(image)
    
    # Save if requested
    if output_path:
        result.save(output_path)
        logger.info(f"Saved optimized ultra cleaned portrait V2 to: {output_path}")
    
    return result


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python portrait_ultra_clean_optimized_v2.py <image_path> [output_path]")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_ultra_cleaned_opt_v2.png"
    
    try:
        import time
        start = time.time()
        result = ultra_clean_optimized_v2(input_path, output_path)
        elapsed = time.time() - start
        print(f"✅ Optimized ultra cleaning V2 complete in {elapsed:.2f}s!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)