#!/usr/bin/env python3
"""
Portrait Ultra Clean Extreme - Maximum aggressive cleaning
=========================================================
This version applies extreme cleaning to remove all edge artifacts
and semi-transparent pixels around hair.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict
from scipy.ndimage import gaussian_filter, binary_dilation, distance_transform_edt
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger("ULTRA-CLEAN-EXTREME")

class PortraitUltraCleanExtreme:
    """
    Extreme cleaning - removes all questionable pixels aggressively.
    """
    
    def __init__(self):
        # Hair region parameters
        self.hair_top_ratio = 0.7  # Top 70% is potential hair region
        self.face_safety_ratio = 0.4  # Bottom 60% is protected
        
        # Hair identification
        self.high_alpha_threshold = 240  # Very high alpha for sampling hair color
        self.color_tolerance = 15  # Very tight tolerance
        
        # Extreme edge detection parameters
        self.edge_alpha_threshold = 250  # Almost everything is considered edge
        self.edge_expand_pixels = 30  # Look very far for artifacts
        self.semi_transparent_threshold = 240  # Anything below this is suspicious
        
        # Processing parameters
        self.min_alpha = 10    # Catch everything
        self.max_alpha = 250   # Almost everything
        
    def ultra_clean_fast(self, image: Image.Image) -> Image.Image:
        """Apply extreme cleaning."""
        
        logger.info("🔥🔥🔥 Starting EXTREME ultra hair cleaning")
        
        # Convert to arrays
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = rgb.shape[:2]
        
        # Step 1: Define zones
        hair_zone, face_zone = self._define_zones(h, w)
        
        # Step 2: Identify hair color from only the most solid pixels
        hair_color_info = self._identify_hair_color(rgb, alpha, hair_zone)
        logger.info(f"Hair color: RGB{hair_color_info['dominant_color']}")
        
        # Step 3: Find ALL semi-transparent pixels as potential artifacts
        artifacts = self._find_all_artifacts_extreme(
            rgb, alpha, hair_zone, face_zone, hair_color_info
        )
        
        logger.info(f"Total artifacts to remove: {np.sum(artifacts):,} pixels")
        
        # Step 4: Remove artifacts completely
        alpha_cleaned = self._remove_artifacts_extreme(alpha, artifacts)
        
        # Step 5: Aggressive gap filling
        alpha_filled = self._aggressive_gap_filling(alpha_cleaned, hair_zone, alpha)
        
        # Step 6: Strong smoothing
        alpha_final = self._extreme_smoothing(alpha_filled)
        
        # Step 7: Update colors
        rgb_final = self._update_colors(rgb, alpha_final, artifacts, hair_color_info)
        
        # Combine
        result = np.dstack((rgb_final, alpha_final))
        
        logger.info("✅ Extreme cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _define_zones(self, h: int, w: int) -> Tuple[np.ndarray, np.ndarray]:
        """Define hair zone and face protection zone."""
        
        hair_zone = np.zeros((h, w), dtype=bool)
        hair_zone[:int(h * self.hair_top_ratio), :] = True
        
        face_zone = np.zeros((h, w), dtype=bool)
        face_zone[int(h * self.face_safety_ratio):, :] = True
        
        return hair_zone, face_zone
    
    def _identify_hair_color(self, rgb: np.ndarray, alpha: np.ndarray, 
                            hair_zone: np.ndarray) -> Dict:
        """Identify hair color from only the most solid pixels."""
        
        # Sample only very high alpha pixels
        solid_hair_mask = hair_zone & (alpha > self.high_alpha_threshold)
        
        if not np.any(solid_hair_mask):
            solid_hair_mask = alpha > self.high_alpha_threshold
        
        hair_pixels = rgb[solid_hair_mask]
        
        if len(hair_pixels) == 0:
            return {
                'dominant_color': np.array([180, 180, 180]),
                'color_range': 20,
                'is_light': True
            }
        
        # Use median for most common color
        dominant_color = np.median(hair_pixels, axis=0)
        
        # Very tight color range
        color_std = np.std(hair_pixels, axis=0)
        color_range = np.mean(color_std) * 0.5 + self.color_tolerance
        
        gray_value = np.mean(dominant_color)
        is_light = gray_value > 150
        
        return {
            'dominant_color': dominant_color.astype(np.uint8),
            'color_range': color_range,
            'is_light': is_light
        }
    
    def _find_all_artifacts_extreme(self, rgb: np.ndarray, alpha: np.ndarray,
                                   hair_zone: np.ndarray, face_zone: np.ndarray,
                                   hair_color_info: Dict) -> np.ndarray:
        """Find ALL potential artifacts extremely aggressively."""
        
        # Start with all semi-transparent pixels in hair zone
        semi_transparent = (alpha > 0) & (alpha < self.semi_transparent_threshold)
        artifacts = semi_transparent & hair_zone & ~face_zone
        
        # Expand the artifact detection area significantly
        kernel_large = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, 
                                                (self.edge_expand_pixels, self.edge_expand_pixels))
        
        # Find solid hair core
        solid_hair = (alpha > 245) & hair_zone
        
        # Anything not connected to solid hair core is suspicious
        if np.any(solid_hair):
            # Dilate solid hair to find connected regions
            hair_dilated = cv2.dilate(solid_hair.astype(np.uint8), kernel_large, iterations=3)
            
            # Anything in hair zone but not connected to solid hair
            disconnected = hair_zone & ~(hair_dilated > 0) & (alpha > 0)
            artifacts = artifacts | disconnected
        
        # Color-based detection - very strict
        dominant_color = hair_color_info['dominant_color']
        color_diff = np.sqrt(np.sum((rgb - dominant_color) ** 2, axis=2))
        
        # Any pixel that doesn't match hair color closely
        wrong_color = color_diff > hair_color_info['color_range']
        artifacts = artifacts | (wrong_color & hair_zone & ~face_zone & (alpha > 0))
        
        # For light hair, remove all dark pixels
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        if hair_color_info['is_light']:
            dark_pixels = gray < 120  # Much higher threshold
            artifacts = artifacts | (dark_pixels & hair_zone & ~face_zone & (alpha > 0))
        else:
            # For dark hair, remove very light pixels
            light_pixels = gray > 200
            artifacts = artifacts | (light_pixels & hair_zone & ~face_zone & (alpha > 0))
        
        # Remove all edge pixels (extreme edge cleaning)
        # Find image edges
        edges = cv2.Canny(alpha, 30, 100)
        kernel_edge = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        edge_region = cv2.dilate(edges, kernel_edge, iterations=2) > 0
        
        # All edges in hair zone are artifacts
        artifacts = artifacts | (edge_region & hair_zone & ~face_zone & (alpha > 0))
        
        # Final expansion of artifact regions
        kernel_final = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        artifacts = cv2.dilate(artifacts.astype(np.uint8), kernel_final) > 0
        artifacts = artifacts & ~face_zone
        
        return artifacts
    
    def _remove_artifacts_extreme(self, alpha: np.ndarray, artifacts: np.ndarray) -> np.ndarray:
        """Remove artifacts extremely aggressively."""
        
        alpha_cleaned = alpha.copy()
        
        # Complete removal of all artifacts
        alpha_cleaned[artifacts] = 0
        
        # Extreme feathering - multiple layers
        # First layer - immediate neighbors
        kernel1 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
        border1 = cv2.dilate(artifacts.astype(np.uint8), kernel1)
        border1_only = (border1 > 0) & ~artifacts
        alpha_cleaned[border1_only] = (alpha_cleaned[border1_only] * 0.3).astype(np.uint8)
        
        # Second layer
        kernel2 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        border2 = cv2.dilate(border1, kernel2)
        border2_only = (border2 > 0) & ~border1
        alpha_cleaned[border2_only] = (alpha_cleaned[border2_only] * 0.6).astype(np.uint8)
        
        # Third layer
        kernel3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        border3 = cv2.dilate(border2, kernel3)
        border3_only = (border3 > 0) & ~border2
        alpha_cleaned[border3_only] = (alpha_cleaned[border3_only] * 0.8).astype(np.uint8)
        
        return alpha_cleaned
    
    def _aggressive_gap_filling(self, alpha: np.ndarray, hair_zone: np.ndarray,
                               original_alpha: np.ndarray) -> np.ndarray:
        """Aggressively fill gaps in hair region."""
        
        # Find solid hair areas
        solid_hair = (original_alpha > 230) & hair_zone
        
        if not np.any(solid_hair):
            return alpha
        
        # Large kernel for aggressive closing
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))
        hair_closed = cv2.morphologyEx(solid_hair.astype(np.uint8), 
                                      cv2.MORPH_CLOSE, kernel, iterations=2)
        
        # Fill all gaps within closed region
        gaps = (hair_closed > 0) & hair_zone & (alpha < 100)
        
        if np.any(gaps):
            # Strong fill
            dist = distance_transform_edt(hair_closed)
            max_dist = 20
            
            fill_alpha = 255 * np.exp(-dist / max_dist)
            fill_alpha = np.clip(fill_alpha, 0, 255).astype(np.uint8)
            
            alpha[gaps] = np.maximum(alpha[gaps], fill_alpha[gaps]).astype(np.uint8)
        
        return alpha
    
    def _extreme_smoothing(self, alpha: np.ndarray) -> np.ndarray:
        """Apply extreme smoothing to create clean edges."""
        
        # Strong median filter
        alpha_clean = cv2.medianBlur(alpha, 7)
        
        # Strong bilateral filter
        alpha_smooth = cv2.bilateralFilter(alpha_clean, 9, 100, 100)
        
        # Aggressive edge smoothing
        edges = cv2.Canny(alpha_smooth, 20, 80)
        kernel = np.ones((7, 7))
        edge_region = cv2.dilate(edges, kernel, iterations=3)
        
        # Strong Gaussian blur
        blurred = cv2.GaussianBlur(alpha_smooth, (11, 11), 3.0)
        
        alpha_final = alpha_smooth.copy()
        alpha_final[edge_region > 0] = blurred[edge_region > 0]
        
        # Final threshold to create cleaner edges
        alpha_final[alpha_final < 20] = 0
        alpha_final[alpha_final > 235] = 255
        
        return alpha_final
    
    def _update_colors(self, rgb: np.ndarray, alpha: np.ndarray,
                      artifacts: np.ndarray, hair_color_info: Dict) -> np.ndarray:
        """Update colors in artifact areas."""
        
        rgb_final = rgb.copy()
        
        # Update all artifact areas
        update_mask = artifacts
        
        if np.any(update_mask):
            # Use hair color for all removed areas
            rgb_final[update_mask] = hair_color_info['dominant_color']
            
            # Also update semi-transparent areas near artifacts
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            near_artifacts = cv2.dilate(artifacts.astype(np.uint8), kernel) > 0
            semi_transparent_near = near_artifacts & (alpha > 0) & (alpha < 200)
            
            if np.any(semi_transparent_near):
                # Blend towards hair color
                blend_factor = alpha[semi_transparent_near] / 255.0
                rgb_final[semi_transparent_near] = (
                    rgb_final[semi_transparent_near] * blend_factor[:, np.newaxis] +
                    hair_color_info['dominant_color'] * (1 - blend_factor[:, np.newaxis])
                ).astype(np.uint8)
        
        return rgb_final


if __name__ == "__main__":
    import sys
    
    input_path = sys.argv[1] if len(sys.argv) > 1 else "portrait_result.png"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_extreme_cleaned.png"
    
    try:
        import time
        start = time.time()
        
        image = Image.open(input_path)
        cleaner = PortraitUltraCleanExtreme()
        result = cleaner.ultra_clean_fast(image)
        result.save(output_path)
        
        elapsed = time.time() - start
        print(f"✅ Extreme cleaning complete in {elapsed:.2f}s! Saved to: {output_path}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()