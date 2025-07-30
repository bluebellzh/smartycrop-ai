#!/usr/bin/env python3
"""
Portrait Ultra Clean Correct - Properly handles gray/white hair
=============================================================
This version correctly identifies hair color first, then removes
pixels that don't match the hair color (background bleed-through).
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict
from scipy.ndimage import gaussian_filter, binary_dilation, distance_transform_edt
from sklearn.cluster import KMeans
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger("ULTRA-CLEAN-CORRECT")

class PortraitUltraCleanCorrect:
    """
    Correctly handles gray/white hair by identifying hair color first.
    """
    
    def __init__(self):
        # Hair region parameters
        self.hair_top_ratio = 0.5  # Top 50% is potential hair region
        self.face_safety_ratio = 0.3  # Bottom 70% is protected
        
        # Hair identification parameters
        self.high_alpha_threshold = 200  # High alpha for sampling hair color
        self.color_tolerance = 40  # Tolerance for hair color matching
        
        # Background detection
        self.min_alpha = 50    # Minimum alpha to process
        self.max_alpha = 200   # Maximum alpha for artifacts
        
    def ultra_clean_fast(self, image: Image.Image) -> Image.Image:
        """Apply correct ultra cleaning for gray/white hair."""
        
        logger.info("⚡ Starting CORRECT ultra hair cleaning")
        
        # Convert to arrays
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = rgb.shape[:2]
        
        # Step 1: Define zones
        hair_zone, face_zone = self._define_zones(h, w)
        
        # Step 2: Identify hair color from high-alpha regions
        hair_color_info = self._identify_hair_color(rgb, alpha, hair_zone)
        logger.info(f"Identified hair color: {hair_color_info['dominant_color']}")
        
        # Step 3: Find pixels that don't match hair color (background bleed)
        background_artifacts = self._find_non_hair_pixels(
            rgb, alpha, hair_zone, face_zone, hair_color_info
        )
        
        # Step 4: Remove artifacts
        alpha_cleaned = self._remove_artifacts(alpha, background_artifacts)
        
        # Step 5: Fill gaps
        alpha_filled = self._smart_gap_filling(alpha_cleaned, hair_zone, alpha)
        
        # Step 6: Smooth edges
        alpha_final = self._smooth_edges(alpha_filled)
        
        # Step 7: Update colors
        rgb_final = self._update_colors(rgb, alpha_final, background_artifacts, hair_color_info)
        
        # Combine
        result = np.dstack((rgb_final, alpha_final))
        
        logger.info("✅ Correct ultra cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _define_zones(self, h: int, w: int) -> Tuple[np.ndarray, np.ndarray]:
        """Define hair zone and face protection zone."""
        
        # Hair zone - top portion
        hair_zone = np.zeros((h, w), dtype=bool)
        hair_zone[:int(h * self.hair_top_ratio), :] = True
        
        # Face zone - bottom portion (protected)
        face_zone = np.zeros((h, w), dtype=bool)
        face_zone[int(h * self.face_safety_ratio):, :] = True
        
        return hair_zone, face_zone
    
    def _identify_hair_color(self, rgb: np.ndarray, alpha: np.ndarray, 
                            hair_zone: np.ndarray) -> Dict:
        """Identify the actual hair color from high-alpha regions."""
        
        # Sample pixels with high alpha in hair zone (solid hair)
        solid_hair_mask = hair_zone & (alpha > self.high_alpha_threshold)
        
        if not np.any(solid_hair_mask):
            # Fallback - use any high alpha pixels
            solid_hair_mask = alpha > self.high_alpha_threshold
        
        # Get hair pixels
        hair_pixels = rgb[solid_hair_mask]
        
        if len(hair_pixels) == 0:
            # Default to gray if no pixels found
            return {
                'dominant_color': np.array([180, 180, 180]),
                'color_range': 30,
                'is_light': True
            }
        
        # Use clustering to find dominant hair color(s)
        # Most hair has 1-2 dominant colors
        n_colors = min(2, len(hair_pixels))
        if len(hair_pixels) > 1000:
            # Sample for speed
            sample_idx = np.random.choice(len(hair_pixels), 1000, replace=False)
            hair_pixels_sample = hair_pixels[sample_idx]
        else:
            hair_pixels_sample = hair_pixels
        
        # Find dominant color
        if n_colors > 1:
            kmeans = KMeans(n_clusters=n_colors, n_init=10, random_state=42)
            kmeans.fit(hair_pixels_sample)
            colors = kmeans.cluster_centers_
            
            # Get the most common color
            labels = kmeans.labels_
            counts = np.bincount(labels)
            dominant_idx = np.argmax(counts)
            dominant_color = colors[dominant_idx]
        else:
            dominant_color = np.mean(hair_pixels_sample, axis=0)
        
        # Calculate color statistics
        gray_value = np.mean(dominant_color)
        is_light = gray_value > 150  # Light hair (gray/white)
        
        # Calculate color range (how much variation in the hair)
        color_std = np.std(hair_pixels_sample, axis=0)
        color_range = np.mean(color_std) + self.color_tolerance
        
        return {
            'dominant_color': dominant_color.astype(np.uint8),
            'color_range': color_range,
            'is_light': is_light,
            'all_colors': colors if n_colors > 1 else [dominant_color]
        }
    
    def _find_non_hair_pixels(self, rgb: np.ndarray, alpha: np.ndarray,
                             hair_zone: np.ndarray, face_zone: np.ndarray,
                             hair_color_info: Dict) -> np.ndarray:
        """Find pixels that don't match the hair color (background bleed)."""
        
        dominant_color = hair_color_info['dominant_color']
        color_range = hair_color_info['color_range']
        
        # Calculate color distance from hair color
        color_diff = np.sqrt(np.sum((rgb - dominant_color) ** 2, axis=2))
        
        # Pixels that are too different from hair color
        not_hair_color = color_diff > color_range
        
        # Additional check for very dark pixels (likely background)
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        if hair_color_info['is_light']:
            # For light hair, dark pixels are background
            is_dark = gray < 80  # Dark threshold
            not_hair_color = not_hair_color | is_dark
        else:
            # For dark hair, very light or very dark pixels might be background
            is_extreme = (gray < 30) | (gray > 230)
            not_hair_color = not_hair_color | is_extreme
        
        # Find artifacts: non-hair color in hair region with semi-transparency
        background_artifacts = (
            hair_zone &                                  # In hair region
            ~face_zone &                                 # Not in face
            not_hair_color &                             # Wrong color
            (alpha >= self.min_alpha) &                  # Has some alpha
            (alpha <= self.max_alpha)                    # Not solid
        )
        
        # Clean up small isolated spots
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        background_artifacts = cv2.morphologyEx(
            background_artifacts.astype(np.uint8), 
            cv2.MORPH_OPEN, kernel
        ) > 0
        
        logger.info(f"Found {np.sum(background_artifacts):,} background artifact pixels")
        
        return background_artifacts
    
    def _remove_artifacts(self, alpha: np.ndarray, artifacts: np.ndarray) -> np.ndarray:
        """Remove detected artifacts."""
        
        alpha_cleaned = alpha.copy()
        
        # Make artifacts transparent
        alpha_cleaned[artifacts] = 0
        
        # Feather edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        artifact_border = cv2.dilate(artifacts.astype(np.uint8), kernel)
        border_only = (artifact_border > 0) & ~artifacts
        
        # Reduce alpha at borders
        alpha_cleaned[border_only] = (alpha_cleaned[border_only] * 0.5).astype(np.uint8)
        
        return alpha_cleaned
    
    def _smart_gap_filling(self, alpha: np.ndarray, hair_zone: np.ndarray,
                          original_alpha: np.ndarray) -> np.ndarray:
        """Fill gaps intelligently."""
        
        # Find solid hair areas
        solid_hair = (original_alpha > 200) & hair_zone
        
        if not np.any(solid_hair):
            return alpha
        
        # Morphological closing to identify gaps
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        hair_closed = cv2.morphologyEx(
            solid_hair.astype(np.uint8), 
            cv2.MORPH_CLOSE, kernel
        )
        
        # Small gaps within hair region
        gaps = (hair_closed > 0) & hair_zone & (alpha < 50)
        
        if np.any(gaps):
            # Use distance transform for smooth filling
            dist = distance_transform_edt(hair_closed)
            max_dist = 10
            
            # Gradual fill based on distance
            fill_alpha = 200 * np.exp(-dist / max_dist)
            fill_alpha = np.clip(fill_alpha, 0, 255).astype(np.uint8)
            
            alpha[gaps] = np.maximum(alpha[gaps], fill_alpha[gaps] * 0.7).astype(np.uint8)
        
        return alpha
    
    def _smooth_edges(self, alpha: np.ndarray) -> np.ndarray:
        """Smooth edges."""
        
        # Bilateral filter for edge-preserving smoothing
        alpha_smooth = cv2.bilateralFilter(alpha, 5, 50, 50)
        
        # Find edges
        edges = cv2.Canny(alpha_smooth, 50, 150)
        kernel = np.ones((3, 3))
        edge_region = cv2.dilate(edges, kernel)
        
        # Gaussian blur on edges
        blurred = cv2.GaussianBlur(alpha_smooth, (5, 5), 1.0)
        
        # Blend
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
        
        if np.any(artifacts):
            # Use the identified hair color
            hair_color = hair_color_info['dominant_color']
            rgb_final[artifacts] = hair_color
        
        return rgb_final


def test_correct_cleaning():
    """Test with visualization"""
    import matplotlib.pyplot as plt
    
    # Load image
    image = Image.open("portrait_result.png")
    
    # Create cleaner
    cleaner = PortraitUltraCleanCorrect()
    
    # Get intermediate results
    img_array = np.array(image)
    rgb = img_array[:, :, :3]
    alpha = img_array[:, :, 3]
    h, w = rgb.shape[:2]
    
    # Process
    hair_zone, face_zone = cleaner._define_zones(h, w)
    hair_color_info = cleaner._identify_hair_color(rgb, alpha, hair_zone)
    artifacts = cleaner._find_non_hair_pixels(rgb, alpha, hair_zone, face_zone, hair_color_info)
    
    result = cleaner.ultra_clean_fast(image)
    
    # Visualize
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    axes[0, 0].imshow(image)
    axes[0, 0].set_title("Original")
    axes[0, 0].axis('off')
    
    # Show hair color
    color_patch = np.ones((100, 100, 3), dtype=np.uint8) * hair_color_info['dominant_color']
    axes[0, 1].imshow(color_patch)
    axes[0, 1].set_title(f"Detected Hair Color\nRGB: {hair_color_info['dominant_color']}")
    axes[0, 1].axis('off')
    
    axes[0, 2].imshow(hair_zone, cmap='hot')
    axes[0, 2].set_title("Hair Zone")
    axes[0, 2].axis('off')
    
    # Show what's being detected
    axes[1, 0].imshow(artifacts, cmap='hot')
    axes[1, 0].set_title(f"Non-Hair Color Pixels\n({np.sum(artifacts):,} pixels)")
    axes[1, 0].axis('off')
    
    axes[1, 1].imshow(result)
    axes[1, 1].set_title("Cleaned Result")
    axes[1, 1].axis('off')
    
    # Show difference
    diff = np.array(result)[:,:,3] != alpha
    axes[1, 2].imshow(diff, cmap='hot')
    axes[1, 2].set_title("Changed Pixels")
    axes[1, 2].axis('off')
    
    plt.suptitle("Correct Hair Cleaning (White Hair)", fontsize=16)
    plt.tight_layout()
    plt.savefig("correct_cleaning_process.png", dpi=150, bbox_inches='tight')
    plt.show()
    
    # Save result
    result.save("portrait_correct_cleaned.png")
    print("✅ Saved corrected result to: portrait_correct_cleaned.png")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_correct_cleaning()
    else:
        input_path = sys.argv[1] if len(sys.argv) > 1 else "portrait_result.png"
        output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_correct_cleaned.png"
        
        try:
            image = Image.open(input_path)
            cleaner = PortraitUltraCleanCorrect()
            result = cleaner.ultra_clean_fast(image)
            result.save(output_path)
            print(f"✅ Correct cleaning complete! Saved to: {output_path}")
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()