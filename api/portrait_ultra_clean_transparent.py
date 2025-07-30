#!/usr/bin/env python3
"""
Portrait Ultra Clean Transparent - Remove internal background artifacts
=====================================================================
This version identifies and removes (makes transparent) only the internal
background bleed-through areas while preserving actual hair strands.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional
from scipy.ndimage import gaussian_filter, binary_dilation, label
from skimage.morphology import remove_small_objects
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger("ULTRA-CLEAN-TRANSPARENT")

class PortraitUltraCleanTransparent:
    """
    Ultra clean that removes internal background artifacts by making them transparent.
    Preserves actual hair structure and natural edges.
    """
    
    def __init__(self):
        # Detection parameters
        self.hair_region_expand = 0.7
        self.background_threshold = 140  # Light pixels threshold
        self.saturation_threshold = 40   # Low saturation threshold
        self.min_hair_alpha = 100       # Minimum alpha for hair pixels
        
        # Internal artifact detection
        self.min_artifact_size = 20     # Minimum size for artifact regions
        self.artifact_gray_threshold = 160  # Gray level for artifacts
        
    def ultra_clean_transparent(self, image: Image.Image) -> Image.Image:
        """Apply transparent cleaning to remove internal artifacts."""
        
        logger.info("🎯 Starting transparent ultra hair cleaning")
        
        # Convert to arrays
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = rgb.shape[:2]
        
        # Step 1: Define hair region boundaries
        hair_boundary = self._find_hair_boundary(alpha, h, w)
        
        # Step 2: Identify internal artifacts
        internal_artifacts = self._find_internal_artifacts(rgb, alpha, hair_boundary)
        
        # Step 3: Remove artifacts by making them transparent
        alpha_cleaned = self._remove_artifacts_transparent(alpha, internal_artifacts)
        
        # Step 4: Clean up small isolated pixels
        alpha_final = self._cleanup_isolated_pixels(alpha_cleaned, hair_boundary)
        
        # Combine results (RGB unchanged, only alpha modified)
        result = np.dstack((rgb, alpha_final))
        
        logger.info("✅ Transparent cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _find_hair_boundary(self, alpha: np.ndarray, h: int, w: int) -> np.ndarray:
        """Find the outer boundary of the hair region."""
        
        # Hair region - top portion of image
        potential_hair = np.zeros((h, w), dtype=bool)
        potential_hair[:int(h * self.hair_region_expand), :] = True
        
        # Find solid hair pixels
        solid_hair = (alpha > self.min_hair_alpha) & potential_hair
        
        if not np.any(solid_hair):
            return potential_hair
        
        # Find the outer boundary using morphological operations
        # This defines the region within which we'll look for artifacts
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
        
        # Dilate to include nearby areas
        boundary = cv2.dilate(solid_hair.astype(np.uint8), kernel, iterations=2)
        
        # Fill small gaps to create continuous boundary
        boundary = cv2.morphologyEx(boundary, cv2.MORPH_CLOSE, kernel, iterations=1)
        
        return boundary > 0
    
    def _find_internal_artifacts(self, rgb: np.ndarray, alpha: np.ndarray, 
                                hair_boundary: np.ndarray) -> np.ndarray:
        """Identify internal background artifacts within hair boundary."""
        
        # Convert to grayscale for analysis
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Calculate color metrics
        # HSV for saturation analysis
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        saturation = hsv[:, :, 1]
        
        # Find candidate artifact pixels:
        # 1. Within hair boundary
        # 2. Light colored (grayish/whitish)
        # 3. Low saturation (not colorful)
        # 4. Semi-transparent (not solid hair)
        artifacts = (
            hair_boundary &                              # Within boundary
            (gray > self.artifact_gray_threshold) &      # Light colored
            (saturation < self.saturation_threshold) &   # Low saturation
            (alpha > 30) & (alpha < 200)                # Semi-transparent
        )
        
        # Additional check: Find regions that are surrounded by hair
        # This helps identify internal artifacts vs edge transparency
        hair_pixels = (alpha > self.min_hair_alpha) & hair_boundary
        
        # Use distance transform to find pixels far from edges
        from scipy.ndimage import distance_transform_edt
        dist_from_edge = distance_transform_edt(hair_boundary)
        dist_from_transparent = distance_transform_edt(alpha > 30)
        
        # Internal artifacts are typically:
        # - Far from the boundary edge
        # - Surrounded by opaque pixels
        internal_mask = (dist_from_edge > 10) & (dist_from_transparent > 5)
        
        # Combine with artifact detection
        internal_artifacts = artifacts & internal_mask
        
        # Remove small isolated regions (likely noise)
        if np.any(internal_artifacts):
            # Label connected components
            labeled, num_features = label(internal_artifacts)
            
            # Remove small components
            for i in range(1, num_features + 1):
                component = labeled == i
                if np.sum(component) < self.min_artifact_size:
                    internal_artifacts[component] = False
        
        logger.info(f"Found {np.sum(internal_artifacts)} internal artifact pixels")
        
        return internal_artifacts
    
    def _remove_artifacts_transparent(self, alpha: np.ndarray, 
                                     artifacts: np.ndarray) -> np.ndarray:
        """Remove artifacts by making them transparent."""
        
        alpha_cleaned = alpha.copy()
        
        # Make artifact pixels transparent
        alpha_cleaned[artifacts] = 0
        
        # Also reduce alpha in a small region around artifacts for smooth transition
        # Create influence zone
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        artifact_influence = cv2.dilate(artifacts.astype(np.uint8), kernel, iterations=1)
        
        # Pixels in influence zone but not artifacts themselves
        influence_only = (artifact_influence > 0) & ~artifacts
        
        # Reduce alpha in influence zone
        alpha_cleaned[influence_only] = (alpha_cleaned[influence_only] * 0.5).astype(np.uint8)
        
        return alpha_cleaned
    
    def _cleanup_isolated_pixels(self, alpha: np.ndarray, 
                                hair_boundary: np.ndarray) -> np.ndarray:
        """Clean up small isolated pixels within hair region."""
        
        alpha_final = alpha.copy()
        
        # Find very small isolated groups within hair boundary
        # These are often artifacts
        within_boundary = hair_boundary & (alpha > 0)
        
        if np.any(within_boundary):
            # Label connected components
            labeled, num_features = label(within_boundary)
            
            # Check each component
            min_component_size = 50  # Minimum size for valid hair region
            
            for i in range(1, num_features + 1):
                component = labeled == i
                component_size = np.sum(component)
                
                if component_size < min_component_size:
                    # Check if it's surrounded by transparent pixels
                    # If so, it's likely an artifact
                    dilated = cv2.dilate(component.astype(np.uint8), 
                                       np.ones((5, 5)), iterations=1)
                    surrounding = dilated & ~component
                    
                    if np.mean(alpha[surrounding]) < 50:  # Surrounded by transparency
                        alpha_final[component] = 0
        
        return alpha_final


def ultra_clean_transparent(image_path: str, output_path: Optional[str] = None) -> Image.Image:
    """
    Apply transparent ultra cleaning to portrait.
    
    Args:
        image_path: Input RGBA portrait path
        output_path: Optional output path
        
    Returns:
        Cleaned portrait with artifacts removed
    """
    # Load image
    image = Image.open(image_path)
    
    # Create transparent cleaner
    cleaner = PortraitUltraCleanTransparent()
    
    # Process
    result = cleaner.ultra_clean_transparent(image)
    
    # Save if requested
    if output_path:
        result.save(output_path)
        logger.info(f"Saved transparent cleaned portrait to: {output_path}")
    
    return result


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python portrait_ultra_clean_transparent.py <image_path> [output_path]")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_transparent_cleaned.png"
    
    try:
        import time
        start = time.time()
        result = ultra_clean_transparent(input_path, output_path)
        elapsed = time.time() - start
        print(f"✅ Transparent ultra cleaning complete in {elapsed:.2f}s!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)