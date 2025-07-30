#!/usr/bin/env python3
"""
Hair Artifact Remover - Specifically targets gray/white halos around hair
========================================================================
Removes the grayish background artifacts that appear around hair edges.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional

logger = logging.getLogger("HAIR-ARTIFACT-REMOVER")

class HairArtifactRemover:
    """
    Remove gray/white background artifacts from hair edges.
    """
    
    def __init__(self):
        self.gray_threshold = 180  # Pixels above this are considered gray/white
        self.color_variance_threshold = 20  # Low variance indicates gray
        
    def remove_hair_artifacts(self, image: Image.Image) -> Image.Image:
        """
        Remove gray/white artifacts from hair edges.
        
        Args:
            image: RGBA image with hair
            
        Returns:
            Cleaned image with artifacts removed
        """
        logger.info("🎨 Removing hair edge artifacts")
        
        # Convert to numpy
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            logger.error("Image must have alpha channel")
            return image
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        
        # Step 1: Detect hair regions more accurately
        hair_mask = self._detect_hair_comprehensive(rgb, alpha)
        
        # Step 2: Find gray/white artifacts in hair edges
        artifact_mask = self._detect_gray_artifacts(rgb, alpha, hair_mask)
        
        # Step 3: Remove artifacts by making them transparent
        alpha_cleaned = self._remove_artifacts(alpha, artifact_mask)
        
        # Step 4: Clean up remaining edge colors
        rgb_cleaned = self._clean_artifact_colors(rgb, alpha_cleaned, artifact_mask)
        
        # Step 5: Final smoothing
        alpha_final = self._final_edge_smoothing(alpha_cleaned, hair_mask)
        
        # Combine results
        result = np.dstack((rgb_cleaned, alpha_final))
        
        logger.info("✅ Artifact removal complete")
        return Image.fromarray(result, 'RGBA')
    
    def _detect_hair_comprehensive(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Comprehensive hair detection including all hair regions"""
        
        h, w = alpha.shape
        
        # Start with basic hair region (upper half + sides)
        hair_region = np.zeros_like(alpha, dtype=bool)
        hair_region[:int(h * 0.6), :] = True  # Top 60%
        
        # Detect dark regions that are likely hair
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        dark_regions = gray < 100  # Dark pixels
        
        # Combine with texture detection
        # Hair has high texture/edges
        edges = cv2.Canny(gray, 30, 100)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        edges_dilated = cv2.dilate(edges, kernel, iterations=2)
        
        # Hair mask: dark or textured regions in upper area with alpha
        hair_mask = ((dark_regions | (edges_dilated > 0)) & 
                     hair_region & 
                     (alpha > 30))
        
        # Expand to include surrounding areas
        hair_mask = cv2.dilate(hair_mask.astype(np.uint8), kernel, iterations=3)
        
        return hair_mask.astype(bool)
    
    def _detect_gray_artifacts(self, rgb: np.ndarray, alpha: np.ndarray, 
                              hair_mask: np.ndarray) -> np.ndarray:
        """Detect gray/white artifacts around hair"""
        
        # Convert to grayscale
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Calculate color variance (gray pixels have low variance between R,G,B)
        color_variance = np.var(rgb, axis=2)
        
        # Gray/white artifacts characteristics:
        # 1. High brightness (gray > threshold)
        # 2. Low color variance (R≈G≈B)
        # 3. Semi-transparent (not fully opaque)
        # 4. Near hair edges
        
        # Find potential artifacts
        gray_pixels = gray > self.gray_threshold
        low_variance = color_variance < self.color_variance_threshold
        semi_transparent = (alpha > 20) & (alpha < 200)
        
        # Combine conditions
        potential_artifacts = gray_pixels & low_variance & semi_transparent
        
        # Focus on artifacts near hair (dilate hair mask to get edge region)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        hair_dilated = cv2.dilate(hair_mask.astype(np.uint8), kernel, iterations=1)
        hair_edge_region = hair_dilated & ~cv2.erode(hair_mask.astype(np.uint8), kernel, iterations=1)
        
        # Final artifact mask
        artifacts = potential_artifacts & hair_edge_region.astype(bool)
        
        # Also detect lighter pixels in hair region that don't belong
        # In dark hair, any pixel above certain brightness is likely artifact
        hair_gray = gray[hair_mask]
        if len(hair_gray) > 0:
            # Use median hair brightness as reference
            median_hair_brightness = np.median(hair_gray)
            
            # Pixels significantly brighter than median hair are artifacts
            brightness_artifacts = (gray > median_hair_brightness + 50) & hair_mask
            artifacts = artifacts | brightness_artifacts
        
        return artifacts
    
    def _remove_artifacts(self, alpha: np.ndarray, artifact_mask: np.ndarray) -> np.ndarray:
        """Remove artifacts by adjusting alpha"""
        
        alpha_cleaned = alpha.copy()
        
        # Make artifact pixels transparent
        alpha_cleaned[artifact_mask] = 0
        
        # Also reduce alpha for pixels near artifacts
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        artifacts_dilated = cv2.dilate(artifact_mask.astype(np.uint8), kernel, iterations=1)
        near_artifacts = artifacts_dilated & ~artifact_mask
        
        # Reduce alpha for nearby pixels
        alpha_cleaned[near_artifacts] = alpha_cleaned[near_artifacts] * 0.5
        
        return alpha_cleaned
    
    def _clean_artifact_colors(self, rgb: np.ndarray, alpha: np.ndarray, 
                              artifact_mask: np.ndarray) -> np.ndarray:
        """Clean up colors where artifacts were removed"""
        
        rgb_cleaned = rgb.copy()
        
        # For pixels near removed artifacts, adjust colors
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        near_artifacts = cv2.dilate(artifact_mask.astype(np.uint8), kernel, iterations=1)
        
        # Find clean foreground colors to use as reference
        solid_foreground = (alpha > 240) & ~near_artifacts
        
        if np.any(solid_foreground):
            # Use inpainting to fill artifact areas with better colors
            # Create mask for inpainting
            inpaint_mask = (artifact_mask | (near_artifacts & (alpha < 100))).astype(np.uint8)
            
            # Inpaint RGB channels
            rgb_inpainted = cv2.inpaint(rgb, inpaint_mask, 3, cv2.INPAINT_TELEA)
            
            # Blend based on alpha
            blend_mask = near_artifacts & (alpha > 0)
            rgb_cleaned[blend_mask] = rgb_inpainted[blend_mask]
        
        return rgb_cleaned
    
    def _final_edge_smoothing(self, alpha: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """Final smoothing of hair edges"""
        
        # Find edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        hair_dilated = cv2.dilate(hair_mask.astype(np.uint8), kernel, iterations=1)
        hair_eroded = cv2.erode(hair_mask.astype(np.uint8), kernel, iterations=1)
        edge_mask = (hair_dilated - hair_eroded) > 0
        
        # Apply gentle smoothing to edges
        alpha_smooth = alpha.copy()
        blurred = cv2.GaussianBlur(alpha.astype(float), (3, 3), 1.0)
        
        # Blend at edges
        alpha_smooth[edge_mask] = 0.5 * alpha[edge_mask] + 0.5 * blurred[edge_mask]
        
        return alpha_smooth.astype(np.uint8)


def remove_hair_artifacts(image_path: str, output_path: str = None):
    """
    Convenience function to remove hair artifacts.
    
    Args:
        image_path: Path to RGBA image
        output_path: Where to save result (optional)
    """
    # Load image
    image = Image.open(image_path)
    
    # Create remover and process
    remover = HairArtifactRemover()
    cleaned = remover.remove_hair_artifacts(image)
    
    # Save if output path provided
    if output_path:
        cleaned.save(output_path)
        logger.info(f"Saved cleaned image to: {output_path}")
    
    return cleaned