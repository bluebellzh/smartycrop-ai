#!/usr/bin/env python3
"""
Hair Background Cleaner - Remove gray halos OUTSIDE hair, not inside
===================================================================
Targets the gray background artifacts that appear as halos around hair.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from scipy.ndimage import binary_dilation, binary_erosion, distance_transform_edt

logger = logging.getLogger("HAIR-BACKGROUND-CLEANER")

class HairBackgroundCleaner:
    """
    Remove background halos around hair without touching the hair itself.
    """
    
    def __init__(self):
        self.halo_distance = 8  # Reduced - Look closer to hair edges
        self.gray_threshold = 40  # Increased - More aggressive gray detection
        self.brightness_threshold = 170  # Lower - Catch more gray artifacts
        
    def clean_background(self, image: Image.Image) -> Image.Image:
        """
        Remove background halos around hair.
        
        Args:
            image: RGBA image
            
        Returns:
            Cleaned image
        """
        logger.info("🎯 Cleaning background halos around hair")
        
        # Convert to numpy
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            return image
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = alpha.shape
        
        # Step 1: Find the hair (solid content)
        hair_mask = self._find_hair_mask(alpha)
        
        # Step 2: Find the halo region (OUTSIDE the hair)
        halo_region = self._find_halo_region(hair_mask)
        
        # Step 3: Find gray artifacts in the halo region
        artifacts = self._find_background_artifacts(rgb, alpha, halo_region)
        
        # Step 4: Remove artifacts
        alpha_cleaned = alpha.copy()
        alpha_cleaned[artifacts] = 0
        
        # Step 5: Smooth edges
        alpha_final = self._smooth_edges(alpha_cleaned, artifacts)
        
        # Log results
        logger.info(f"Hair pixels: {np.sum(hair_mask):,}")
        logger.info(f"Halo region pixels: {np.sum(halo_region):,}")
        logger.info(f"Artifacts removed: {np.sum(artifacts):,}")
        
        # Combine
        result = np.dstack((rgb, alpha_final))
        
        logger.info("✅ Background cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _find_hair_mask(self, alpha: np.ndarray) -> np.ndarray:
        """Find the actual hair (solid content)"""
        
        # Hair is where we have good alpha - use higher threshold to be more conservative
        hair = alpha > 150  # Increased from 100
        
        # Clean up small holes and gaps
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        hair = cv2.morphologyEx(hair.astype(np.uint8), cv2.MORPH_CLOSE, kernel)
        
        # Remove small isolated regions
        # Find connected components
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(hair, connectivity=8)
        
        # Keep only larger components
        min_size = 500
        hair_clean = np.zeros_like(hair)
        for i in range(1, num_labels):
            if stats[i, cv2.CC_STAT_AREA] >= min_size:
                hair_clean[labels == i] = 1
        
        return hair_clean.astype(bool)
    
    def _find_halo_region(self, hair_mask: np.ndarray) -> np.ndarray:
        """Find the region around hair where halos appear"""
        
        # Dilate hair to find surrounding area
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, 
                                          (self.halo_distance * 2, self.halo_distance * 2))
        hair_dilated = cv2.dilate(hair_mask.astype(np.uint8), kernel, iterations=1)
        
        # Halo region is the dilated area minus the actual hair
        halo_region = hair_dilated & ~hair_mask
        
        # Also limit to upper portion of image (where hair is)
        h = hair_mask.shape[0]
        halo_region[int(h * 0.6):, :] = False  # Don't process lower portion
        
        return halo_region.astype(bool)
    
    def _find_background_artifacts(self, rgb: np.ndarray, alpha: np.ndarray, 
                                  halo_region: np.ndarray) -> np.ndarray:
        """Find gray background artifacts in the halo region"""
        
        # Calculate color properties
        # Gray pixels have low variance between RGB channels
        rgb_variance = np.var(rgb, axis=2)
        is_gray = rgb_variance < self.gray_threshold
        
        # Also check brightness
        brightness = np.mean(rgb, axis=2)
        is_light = brightness > self.brightness_threshold  # Use configurable threshold
        
        # Semi-transparent pixels in halo region
        is_semi_transparent = (alpha > 20) & (alpha < 240)
        
        # Background artifacts are:
        # 1. In the halo region (OUTSIDE hair)
        # 2. Gray or very light
        # 3. Semi-transparent
        artifacts = (
            halo_region &  # Must be outside hair
            (is_gray | is_light) &  # Gray or light colored
            is_semi_transparent  # Not fully opaque
        )
        
        # Also include very light pixels in halo region regardless of transparency
        very_light = brightness > 230
        artifacts = artifacts | (halo_region & very_light)
        
        # Clean up using morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        artifacts = cv2.morphologyEx(artifacts.astype(np.uint8), 
                                    cv2.MORPH_OPEN, kernel).astype(bool)
        
        return artifacts
    
    def _smooth_edges(self, alpha: np.ndarray, removed_mask: np.ndarray) -> np.ndarray:
        """Smooth edges after artifact removal with better feathering"""
        
        if not np.any(removed_mask):
            return alpha
        
        alpha_smooth = alpha.copy().astype(float)
        
        # Multi-scale smoothing for natural edges
        # Find transition zones at different distances
        kernels = [
            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)),
            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)),
            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        ]
        
        # Create gradient of influence
        removed_float = removed_mask.astype(float)
        
        for i, kernel in enumerate(kernels):
            # Distance from removed areas
            dilated = cv2.dilate(removed_mask.astype(np.uint8), kernel, iterations=1)
            ring = (dilated & ~removed_mask).astype(float)
            
            # Stronger blur for areas closer to removed pixels
            blur_strength = 2.0 - i * 0.5  # 2.0, 1.5, 1.0
            blurred = cv2.GaussianBlur(alpha, (7, 7), blur_strength)
            
            # Blend based on distance
            weight = ring * (0.7 - i * 0.2)  # 0.7, 0.5, 0.3
            alpha_smooth = alpha_smooth * (1 - weight) + blurred * weight
        
        # Final pass with bilateral filter for edge-preserving smoothing
        alpha_smooth = cv2.bilateralFilter(
            alpha_smooth.astype(np.float32), 
            d=5, 
            sigmaColor=30, 
            sigmaSpace=30
        )
        
        return np.clip(alpha_smooth, 0, 255).astype(np.uint8)


def clean_hair_background(image_path: str, output_path: str = None):
    """
    Clean background around hair.
    
    Args:
        image_path: Path to RGBA image
        output_path: Where to save result
    """
    image = Image.open(image_path)
    cleaner = HairBackgroundCleaner()
    cleaned = cleaner.clean_background(image)
    
    if output_path:
        cleaned.save(output_path)
        logger.info(f"Saved to: {output_path}")
    
    return cleaned