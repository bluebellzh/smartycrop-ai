#!/usr/bin/env python3
"""
Portrait Ultra Clean Fixed - Properly working version
====================================================
This version correctly identifies and removes gray background artifacts
inside hair regions while preserving face and actual hair.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional
from scipy.ndimage import gaussian_filter, binary_dilation, distance_transform_edt
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger("ULTRA-CLEAN-FIXED")

class PortraitUltraCleanFixed:
    """
    Fixed ultra clean that properly removes internal gray artifacts.
    """
    
    def __init__(self):
        # Parameters tuned for removing gray background in hair
        self.hair_top_ratio = 0.45  # Top 45% is potential hair region
        self.face_safety_ratio = 0.25  # Bottom 75% is protected (face area)
        
        # Gray detection parameters
        self.gray_threshold_low = 120   # Light gray threshold
        self.gray_threshold_high = 180  # Very light gray threshold
        self.saturation_threshold = 30  # Low saturation for gray detection
        
        # Alpha thresholds
        self.min_alpha = 50    # Minimum alpha to consider
        self.max_alpha = 200   # Maximum alpha for artifacts (not solid)
        
    def ultra_clean_fast(self, image: Image.Image) -> Image.Image:
        """Apply ultra cleaning to remove gray artifacts in hair."""
        
        logger.info("⚡ Starting FIXED ultra hair cleaning")
        
        # Convert to arrays
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = rgb.shape[:2]
        
        # Step 1: Define safe zones (face area) and hair area
        hair_zone, face_zone = self._define_zones(h, w)
        
        # Step 2: Find actual hair pixels (high alpha in hair zone)
        hair_pixels = self._find_hair_pixels(alpha, hair_zone)
        
        # Step 3: Detect gray artifacts specifically in hair area
        gray_artifacts = self._detect_gray_artifacts(rgb, alpha, hair_pixels, face_zone)
        
        # Step 4: Remove artifacts
        alpha_cleaned = self._remove_artifacts(alpha, gray_artifacts)
        
        # Step 5: Fill gaps in hair region
        alpha_filled = self._smart_gap_filling(alpha_cleaned, hair_pixels)
        
        # Step 6: Smooth edges
        alpha_final = self._smooth_edges(alpha_filled)
        
        # Step 7: Update colors for cleaned areas
        rgb_final = self._update_colors(rgb, alpha, alpha_final, gray_artifacts)
        
        # Combine
        result = np.dstack((rgb_final, alpha_final))
        
        logger.info("✅ Fixed ultra cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _define_zones(self, h: int, w: int) -> Tuple[np.ndarray, np.ndarray]:
        """Define hair zone and face protection zone."""
        
        # Hair zone - top portion of image
        hair_zone = np.zeros((h, w), dtype=bool)
        hair_zone[:int(h * self.hair_top_ratio), :] = True
        
        # Face zone - bottom portion (protected)
        face_zone = np.zeros((h, w), dtype=bool)
        face_zone[int(h * self.face_safety_ratio):, :] = True
        
        return hair_zone, face_zone
    
    def _find_hair_pixels(self, alpha: np.ndarray, hair_zone: np.ndarray) -> np.ndarray:
        """Find actual hair pixels based on alpha in hair zone."""
        
        # Hair pixels have significant alpha in the hair zone
        hair_pixels = hair_zone & (alpha > 100)
        
        # Expand to include nearby areas (hair boundary)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        hair_expanded = cv2.dilate(hair_pixels.astype(np.uint8), kernel, iterations=1)
        
        # But still limit to hair zone
        hair_region = (hair_expanded > 0) & hair_zone
        
        return hair_region
    
    def _detect_gray_artifacts(self, rgb: np.ndarray, alpha: np.ndarray,
                              hair_region: np.ndarray, face_zone: np.ndarray) -> np.ndarray:
        """Detect gray background artifacts in hair region."""
        
        # Convert to grayscale
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Calculate color properties
        r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        
        # Measure "grayness" - how similar R, G, B channels are
        max_rgb = np.maximum(np.maximum(r, g), b)
        min_rgb = np.minimum(np.minimum(r, g), b)
        color_range = max_rgb - min_rgb
        
        # Gray pixels have low color range
        is_grayish = color_range < self.saturation_threshold
        
        # Detect artifacts:
        # 1. In hair region (not face)
        # 2. Light gray color
        # 3. Low color saturation (grayish)
        # 4. Semi-transparent (not solid)
        gray_artifacts = (
            hair_region &                                    # In hair region
            ~face_zone &                                     # Not in face area
            (gray > self.gray_threshold_low) &              # Light colored
            is_grayish &                                     # Gray/desaturated
            (alpha >= self.min_alpha) &                      # Has some alpha
            (alpha <= self.max_alpha)                        # Not solid
        )
        
        # Additional check: very light pixels are definitely artifacts
        very_light = (gray > self.gray_threshold_high) & hair_region & ~face_zone
        gray_artifacts = gray_artifacts | very_light
        
        # Remove small isolated spots (likely not artifacts)
        kernel_small = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        gray_artifacts = cv2.morphologyEx(gray_artifacts.astype(np.uint8), 
                                         cv2.MORPH_OPEN, kernel_small) > 0
        
        logger.info(f"Detected {np.sum(gray_artifacts):,} gray artifact pixels")
        
        return gray_artifacts
    
    def _remove_artifacts(self, alpha: np.ndarray, artifacts: np.ndarray) -> np.ndarray:
        """Remove detected artifacts."""
        
        alpha_cleaned = alpha.copy()
        
        # Set artifact pixels to transparent
        alpha_cleaned[artifacts] = 0
        
        # Feather edges around artifacts
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        artifact_border = cv2.dilate(artifacts.astype(np.uint8), kernel, iterations=1)
        border_only = (artifact_border > 0) & ~artifacts
        
        # Reduce alpha at borders for smooth transition
        alpha_cleaned[border_only] = (alpha_cleaned[border_only] * 0.7).astype(np.uint8)
        
        return alpha_cleaned
    
    def _smart_gap_filling(self, alpha: np.ndarray, hair_region: np.ndarray) -> np.ndarray:
        """Fill gaps in hair region intelligently."""
        
        # Find solid hair areas
        solid_hair = (alpha > 200) & hair_region
        
        if not np.any(solid_hair):
            return alpha
        
        # Use morphological closing to identify gap regions
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
        hair_closed = cv2.morphologyEx(solid_hair.astype(np.uint8), 
                                      cv2.MORPH_CLOSE, kernel, iterations=1)
        
        # Gaps are areas within closed region but with low alpha
        gaps = (hair_closed > 0) & hair_region & (alpha < 100)
        
        # Use distance transform for smooth filling
        if np.any(gaps):
            dist = distance_transform_edt(hair_closed)
            max_dist = 15  # Maximum distance to fill
            
            # Create smooth alpha values based on distance
            fill_alpha = 255 * np.exp(-dist / max_dist)
            fill_alpha = np.clip(fill_alpha, 0, 255).astype(np.uint8)
            
            # Only fill actual gaps
            alpha[gaps] = np.maximum(alpha[gaps], fill_alpha[gaps] * 0.8).astype(np.uint8)
        
        return alpha
    
    def _smooth_edges(self, alpha: np.ndarray) -> np.ndarray:
        """Smooth edges for natural appearance."""
        
        # Apply bilateral filter for edge-preserving smoothing
        alpha_smooth = cv2.bilateralFilter(alpha, 5, 50, 50)
        
        # Find edges
        edges = cv2.Canny(alpha_smooth, 50, 150)
        
        # Create edge region
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        edge_region = cv2.dilate(edges, kernel, iterations=1)
        
        # Apply gaussian blur to edges only
        blurred = cv2.GaussianBlur(alpha_smooth, (5, 5), 1.0)
        
        # Blend at edges
        alpha_final = alpha_smooth.copy()
        edge_mask = edge_region > 0
        alpha_final[edge_mask] = (
            0.5 * alpha_smooth[edge_mask] + 
            0.5 * blurred[edge_mask]
        ).astype(np.uint8)
        
        return alpha_final
    
    def _update_colors(self, rgb: np.ndarray, old_alpha: np.ndarray,
                      new_alpha: np.ndarray, artifacts: np.ndarray) -> np.ndarray:
        """Update RGB values for cleaned areas."""
        
        rgb_final = rgb.copy()
        
        # Find areas that need color update
        needs_update = artifacts | ((old_alpha > 0) & (new_alpha > old_alpha))
        
        if not np.any(needs_update):
            return rgb_final
        
        # Sample good hair color from high-alpha areas
        good_hair = (old_alpha > 230) & (new_alpha > 230)
        
        if np.any(good_hair):
            # Get median hair color
            hair_pixels = rgb[good_hair]
            if len(hair_pixels) > 100:
                # Sample subset for speed
                idx = np.random.choice(len(hair_pixels), 100, replace=False)
                hair_pixels = hair_pixels[idx]
            
            hair_color = np.median(hair_pixels, axis=0).astype(np.uint8)
            
            # Update colors in artifact areas
            rgb_final[artifacts] = hair_color
        
        return rgb_final


def test_fixed_cleaning():
    """Test the fixed cleaning with visualization"""
    import matplotlib.pyplot as plt
    
    # Load image
    image = Image.open("portrait_result.png")
    
    # Create cleaner
    cleaner = PortraitUltraCleanFixed()
    
    # Get intermediate results for visualization
    img_array = np.array(image)
    rgb = img_array[:, :, :3]
    alpha = img_array[:, :, 3]
    h, w = rgb.shape[:2]
    
    # Get zones
    hair_zone, face_zone = cleaner._define_zones(h, w)
    hair_pixels = cleaner._find_hair_pixels(alpha, hair_zone)
    gray_artifacts = cleaner._detect_gray_artifacts(rgb, alpha, hair_pixels, face_zone)
    
    # Process
    result = cleaner.ultra_clean_fast(image)
    
    # Visualize
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    axes[0, 0].imshow(image)
    axes[0, 0].set_title("Original")
    axes[0, 0].axis('off')
    
    axes[0, 1].imshow(hair_zone, cmap='hot')
    axes[0, 1].set_title(f"Hair Zone\n({np.sum(hair_zone):,} pixels)")
    axes[0, 1].axis('off')
    
    axes[0, 2].imshow(face_zone, cmap='hot')
    axes[0, 2].set_title(f"Face Protection Zone\n({np.sum(face_zone):,} pixels)")
    axes[0, 2].axis('off')
    
    axes[1, 0].imshow(hair_pixels, cmap='hot')
    axes[1, 0].set_title(f"Hair Region\n({np.sum(hair_pixels):,} pixels)")
    axes[1, 0].axis('off')
    
    axes[1, 1].imshow(gray_artifacts, cmap='hot')
    axes[1, 1].set_title(f"Detected Gray Artifacts\n({np.sum(gray_artifacts):,} pixels)")
    axes[1, 1].axis('off')
    
    axes[1, 2].imshow(result)
    axes[1, 2].set_title("Cleaned Result")
    axes[1, 2].axis('off')
    
    plt.suptitle("Fixed Ultra Clean Process", fontsize=16)
    plt.tight_layout()
    plt.savefig("fixed_cleaning_process.png", dpi=150, bbox_inches='tight')
    plt.show()
    
    # Save result
    result.save("portrait_fixed_cleaned.png")
    print("✅ Saved cleaned result to: portrait_fixed_cleaned.png")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_fixed_cleaning()
    else:
        # Normal usage
        input_path = sys.argv[1] if len(sys.argv) > 1 else "portrait_result.png"
        output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_fixed_cleaned.png"
        
        try:
            image = Image.open(input_path)
            cleaner = PortraitUltraCleanFixed()
            result = cleaner.ultra_clean_fast(image)
            result.save(output_path)
            print(f"✅ Fixed ultra cleaning complete! Saved to: {output_path}")
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()