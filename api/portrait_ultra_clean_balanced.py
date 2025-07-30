#!/usr/bin/env python3
"""
Portrait Ultra Clean Balanced - Focused on visible gray edges
=============================================================
This version specifically targets gray halos and edge artifacts
while preserving hair structure.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict
from scipy.ndimage import gaussian_filter, binary_dilation, distance_transform_edt
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger("ULTRA-CLEAN-BALANCED")

class PortraitUltraCleanBalanced:
    """
    Balanced cleaning focused on removing visible gray edges and halos.
    """
    
    def __init__(self):
        # Hair region parameters
        self.hair_top_ratio = 0.6  # Top 60% is potential hair region
        self.face_safety_ratio = 0.35  # Bottom 65% is protected
        
        # Hair identification
        self.high_alpha_threshold = 230  # High alpha for sampling hair color
        self.color_tolerance = 30  # Moderate tolerance
        
        # Edge detection parameters - focused on gray halos
        self.halo_alpha_range = (40, 180)  # Semi-transparent range where halos appear
        self.halo_expand_pixels = 5  # Look for halos near edges
        self.gray_deviation_threshold = 20  # How "gray" a pixel needs to be
        
        # Processing parameters
        self.min_alpha = 30    # Minimum alpha to process
        
    def ultra_clean_fast(self, image: Image.Image) -> Image.Image:
        """Apply balanced cleaning focused on gray halos."""
        
        logger.info("⚡ Starting BALANCED ultra hair cleaning")
        
        # Convert to arrays
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = rgb.shape[:2]
        
        # Step 1: Define zones
        hair_zone, face_zone = self._define_zones(h, w)
        
        # Step 2: Identify hair color
        hair_color_info = self._identify_hair_color(rgb, alpha, hair_zone)
        logger.info(f"Hair color: RGB{hair_color_info['dominant_color']}")
        
        # Step 3: Find gray halos specifically
        gray_halos = self._find_gray_halos(rgb, alpha, hair_zone, face_zone, hair_color_info)
        
        # Step 4: Find other artifacts conservatively
        other_artifacts = self._find_other_artifacts(rgb, alpha, hair_zone, face_zone, hair_color_info)
        
        # Step 5: Combine artifacts
        all_artifacts = gray_halos | other_artifacts
        logger.info(f"Gray halos: {np.sum(gray_halos):,} pixels")
        logger.info(f"Other artifacts: {np.sum(other_artifacts):,} pixels")
        logger.info(f"Total artifacts: {np.sum(all_artifacts):,} pixels")
        
        # Step 6: Remove artifacts with appropriate strategy
        alpha_cleaned = self._remove_artifacts_balanced(alpha, all_artifacts, gray_halos)
        
        # Step 7: Conservative gap filling
        alpha_filled = self._conservative_gap_filling(alpha_cleaned, hair_zone, alpha)
        
        # Step 8: Gentle smoothing
        alpha_final = self._gentle_smoothing(alpha_filled)
        
        # Step 9: Update colors
        rgb_final = self._update_colors(rgb, alpha_final, all_artifacts, hair_color_info)
        
        # Combine
        result = np.dstack((rgb_final, alpha_final))
        
        logger.info("✅ Balanced cleaning complete")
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
        """Identify hair color from high-alpha regions."""
        
        # Sample high-alpha pixels
        solid_hair_mask = hair_zone & (alpha > self.high_alpha_threshold)
        
        if not np.any(solid_hair_mask):
            solid_hair_mask = alpha > self.high_alpha_threshold
        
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
        is_gray = color_variance < 15  # Low variance means gray
        
        # Calculate statistics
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
    
    def _find_gray_halos(self, rgb: np.ndarray, alpha: np.ndarray,
                        hair_zone: np.ndarray, face_zone: np.ndarray,
                        hair_color_info: Dict) -> np.ndarray:
        """Find gray halos around hair edges."""
        
        # Focus on semi-transparent edge pixels
        edge_pixels = (
            (alpha >= self.halo_alpha_range[0]) & 
            (alpha <= self.halo_alpha_range[1]) &
            hair_zone & ~face_zone
        )
        
        # Expand slightly to catch halos
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, 
                                         (self.halo_expand_pixels, self.halo_expand_pixels))
        edge_region = cv2.dilate(edge_pixels.astype(np.uint8), kernel) > 0
        edge_region = edge_region & hair_zone & ~face_zone
        
        # Detect "grayness" - pixels where R, G, B are very similar
        r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        
        # Calculate how gray each pixel is
        max_rgb = np.maximum(np.maximum(r, g), b)
        min_rgb = np.minimum(np.minimum(r, g), b)
        grayness = max_rgb - min_rgb  # Low values = more gray
        
        # Find gray pixels
        is_gray = grayness < self.gray_deviation_threshold
        
        # Additional check: if the hair itself is gray, look for different shades
        if hair_color_info['is_gray']:
            # For gray hair, look for darker gray halos
            hair_brightness = np.mean(hair_color_info['dominant_color'])
            pixel_brightness = (r + g + b) / 3.0
            
            # Halos are usually darker than the hair
            is_darker_gray = (pixel_brightness < hair_brightness - 30) & is_gray
            gray_halos = edge_region & is_darker_gray & (alpha < 200)
        else:
            # For colored hair, any gray in edge region is a halo
            gray_halos = edge_region & is_gray
        
        # Also include very low alpha edges
        very_low_alpha = edge_region & (alpha < 50)
        gray_halos = gray_halos | very_low_alpha
        
        return gray_halos
    
    def _find_other_artifacts(self, rgb: np.ndarray, alpha: np.ndarray,
                             hair_zone: np.ndarray, face_zone: np.ndarray,
                             hair_color_info: Dict) -> np.ndarray:
        """Find other artifacts conservatively."""
        
        # Find solid hair region
        solid_hair = (alpha > 200) & hair_zone
        
        # Expand to create internal region
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        internal_region = cv2.morphologyEx(solid_hair.astype(np.uint8), cv2.MORPH_CLOSE, kernel) > 0
        internal_region = internal_region & hair_zone & ~face_zone
        
        # Color analysis
        dominant_color = hair_color_info['dominant_color']
        color_diff = np.sqrt(np.sum((rgb - dominant_color) ** 2, axis=2))
        
        # Conservative threshold for wrong color
        wrong_color = color_diff > hair_color_info['color_range'] * 1.5
        
        # For light hair, very dark pixels are artifacts
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        if hair_color_info['is_light']:
            very_dark = gray < 50
            wrong_color = wrong_color | very_dark
        
        # Internal artifacts - be conservative
        internal_artifacts = (
            internal_region &
            wrong_color &
            (alpha >= self.min_alpha) &
            (alpha <= 180)  # Not too solid
        )
        
        # Clean up small spots
        kernel_small = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        internal_artifacts = cv2.morphologyEx(
            internal_artifacts.astype(np.uint8), 
            cv2.MORPH_OPEN, kernel_small
        ) > 0
        
        return internal_artifacts
    
    def _remove_artifacts_balanced(self, alpha: np.ndarray, all_artifacts: np.ndarray,
                                  gray_halos: np.ndarray) -> np.ndarray:
        """Remove artifacts with balanced approach."""
        
        alpha_cleaned = alpha.copy()
        
        # Complete removal for gray halos
        alpha_cleaned[gray_halos] = 0
        
        # Softer removal for other artifacts
        other_artifacts = all_artifacts & ~gray_halos
        alpha_cleaned[other_artifacts] = (alpha_cleaned[other_artifacts] * 0.3).astype(np.uint8)
        
        # Gentle feathering
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        artifact_border = cv2.dilate(all_artifacts.astype(np.uint8), kernel)
        border_only = (artifact_border > 0) & ~all_artifacts
        
        alpha_cleaned[border_only] = (alpha_cleaned[border_only] * 0.8).astype(np.uint8)
        
        return alpha_cleaned
    
    def _conservative_gap_filling(self, alpha: np.ndarray, hair_zone: np.ndarray,
                                 original_alpha: np.ndarray) -> np.ndarray:
        """Conservative gap filling."""
        
        # Only fill very small gaps
        solid_hair = (original_alpha > 220) & hair_zone
        
        if not np.any(solid_hair):
            return alpha
        
        # Small kernel
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        hair_closed = cv2.morphologyEx(solid_hair.astype(np.uint8), cv2.MORPH_CLOSE, kernel)
        
        # Very small gaps only
        small_gaps = (hair_closed > 0) & hair_zone & (alpha < 20)
        
        if np.any(small_gaps):
            # Gentle fill
            alpha[small_gaps] = 120
        
        return alpha
    
    def _gentle_smoothing(self, alpha: np.ndarray) -> np.ndarray:
        """Gentle edge smoothing."""
        
        # Light median filter
        alpha_clean = cv2.medianBlur(alpha, 3)
        
        # Gentle bilateral filter
        alpha_smooth = cv2.bilateralFilter(alpha_clean, 5, 30, 30)
        
        # Very light edge smoothing
        edges = cv2.Canny(alpha_smooth, 50, 150)
        kernel = np.ones((3, 3))
        edge_region = cv2.dilate(edges, kernel, iterations=1)
        
        blurred = cv2.GaussianBlur(alpha_smooth, (3, 3), 0.5)
        
        alpha_final = alpha_smooth.copy()
        alpha_final[edge_region > 0] = (
            0.8 * alpha_smooth[edge_region > 0] + 
            0.2 * blurred[edge_region > 0]
        ).astype(np.uint8)
        
        return alpha_final
    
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
    output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_balanced_cleaned.png"
    
    try:
        import time
        start = time.time()
        
        image = Image.open(input_path)
        cleaner = PortraitUltraCleanBalanced()
        result = cleaner.ultra_clean_fast(image)
        result.save(output_path)
        
        elapsed = time.time() - start
        print(f"✅ Balanced cleaning complete in {elapsed:.2f}s! Saved to: {output_path}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()