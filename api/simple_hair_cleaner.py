#!/usr/bin/env python3
"""
Simple Hair Cleaner - Direct approach to removing gray halos
===========================================================
Focuses on removing light-colored pixels around hair edges.
"""
import cv2
import numpy as np
from PIL import Image
import logging

logger = logging.getLogger("SIMPLE-HAIR-CLEANER")

class SimpleHairCleaner:
    """
    Simple and direct approach to removing background artifacts from hair.
    """
    
    def __init__(self):
        self.brightness_threshold = 180  # Pixels brighter than this in hair region
        self.gray_variance_threshold = 20   # Low RGB variance indicates gray
        
    def clean_hair(self, image: Image.Image) -> Image.Image:
        """
        Clean hair by removing bright/gray pixels in hair regions.
        
        Args:
            image: RGBA image
            
        Returns:
            Cleaned image
        """
        logger.info("🧹 Cleaning hair edges")
        
        # Convert to numpy
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            return image
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = alpha.shape
        
        # Step 1: Define strict hair-only region (no face)
        hair_mask = self._create_hair_mask(h, w, rgb, alpha)
        
        # Step 2: Find pixels to remove
        remove_mask = self._find_artifacts(rgb, alpha, hair_mask)
        
        # Debug logging
        logger.info(f"Hair mask pixels: {np.sum(hair_mask):,}")
        logger.info(f"Artifacts found: {np.sum(remove_mask):,}")
        
        # Step 3: Remove artifacts
        alpha_cleaned = alpha.copy()
        alpha_cleaned[remove_mask] = 0
        
        # Step 4: Smooth edges
        alpha_final = self._smooth_result(alpha_cleaned, remove_mask)
        
        # Combine
        result = np.dstack((rgb, alpha_final))
        
        logger.info("✅ Cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _create_hair_mask(self, h: int, w: int, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Create mask for hair region only"""
        
        # Basic hair region - top portion
        hair_mask = np.zeros((h, w), dtype=bool)
        
        # Only process top 50% of image
        hair_mask[:int(h * 0.5), :] = True
        
        # Exclude central face area more aggressively
        face_top = int(h * 0.25)
        face_bottom = int(h * 0.55)
        face_left = int(w * 0.2)
        face_right = int(w * 0.8)
        hair_mask[face_top:face_bottom, face_left:face_right] = False
        
        # Only include areas with some alpha
        hair_mask = hair_mask & (alpha > 20)
        
        # Expand to catch edge artifacts
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        hair_mask = cv2.dilate(hair_mask.astype(np.uint8), kernel, iterations=1).astype(bool)
        
        return hair_mask
    
    def _find_artifacts(self, rgb: np.ndarray, alpha: np.ndarray, 
                       hair_mask: np.ndarray) -> np.ndarray:
        """Find artifact pixels to remove"""
        
        # Simple RGB-based detection
        # Calculate brightness as average of RGB
        brightness = np.mean(rgb, axis=2)
        
        # Calculate RGB variance to detect gray pixels
        rgb_variance = np.var(rgb, axis=2)
        
        # Gray pixels have low variance (R≈G≈B)
        is_gray = rgb_variance < self.gray_variance_threshold
        
        # Bright pixels
        is_bright = brightness > self.brightness_threshold
        
        # Very bright pixels are always suspicious in hair
        is_very_bright = brightness > 220
        
        # Semi-transparent pixels are more likely to be artifacts
        # Include nearly opaque pixels too since artifacts can be quite solid
        is_semi_transparent = (alpha > 50) & (alpha < 255)
        
        # Light gray detection - specific RGB range
        is_light_gray = (
            (rgb[:, :, 0] > 180) & (rgb[:, :, 0] < 250) &
            (rgb[:, :, 1] > 180) & (rgb[:, :, 1] < 250) &
            (rgb[:, :, 2] > 180) & (rgb[:, :, 2] < 250) &
            is_gray
        )
        
        # Debug logging
        logger.info(f"Bright pixels in hair: {np.sum(hair_mask & is_bright):,}")
        logger.info(f"Gray pixels in hair: {np.sum(hair_mask & is_gray):,}")
        logger.info(f"Light gray pixels in hair: {np.sum(hair_mask & is_light_gray):,}")
        logger.info(f"Semi-transparent in hair: {np.sum(hair_mask & is_semi_transparent):,}")
        logger.info(f"Light gray AND semi-transparent: {np.sum(hair_mask & is_light_gray & is_semi_transparent):,}")
        
        # Combine criteria
        artifacts = (
            hair_mask &  # Must be in hair region
            is_semi_transparent &  # Must be semi-transparent
            (
                is_light_gray |  # Light gray pixels
                (is_bright & is_gray) |  # Bright gray pixels
                is_very_bright  # Very bright pixels
            )
        )
        
        # Also remove isolated pixels
        # Clean up using morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        
        # Remove very small groups
        artifacts = cv2.morphologyEx(artifacts.astype(np.uint8), 
                                    cv2.MORPH_OPEN, kernel).astype(bool)
        
        # But also catch pixels near edges
        edges = cv2.Canny(alpha, 50, 150)
        edge_region = cv2.dilate(edges, kernel, iterations=3) > 0
        
        # Bright pixels near edges in hair region
        edge_artifacts = (
            hair_mask & 
            edge_region & 
            (brightness > 200) &
            is_semi_transparent
        )
        
        # Combine
        final_artifacts = artifacts | edge_artifacts
        
        return final_artifacts
    
    def _smooth_result(self, alpha: np.ndarray, removed_mask: np.ndarray) -> np.ndarray:
        """Smooth the edges after removal"""
        
        # Find edges of removed regions
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        removed_dilated = cv2.dilate(removed_mask.astype(np.uint8), kernel, iterations=1)
        edge_region = removed_dilated & ~removed_mask
        
        # Apply gentle smoothing to edges
        alpha_smooth = alpha.copy()
        blurred = cv2.GaussianBlur(alpha.astype(float), (5, 5), 1.5)
        
        # Blend at edges
        alpha_smooth[edge_region] = blurred[edge_region] * 0.5
        
        return alpha_smooth.astype(np.uint8)


def clean_hair_simple(image_path: str, output_path: str = None):
    """
    Simple hair cleaning function.
    
    Args:
        image_path: Path to RGBA image
        output_path: Where to save result
    """
    image = Image.open(image_path)
    cleaner = SimpleHairCleaner()
    cleaned = cleaner.clean_hair(image)
    
    if output_path:
        cleaned.save(output_path)
        logger.info(f"Saved to: {output_path}")
    
    return cleaned