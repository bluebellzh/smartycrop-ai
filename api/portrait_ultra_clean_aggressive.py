#!/usr/bin/env python3
"""
Portrait Ultra Clean Aggressive - More aggressive artifact removal
================================================================
This version is more aggressive in detecting and removing internal
background artifacts in hair regions.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Optional
from scipy.ndimage import gaussian_filter, binary_dilation
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger("ULTRA-CLEAN-AGGRESSIVE")

class PortraitUltraCleanAggressive:
    """
    More aggressive version that removes gray/light areas inside hair.
    """
    
    def __init__(self):
        # More aggressive parameters
        self.hair_region_expand = 0.7
        self.gray_threshold = 100  # Much lower - anything grayish
        self.very_light_threshold = 150  # Definitely background
        self.alpha_threshold = 200  # Below this gets processed
        
    def ultra_clean_aggressive(self, image: Image.Image) -> Image.Image:
        """Apply aggressive cleaning to remove internal artifacts."""
        
        logger.info("🔥 Starting AGGRESSIVE ultra hair cleaning")
        
        # Convert to arrays
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = rgb.shape[:2]
        
        # Step 1: Define hair region
        hair_mask = self._define_hair_region(alpha, h, w)
        
        # Step 2: Aggressively find and remove artifacts
        alpha_cleaned = self._aggressive_artifact_removal(rgb, alpha, hair_mask)
        
        # Step 3: Clean edges
        alpha_final = self._smooth_edges(alpha_cleaned)
        
        # Combine results
        result = np.dstack((rgb, alpha_final))
        
        logger.info("✅ Aggressive cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _define_hair_region(self, alpha: np.ndarray, h: int, w: int) -> np.ndarray:
        """Define the hair region."""
        
        # Basic hair region
        hair_region = np.zeros((h, w), dtype=bool)
        hair_region[:int(h * self.hair_region_expand), :] = True
        
        # Find any foreground
        foreground = alpha > 30
        hair_mask = hair_region & foreground
        
        # Expand to include nearby areas
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
        hair_mask = cv2.dilate(hair_mask.astype(np.uint8), kernel, iterations=2) > 0
        
        # Limit to hair region
        hair_mask = hair_mask & hair_region
        
        return hair_mask
    
    def _aggressive_artifact_removal(self, rgb: np.ndarray, alpha: np.ndarray, 
                                    hair_mask: np.ndarray) -> np.ndarray:
        """Aggressively remove artifacts."""
        
        alpha_cleaned = alpha.copy()
        
        # Convert to grayscale
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Find pixels to remove - be aggressive
        # 1. Light/gray pixels in hair region
        artifacts = hair_mask & (
            ((gray > self.gray_threshold) & (alpha < self.alpha_threshold)) |  # Grayish and not solid
            (gray > self.very_light_threshold)  # Very light regardless of alpha
        )
        
        # 2. Also check color similarity to typical background
        # Calculate "grayness" - how close R, G, B values are to each other
        r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        max_rgb = np.maximum(np.maximum(r, g), b)
        min_rgb = np.minimum(np.minimum(r, g), b)
        grayness = 1.0 - (max_rgb - min_rgb) / (max_rgb + 1e-6)
        
        # Gray pixels (low color variation) are likely background
        is_gray = grayness > 0.85  # Very gray
        artifacts = artifacts | (hair_mask & is_gray & (gray > 80) & (alpha < 200))
        
        logger.info(f"Removing {np.sum(artifacts):,} artifact pixels")
        
        # Remove artifacts
        alpha_cleaned[artifacts] = 0
        
        # Also reduce alpha around artifacts
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        artifact_border = cv2.dilate(artifacts.astype(np.uint8), kernel, iterations=1)
        border_only = (artifact_border > 0) & ~artifacts & hair_mask
        
        # Reduce border alpha
        alpha_cleaned[border_only] = (alpha_cleaned[border_only] * 0.3).astype(np.uint8)
        
        return alpha_cleaned
    
    def _smooth_edges(self, alpha: np.ndarray) -> np.ndarray:
        """Smooth edges for natural appearance."""
        
        # Apply median filter to remove noise
        alpha_smooth = cv2.medianBlur(alpha, 5)
        
        # Find edges
        edges = cv2.Canny(alpha_smooth, 50, 150)
        
        # Dilate edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        edge_region = cv2.dilate(edges, kernel, iterations=1)
        
        # Apply gaussian blur to edge regions
        blurred = cv2.GaussianBlur(alpha_smooth, (5, 5), 1.5)
        
        # Blend
        alpha_final = alpha_smooth.copy()
        alpha_final[edge_region > 0] = blurred[edge_region > 0]
        
        return alpha_final


def ultra_clean_aggressive(image_path: str, output_path: Optional[str] = None) -> Image.Image:
    """
    Apply aggressive ultra cleaning to portrait.
    
    Args:
        image_path: Input RGBA portrait path
        output_path: Optional output path
        
    Returns:
        Aggressively cleaned portrait
    """
    # Load image
    image = Image.open(image_path)
    
    # Create aggressive cleaner
    cleaner = PortraitUltraCleanAggressive()
    
    # Process
    result = cleaner.ultra_clean_aggressive(image)
    
    # Save if requested
    if output_path:
        result.save(output_path)
        logger.info(f"Saved aggressive cleaned portrait to: {output_path}")
    
    return result


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python portrait_ultra_clean_aggressive.py <image_path> [output_path]")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_aggressive_cleaned.png"
    
    try:
        import time
        start = time.time()
        result = ultra_clean_aggressive(input_path, output_path)
        elapsed = time.time() - start
        print(f"✅ Aggressive ultra cleaning complete in {elapsed:.2f}s!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)