#!/usr/bin/env python3
"""
Portrait Ultra Clean Aggressive Edge - More aggressive edge cleaning
==================================================================
This version is more aggressive in detecting and removing edge artifacts
around hair boundaries.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict
from scipy.ndimage import gaussian_filter, binary_dilation, distance_transform_edt
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger("ULTRA-CLEAN-AGGRESSIVE-EDGE")

class PortraitUltraCleanAggressiveEdge:
    """
    More aggressive edge cleaning for hair boundaries.
    """
    
    def __init__(self):
        # Hair region parameters
        self.hair_top_ratio = 0.6  # Top 60% is potential hair region
        self.face_safety_ratio = 0.35  # Bottom 65% is protected
        
        # Hair identification
        self.high_alpha_threshold = 220  # High alpha for sampling hair color
        self.color_tolerance = 25  # Tighter tolerance for hair color matching
        
        # More aggressive edge detection parameters
        self.edge_alpha_threshold = 200  # Higher threshold - consider more pixels as edges
        self.edge_expand_pixels = 20  # Look further for edge artifacts
        self.edge_darkness_threshold = 50  # Lower threshold for dark edges
        
        # Processing parameters
        self.min_alpha = 20    # Lower minimum alpha to catch more
        self.max_alpha = 230   # Higher max alpha for artifacts
        
    def ultra_clean_fast(self, image: Image.Image) -> Image.Image:
        """Apply aggressive edge cleaning."""
        
        logger.info("🔥 Starting AGGRESSIVE EDGE ultra hair cleaning")
        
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
        
        # Step 3: Aggressively find edge artifacts
        edge_artifacts = self._find_edge_artifacts_aggressive(
            rgb, alpha, hair_zone, face_zone, hair_color_info
        )
        
        # Step 4: Find internal artifacts (less aggressive)
        internal_artifacts = self._find_internal_artifacts(
            rgb, alpha, hair_zone, face_zone, hair_color_info
        )
        
        # Step 5: Combine all artifacts
        all_artifacts = edge_artifacts | internal_artifacts
        logger.info(f"Total artifacts: {np.sum(all_artifacts):,} pixels")
        logger.info(f"Edge artifacts: {np.sum(edge_artifacts):,} pixels")
        
        # Step 6: Remove artifacts aggressively
        alpha_cleaned = self._remove_artifacts_aggressive(alpha, all_artifacts, edge_artifacts)
        
        # Step 7: Fill gaps
        alpha_filled = self._smart_gap_filling(alpha_cleaned, hair_zone, alpha)
        
        # Step 8: Final smoothing
        alpha_final = self._final_smoothing(alpha_filled)
        
        # Step 9: Update colors
        rgb_final = self._update_colors(rgb, alpha_final, all_artifacts, hair_color_info)
        
        # Combine
        result = np.dstack((rgb_final, alpha_final))
        
        logger.info("✅ Aggressive edge cleaning complete")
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
                'is_light': True
            }
        
        # Sample for speed
        if len(hair_pixels) > 1000:
            idx = np.random.choice(len(hair_pixels), 1000, replace=False)
            hair_pixels = hair_pixels[idx]
        
        # Find dominant color
        dominant_color = np.median(hair_pixels, axis=0)
        
        # Calculate statistics
        gray_value = np.mean(dominant_color)
        is_light = gray_value > 150
        
        # Color variation
        color_std = np.std(hair_pixels, axis=0)
        color_range = np.mean(color_std) + self.color_tolerance
        
        return {
            'dominant_color': dominant_color.astype(np.uint8),
            'color_range': color_range,
            'is_light': is_light
        }
    
    def _find_edge_artifacts_aggressive(self, rgb: np.ndarray, alpha: np.ndarray,
                                       hair_zone: np.ndarray, face_zone: np.ndarray,
                                       hair_color_info: Dict) -> np.ndarray:
        """Aggressively find edge artifacts."""
        
        # Find edge pixels (wider range for semi-transparent)
        edge_pixels = (alpha > self.min_alpha) & (alpha < self.edge_alpha_threshold)
        
        # Focus on hair region edges
        hair_edges = edge_pixels & hair_zone & ~face_zone
        
        # Expand edge region more aggressively
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, 
                                         (self.edge_expand_pixels, self.edge_expand_pixels))
        edge_region = cv2.dilate(hair_edges.astype(np.uint8), kernel, iterations=2) > 0
        edge_region = edge_region & ~face_zone
        
        # Check color in edge region
        dominant_color = hair_color_info['dominant_color']
        color_diff = np.sqrt(np.sum((rgb - dominant_color) ** 2, axis=2))
        
        # Convert to grayscale
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # More aggressive artifact detection
        if hair_color_info['is_light']:
            # For light hair, dark edges are artifacts
            edge_artifacts = edge_region & (
                (gray < self.edge_darkness_threshold) |  # Very dark edges
                ((gray < 100) & (alpha < 180)) |  # Dark semi-transparent
                (color_diff > hair_color_info['color_range'])  # Wrong color
            )
        else:
            # For dark hair, very different color edges are artifacts
            edge_artifacts = edge_region & (
                (color_diff > hair_color_info['color_range']) |
                ((gray > 200) & (alpha < 150))  # Light semi-transparent edges
            )
        
        # Also aggressively remove very low alpha edges
        edge_artifacts = edge_artifacts | (edge_region & (alpha < 40))
        
        # Expand artifact regions slightly
        kernel_small = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        edge_artifacts = cv2.dilate(edge_artifacts.astype(np.uint8), kernel_small) > 0
        edge_artifacts = edge_artifacts & ~face_zone
        
        return edge_artifacts
    
    def _find_internal_artifacts(self, rgb: np.ndarray, alpha: np.ndarray,
                                hair_zone: np.ndarray, face_zone: np.ndarray,
                                hair_color_info: Dict) -> np.ndarray:
        """Find internal artifacts (less aggressive than edges)."""
        
        # Find solid hair region
        solid_hair = (alpha > 180) & hair_zone
        
        # Expand to create internal region
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        internal_region = cv2.morphologyEx(solid_hair.astype(np.uint8), cv2.MORPH_CLOSE, kernel) > 0
        internal_region = internal_region & hair_zone & ~face_zone
        
        # Color analysis
        dominant_color = hair_color_info['dominant_color']
        color_diff = np.sqrt(np.sum((rgb - dominant_color) ** 2, axis=2))
        
        # Find wrong color pixels
        wrong_color = color_diff > hair_color_info['color_range'] * 1.2  # Slightly less aggressive
        
        # Additional check for very dark pixels in light hair
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        if hair_color_info['is_light']:
            very_dark = gray < 60
            wrong_color = wrong_color | very_dark
        
        # Internal artifacts
        internal_artifacts = (
            internal_region &
            wrong_color &
            (alpha >= self.min_alpha) &
            (alpha <= 200)  # Not too solid
        )
        
        # Clean up small spots
        kernel_small = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        internal_artifacts = cv2.morphologyEx(
            internal_artifacts.astype(np.uint8), 
            cv2.MORPH_OPEN, kernel_small
        ) > 0
        
        return internal_artifacts
    
    def _remove_artifacts_aggressive(self, alpha: np.ndarray, all_artifacts: np.ndarray,
                                    edge_artifacts: np.ndarray) -> np.ndarray:
        """Aggressively remove artifacts."""
        
        alpha_cleaned = alpha.copy()
        
        # Complete removal for all artifacts
        alpha_cleaned[all_artifacts] = 0
        
        # Aggressive feathering around artifacts
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        artifact_border = cv2.dilate(all_artifacts.astype(np.uint8), kernel)
        border_only = (artifact_border > 0) & ~all_artifacts
        
        # More aggressive border reduction
        alpha_cleaned[border_only] = (alpha_cleaned[border_only] * 0.5).astype(np.uint8)
        
        # Second layer of feathering
        kernel2 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        second_border = cv2.dilate(artifact_border, kernel2)
        second_border_only = (second_border > 0) & ~artifact_border
        
        alpha_cleaned[second_border_only] = (alpha_cleaned[second_border_only] * 0.8).astype(np.uint8)
        
        return alpha_cleaned
    
    def _smart_gap_filling(self, alpha: np.ndarray, hair_zone: np.ndarray,
                          original_alpha: np.ndarray) -> np.ndarray:
        """Fill small gaps within hair region."""
        
        # Only fill very small gaps
        solid_hair = (original_alpha > 200) & hair_zone
        
        if not np.any(solid_hair):
            return alpha
        
        # Small kernel for conservative filling
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
        hair_closed = cv2.morphologyEx(solid_hair.astype(np.uint8), cv2.MORPH_CLOSE, kernel)
        
        # Very small gaps only
        small_gaps = (hair_closed > 0) & hair_zone & (alpha < 30)
        
        if np.any(small_gaps):
            # Gentle fill
            alpha[small_gaps] = 150
        
        return alpha
    
    def _final_smoothing(self, alpha: np.ndarray) -> np.ndarray:
        """Final edge smoothing."""
        
        # Median filter to remove noise
        alpha_clean = cv2.medianBlur(alpha, 5)
        
        # Bilateral filter for edge preservation
        alpha_smooth = cv2.bilateralFilter(alpha_clean, 7, 75, 75)
        
        # More aggressive edge blur
        edges = cv2.Canny(alpha_smooth, 30, 100)
        kernel = np.ones((5, 5))
        edge_region = cv2.dilate(edges, kernel, iterations=2)
        
        blurred = cv2.GaussianBlur(alpha_smooth, (7, 7), 1.5)
        
        alpha_final = alpha_smooth.copy()
        alpha_final[edge_region > 0] = (
            0.5 * alpha_smooth[edge_region > 0] + 
            0.5 * blurred[edge_region > 0]
        ).astype(np.uint8)
        
        return alpha_final
    
    def _update_colors(self, rgb: np.ndarray, alpha: np.ndarray,
                      artifacts: np.ndarray, hair_color_info: Dict) -> np.ndarray:
        """Update colors in artifact areas."""
        
        rgb_final = rgb.copy()
        
        # Only update where we removed artifacts
        update_mask = artifacts & (alpha == 0)
        
        if np.any(update_mask):
            rgb_final[update_mask] = hair_color_info['dominant_color']
        
        return rgb_final


if __name__ == "__main__":
    import sys
    
    input_path = sys.argv[1] if len(sys.argv) > 1 else "portrait_result.png"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_aggressive_edge_cleaned.png"
    
    try:
        import time
        start = time.time()
        
        image = Image.open(input_path)
        cleaner = PortraitUltraCleanAggressiveEdge()
        result = cleaner.ultra_clean_fast(image)
        result.save(output_path)
        
        elapsed = time.time() - start
        print(f"✅ Aggressive edge cleaning complete in {elapsed:.2f}s! Saved to: {output_path}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()