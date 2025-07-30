#!/usr/bin/env python3
"""
Portrait Ultra Clean Solid - Complete solid fill for hair regions
================================================================
This version completely fills all transparent areas within the hair region,
creating a solid silhouette with no internal transparency.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Optional
from scipy.ndimage import binary_fill_holes, binary_closing
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger("ULTRA-CLEAN-SOLID")

class PortraitUltraCleanSolid:
    """
    Ultra clean that creates completely solid hair regions.
    No transparent pixels inside the hair boundary.
    """
    
    def __init__(self):
        # Parameters for solid fill
        self.hair_region_expand = 0.7  # Top 70% of image
        self.min_alpha_threshold = 30  # Minimum alpha to consider as foreground
        
    def ultra_clean_solid(self, image: Image.Image) -> Image.Image:
        """Apply solid fill to hair regions."""
        
        logger.info("🎯 Starting SOLID ultra hair cleaning")
        
        # Convert to arrays
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = rgb.shape[:2]
        
        # Step 1: Define hair region
        hair_mask = self._define_hair_region_solid(alpha, h, w)
        
        # Step 2: Create solid fill mask
        solid_mask = self._create_solid_mask(alpha, hair_mask)
        
        # Step 3: Apply solid fill
        alpha_solid = self._apply_solid_fill(alpha, solid_mask)
        
        # Step 4: Clean edges
        alpha_final = self._smooth_edges(alpha_solid)
        
        # Step 5: Update RGB for newly opaque areas
        rgb_final = self._update_colors(rgb, alpha, alpha_final, solid_mask)
        
        # Combine
        result = np.dstack((rgb_final, alpha_final))
        
        logger.info("✅ Solid ultra cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _define_hair_region_solid(self, alpha: np.ndarray, h: int, w: int) -> np.ndarray:
        """Define the hair region for solid filling."""
        
        # Basic hair region - top portion
        hair_region = np.zeros((h, w), dtype=bool)
        hair_region[:int(h * self.hair_region_expand), :] = True
        
        # Find any foreground in hair region
        foreground = (alpha > self.min_alpha_threshold) & hair_region
        
        if not np.any(foreground):
            return hair_region
        
        # Expand foreground to include nearby areas
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
        expanded = cv2.dilate(foreground.astype(np.uint8), kernel, iterations=3)
        
        # Limit to hair region
        hair_mask = (expanded > 0) & hair_region
        
        return hair_mask
    
    def _create_solid_mask(self, alpha: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """Create a solid mask by filling all gaps within the hair boundary."""
        
        # Find the outer boundary of existing hair
        # Use any pixel with alpha > threshold as part of hair
        hair_pixels = (alpha > self.min_alpha_threshold) & hair_mask
        
        if not np.any(hair_pixels):
            return hair_mask
        
        # Step 1: Close gaps with morphological operations
        # Use large kernel to bridge gaps
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45))
        closed = cv2.morphologyEx(hair_pixels.astype(np.uint8), 
                                 cv2.MORPH_CLOSE, kernel, iterations=3)
        
        # Step 2: Fill all holes inside the closed region
        filled = binary_fill_holes(closed).astype(np.uint8)
        
        # Step 3: Apply additional closing to smooth the boundary
        kernel_smooth = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
        final_mask = cv2.morphologyEx(filled, cv2.MORPH_CLOSE, kernel_smooth, iterations=1)
        
        # Ensure we stay within hair region
        final_mask = final_mask & hair_mask
        
        return final_mask > 0
    
    def _apply_solid_fill(self, alpha: np.ndarray, solid_mask: np.ndarray) -> np.ndarray:
        """Apply solid fill - make everything within mask fully opaque."""
        
        alpha_solid = alpha.copy()
        
        # Simply set all pixels within the solid mask to fully opaque
        alpha_solid[solid_mask] = 255
        
        # Ensure areas outside the mask remain transparent
        alpha_solid[~solid_mask] = 0
        
        return alpha_solid
    
    def _smooth_edges(self, alpha: np.ndarray) -> np.ndarray:
        """Smooth the edges for a more natural look."""
        
        # Find edges
        kernel = np.array([[-1,-1,-1],
                          [-1, 8,-1],
                          [-1,-1,-1]], dtype=np.float32)
        edges = cv2.filter2D(alpha.astype(np.float32), -1, kernel)
        edges = np.abs(edges) > 0
        
        # Dilate edges slightly
        edge_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        edge_region = cv2.dilate(edges.astype(np.uint8), edge_kernel, iterations=1)
        
        # Apply gaussian blur only to edge region
        alpha_smooth = alpha.copy()
        blurred = cv2.GaussianBlur(alpha, (7, 7), 2.0)
        
        # Blend at edges
        edge_mask = edge_region > 0
        alpha_smooth[edge_mask] = (0.3 * alpha[edge_mask] + 0.7 * blurred[edge_mask]).astype(np.uint8)
        
        return alpha_smooth
    
    def _update_colors(self, rgb: np.ndarray, old_alpha: np.ndarray, 
                      new_alpha: np.ndarray, solid_mask: np.ndarray) -> np.ndarray:
        """Update RGB values for newly opaque areas."""
        
        rgb_final = rgb.copy()
        
        # Find areas that were transparent/semi-transparent but are now opaque
        newly_opaque = solid_mask & (old_alpha < 250) & (new_alpha == 255)
        
        if not np.any(newly_opaque):
            return rgb_final
        
        # Find good hair color from existing opaque areas
        opaque_hair = solid_mask & (old_alpha > 240)
        
        if np.any(opaque_hair):
            # Sample hair color
            hair_pixels = rgb[opaque_hair]
            
            # Use median color
            if len(hair_pixels) > 0:
                hair_color = np.median(hair_pixels, axis=0).astype(np.uint8)
                
                # Apply hair color to newly opaque areas
                rgb_final[newly_opaque] = hair_color
        else:
            # Fallback - use dark color
            rgb_final[newly_opaque] = [50, 50, 50]
        
        return rgb_final


def ultra_clean_solid(image_path: str, output_path: Optional[str] = None) -> Image.Image:
    """
    Apply solid ultra cleaning to portrait.
    
    Args:
        image_path: Input RGBA portrait path
        output_path: Optional output path
        
    Returns:
        Solid cleaned portrait
    """
    # Load image
    image = Image.open(image_path)
    
    # Create solid cleaner
    cleaner = PortraitUltraCleanSolid()
    
    # Process
    result = cleaner.ultra_clean_solid(image)
    
    # Save if requested
    if output_path:
        result.save(output_path)
        logger.info(f"Saved solid ultra cleaned portrait to: {output_path}")
    
    return result


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python portrait_ultra_clean_solid.py <image_path> [output_path]")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_ultra_cleaned_solid.png"
    
    try:
        import time
        start = time.time()
        result = ultra_clean_solid(input_path, output_path)
        elapsed = time.time() - start
        print(f"✅ Solid ultra cleaning complete in {elapsed:.2f}s!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)