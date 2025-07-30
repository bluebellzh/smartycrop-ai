#!/usr/bin/env python3
"""
Portrait Ultra Clean Outer Edge - Removes pixels outside hair boundary
=====================================================================
This version specifically targets and removes semi-transparent pixels
that are outside the main hair boundary.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict
from scipy.ndimage import gaussian_filter, binary_dilation, distance_transform_edt, binary_erosion
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger("ULTRA-CLEAN-OUTER-EDGE")

class PortraitUltraCleanOuterEdge:
    """
    Removes artifacts outside the hair boundary while preserving internal structure.
    """
    
    def __init__(self):
        # Hair region parameters
        self.hair_top_ratio = 0.65  # Top 65% is potential hair region
        self.face_safety_ratio = 0.35  # Bottom 65% is protected
        
        # Hair boundary detection
        self.solid_alpha_threshold = 240  # Very solid pixels define the boundary
        self.boundary_alpha_threshold = 200  # Pixels above this are "inside"
        
        # Outer edge cleaning parameters
        self.outer_edge_max_alpha = 180  # Remove semi-transparent pixels outside
        self.outer_edge_expand = 3  # How much to expand from solid boundary
        
        # Color tolerance
        self.color_tolerance = 25
        
    def ultra_clean_fast(self, image: Image.Image) -> Image.Image:
        """Apply outer edge cleaning."""
        
        logger.info("⚡ Starting OUTER EDGE ultra hair cleaning")
        
        # Convert to arrays
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = rgb.shape[:2]
        
        # Step 1: Define zones
        hair_zone, face_zone = self._define_zones(h, w)
        
        # Step 2: Find the solid hair boundary
        hair_boundary = self._find_hair_boundary(alpha, hair_zone)
        
        # Step 3: Identify hair color
        hair_color_info = self._identify_hair_color(rgb, alpha, hair_boundary)
        logger.info(f"Hair color: RGB{hair_color_info['dominant_color']}")
        
        # Step 4: Find pixels outside the hair boundary
        outer_artifacts = self._find_outer_edge_artifacts(
            rgb, alpha, hair_boundary, hair_zone, face_zone, hair_color_info
        )
        
        # Step 5: Find inner artifacts (conservative)
        inner_artifacts = self._find_inner_artifacts(
            rgb, alpha, hair_boundary, face_zone, hair_color_info
        )
        
        # Step 6: Combine artifacts
        all_artifacts = outer_artifacts | inner_artifacts
        logger.info(f"Outer edge artifacts: {np.sum(outer_artifacts):,} pixels")
        logger.info(f"Inner artifacts: {np.sum(inner_artifacts):,} pixels")
        logger.info(f"Total artifacts: {np.sum(all_artifacts):,} pixels")
        
        # Step 7: Remove artifacts
        alpha_cleaned = self._remove_artifacts(alpha, all_artifacts, outer_artifacts)
        
        # Step 8: Clean up edges
        alpha_final = self._clean_edges(alpha_cleaned, hair_boundary)
        
        # Step 9: Update colors
        rgb_final = self._update_colors(rgb, alpha_final, all_artifacts, hair_color_info)
        
        # Combine
        result = np.dstack((rgb_final, alpha_final))
        
        logger.info("✅ Outer edge cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _define_zones(self, h: int, w: int) -> Tuple[np.ndarray, np.ndarray]:
        """Define hair zone and face protection zone."""
        
        hair_zone = np.zeros((h, w), dtype=bool)
        hair_zone[:int(h * self.hair_top_ratio), :] = True
        
        face_zone = np.zeros((h, w), dtype=bool)
        face_zone[int(h * self.face_safety_ratio):, :] = True
        
        return hair_zone, face_zone
    
    def _find_hair_boundary(self, alpha: np.ndarray, hair_zone: np.ndarray) -> np.ndarray:
        """Find the solid hair boundary."""
        
        # Start with very solid pixels
        solid_hair = (alpha > self.solid_alpha_threshold) & hair_zone
        
        if not np.any(solid_hair):
            # Fallback to lower threshold
            solid_hair = (alpha > self.boundary_alpha_threshold) & hair_zone
        
        # Fill small holes in the hair mass
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        hair_filled = cv2.morphologyEx(solid_hair.astype(np.uint8), cv2.MORPH_CLOSE, kernel)
        
        # Smooth the boundary
        hair_boundary = cv2.morphologyEx(hair_filled, cv2.MORPH_OPEN, kernel) > 0
        
        return hair_boundary
    
    def _identify_hair_color(self, rgb: np.ndarray, alpha: np.ndarray, 
                            hair_boundary: np.ndarray) -> Dict:
        """Identify hair color from solid regions."""
        
        # Sample from solid hair boundary
        solid_hair_mask = hair_boundary & (alpha > 230)
        
        if not np.any(solid_hair_mask):
            solid_hair_mask = hair_boundary & (alpha > 200)
        
        hair_pixels = rgb[solid_hair_mask]
        
        if len(hair_pixels) == 0:
            return {
                'dominant_color': np.array([180, 180, 180]),
                'color_range': 30,
                'is_light': True,
                'is_gray': True
            }
        
        # Sample for speed
        if len(hair_pixels) > 1000:
            idx = np.random.choice(len(hair_pixels), 1000, replace=False)
            hair_pixels = hair_pixels[idx]
        
        # Find dominant color
        dominant_color = np.median(hair_pixels, axis=0)
        
        # Check if hair is gray/white
        r, g, b = dominant_color
        color_variance = np.std([r, g, b])
        is_gray = color_variance < 15
        
        gray_value = np.mean(dominant_color)
        is_light = gray_value > 150
        
        # Color variation
        color_std = np.std(hair_pixels, axis=0)
        color_range = np.mean(color_std) + self.color_tolerance
        
        return {
            'dominant_color': dominant_color.astype(np.uint8),
            'color_range': color_range,
            'is_light': is_light,
            'is_gray': is_gray
        }
    
    def _find_outer_edge_artifacts(self, rgb: np.ndarray, alpha: np.ndarray,
                                   hair_boundary: np.ndarray, hair_zone: np.ndarray,
                                   face_zone: np.ndarray, hair_color_info: Dict) -> np.ndarray:
        """Find artifacts outside the hair boundary."""
        
        # Expand hair boundary slightly to define "inside" region
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, 
                                         (self.outer_edge_expand * 2 + 1, 
                                          self.outer_edge_expand * 2 + 1))
        hair_inside = cv2.dilate(hair_boundary.astype(np.uint8), kernel) > 0
        
        # Everything outside this expanded boundary is potentially an artifact
        outside_boundary = ~hair_inside & hair_zone & ~face_zone
        
        # Find semi-transparent pixels outside the boundary
        outer_artifacts = outside_boundary & (alpha > 0) & (alpha < self.outer_edge_max_alpha)
        
        # Also check for wrong color pixels outside
        dominant_color = hair_color_info['dominant_color']
        color_diff = np.sqrt(np.sum((rgb - dominant_color) ** 2, axis=2))
        wrong_color_outside = (color_diff > hair_color_info['color_range'] * 0.8) & outside_boundary & (alpha > 0)
        
        outer_artifacts = outer_artifacts | wrong_color_outside
        
        # For gray/white hair, also remove darker pixels outside
        if hair_color_info['is_light']:
            gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
            dark_outside = (gray < 100) & outside_boundary & (alpha > 0)
            outer_artifacts = outer_artifacts | dark_outside
        
        # Expand outer artifacts slightly to catch connected pixels
        kernel_small = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        outer_artifacts = cv2.dilate(outer_artifacts.astype(np.uint8), kernel_small) > 0
        outer_artifacts = outer_artifacts & ~face_zone
        
        return outer_artifacts
    
    def _find_inner_artifacts(self, rgb: np.ndarray, alpha: np.ndarray,
                             hair_boundary: np.ndarray, face_zone: np.ndarray,
                             hair_color_info: Dict) -> np.ndarray:
        """Find artifacts inside the hair (conservative)."""
        
        # Only look for very obvious artifacts inside
        internal_region = hair_boundary & ~face_zone
        
        # Color analysis
        dominant_color = hair_color_info['dominant_color']
        color_diff = np.sqrt(np.sum((rgb - dominant_color) ** 2, axis=2))
        
        # Very wrong color
        very_wrong_color = color_diff > hair_color_info['color_range'] * 2
        
        # For light hair, very dark pixels are artifacts
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        if hair_color_info['is_light']:
            very_dark = gray < 40
            very_wrong_color = very_wrong_color | very_dark
        
        # Internal artifacts - be very conservative
        internal_artifacts = (
            internal_region &
            very_wrong_color &
            (alpha > 30) &
            (alpha < 150)  # Only semi-transparent
        )
        
        # Clean up small spots
        kernel_small = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        internal_artifacts = cv2.morphologyEx(
            internal_artifacts.astype(np.uint8), 
            cv2.MORPH_OPEN, kernel_small
        ) > 0
        
        return internal_artifacts
    
    def _remove_artifacts(self, alpha: np.ndarray, all_artifacts: np.ndarray,
                         outer_artifacts: np.ndarray) -> np.ndarray:
        """Remove artifacts with focus on outer edges."""
        
        alpha_cleaned = alpha.copy()
        
        # Complete removal for outer artifacts
        alpha_cleaned[outer_artifacts] = 0
        
        # Softer removal for inner artifacts
        inner_artifacts = all_artifacts & ~outer_artifacts
        alpha_cleaned[inner_artifacts] = (alpha_cleaned[inner_artifacts] * 0.2).astype(np.uint8)
        
        # Feather the edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        artifact_border = cv2.dilate(all_artifacts.astype(np.uint8), kernel)
        border_only = (artifact_border > 0) & ~all_artifacts
        
        alpha_cleaned[border_only] = (alpha_cleaned[border_only] * 0.7).astype(np.uint8)
        
        return alpha_cleaned
    
    def _clean_edges(self, alpha: np.ndarray, hair_boundary: np.ndarray) -> np.ndarray:
        """Clean up the edges after artifact removal."""
        
        # Find edge pixels
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        boundary_dilated = cv2.dilate(hair_boundary.astype(np.uint8), kernel)
        boundary_eroded = cv2.erode(hair_boundary.astype(np.uint8), kernel)
        edge_region = (boundary_dilated > 0) & (boundary_eroded == 0)
        
        # Smooth edges
        alpha_smooth = alpha.copy()
        
        # Apply bilateral filter for edge preservation
        alpha_smooth = cv2.bilateralFilter(alpha_smooth, 5, 50, 50)
        
        # Additional smoothing on edges
        edge_pixels = edge_region & (alpha > 0)
        if np.any(edge_pixels):
            blurred = cv2.GaussianBlur(alpha_smooth, (5, 5), 1.0)
            alpha_smooth[edge_pixels] = (
                0.6 * alpha_smooth[edge_pixels] + 
                0.4 * blurred[edge_pixels]
            ).astype(np.uint8)
        
        # Clean up very low alpha pixels
        alpha_smooth[alpha_smooth < 15] = 0
        
        return alpha_smooth
    
    def _update_colors(self, rgb: np.ndarray, alpha: np.ndarray,
                      artifacts: np.ndarray, hair_color_info: Dict) -> np.ndarray:
        """Update colors in artifact areas."""
        
        rgb_final = rgb.copy()
        
        # Only update where we completely removed pixels
        update_mask = artifacts & (alpha == 0)
        
        if np.any(update_mask):
            rgb_final[update_mask] = hair_color_info['dominant_color']
        
        return rgb_final


if __name__ == "__main__":
    import sys
    
    input_path = sys.argv[1] if len(sys.argv) > 1 else "portrait_result.png"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_outer_edge_cleaned.png"
    
    try:
        import time
        start = time.time()
        
        image = Image.open(input_path)
        cleaner = PortraitUltraCleanOuterEdge()
        result = cleaner.ultra_clean_fast(image)
        result.save(output_path)
        
        elapsed = time.time() - start
        print(f"✅ Outer edge cleaning complete in {elapsed:.2f}s! Saved to: {output_path}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()