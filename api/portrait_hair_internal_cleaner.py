#!/usr/bin/env python3
"""
Portrait Hair Internal Cleaner - Specialized for removing background inside hair
==============================================================================
Focuses specifically on removing gray/white background artifacts that show through
hair strands, creating a clean cutout suitable for any background.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict, Any
from scipy.ndimage import gaussian_filter, binary_dilation, binary_erosion
from scipy.ndimage import distance_transform_edt
import warnings

# Suppress warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger("HAIR-INTERNAL-CLEAN")

class PortraitHairInternalCleaner:
    """
    Specialized cleaner for removing background artifacts inside hair regions.
    Designed to handle the specific case where background shows through sparse hair.
    """
    
    def __init__(self):
        # Detection parameters
        self.hair_top_ratio = 0.65  # Top 65% of image is potential hair region
        self.gray_threshold_low = 140  # Pixels above this are potential background
        self.gray_threshold_high = 230  # Pixels above this are definitely background
        
        # Cleaning parameters
        self.alpha_reduction_aggressive = 0.0  # Complete removal for definite background
        self.alpha_reduction_moderate = 0.3  # Moderate reduction for uncertain areas
        self.min_alpha_to_process = 30  # Don't process pixels below this alpha
        
        # Edge preservation
        self.edge_feather_radius = 3  # Small feathering for natural edges
        self.preserve_dark_hair = True  # Preserve dark pixels that are likely hair
        
    def clean_hair_internal(self, image: Image.Image, 
                           reference_bg_color: Optional[Tuple[int, int, int]] = None) -> Image.Image:
        """
        Remove internal background artifacts from hair region.
        
        Args:
            image: RGBA portrait image
            reference_bg_color: Optional background color to help detection (default: auto-detect)
            
        Returns:
            Cleaned portrait with internal artifacts removed
        """
        logger.info("🎯 Starting hair internal background removal")
        
        # Convert to numpy
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA image")
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = rgb.shape[:2]
        
        # Step 1: Define hair region
        hair_region_mask = self._define_hair_region(alpha, h, w)
        
        # Step 2: Detect background color if not provided
        if reference_bg_color is None:
            bg_color = self._detect_background_color(rgb, alpha)
        else:
            bg_color = np.array(reference_bg_color)
            
        logger.info(f"Background color detected/provided: {bg_color}")
        
        # Step 3: Find internal background artifacts
        artifacts_mask, confidence_map = self._detect_internal_artifacts(
            rgb, alpha, hair_region_mask, bg_color
        )
        
        # Step 4: Clean artifacts with graduated approach
        alpha_cleaned = self._clean_artifacts_graduated(
            alpha, artifacts_mask, confidence_map, hair_region_mask
        )
        
        # Step 5: Fill gaps if needed
        alpha_filled = self._intelligent_gap_filling(
            alpha_cleaned, hair_region_mask
        )
        
        # Step 6: Smooth edges while preserving hair detail
        alpha_final = self._smooth_edges_preserve_detail(
            alpha_filled, hair_region_mask
        )
        
        # Step 7: Optional color correction for semi-transparent areas
        rgb_corrected = self._correct_edge_colors(
            rgb, alpha_final, hair_region_mask
        )
        
        # Combine results
        result = np.dstack((rgb_corrected, alpha_final))
        
        logger.info("✅ Hair internal cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _define_hair_region(self, alpha: np.ndarray, h: int, w: int) -> np.ndarray:
        """Define the potential hair region based on position and alpha."""
        # Basic hair region - top portion of image
        hair_region = np.zeros((h, w), dtype=bool)
        hair_region[:int(h * self.hair_top_ratio), :] = True
        
        # Refine based on alpha channel
        # Include areas with any foreground presence
        foreground = alpha > self.min_alpha_to_process
        hair_region = hair_region & foreground
        
        # Expand slightly to include edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        hair_region = cv2.dilate(hair_region.astype(np.uint8), kernel, iterations=1) > 0
        
        return hair_region
    
    def _detect_background_color(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Auto-detect background color from image edges."""
        h, w = rgb.shape[:2]
        bg_pixels = []
        
        # Sample from edges where alpha is very low
        edge_size = 30
        threshold = 30
        
        # Top edge
        mask = alpha[:edge_size, :] < threshold
        if np.any(mask):
            bg_pixels.extend(rgb[:edge_size, :][mask])
            
        # Bottom edge
        mask = alpha[-edge_size:, :] < threshold
        if np.any(mask):
            bg_pixels.extend(rgb[-edge_size:, :][mask])
            
        # Left edge
        mask = alpha[:, :edge_size] < threshold
        if np.any(mask):
            bg_pixels.extend(rgb[:, :edge_size][mask])
            
        # Right edge
        mask = alpha[:, -edge_size:] < threshold
        if np.any(mask):
            bg_pixels.extend(rgb[:, -edge_size:][mask])
        
        if bg_pixels:
            # Use median for robustness
            bg_color = np.median(bg_pixels, axis=0).astype(np.uint8)
        else:
            # Default to light gray if no background detected
            bg_color = np.array([200, 200, 200], dtype=np.uint8)
            
        return bg_color
    
    def _detect_internal_artifacts(self, rgb: np.ndarray, alpha: np.ndarray,
                                  hair_region: np.ndarray, bg_color: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detect internal background artifacts within hair region.
        Returns artifact mask and confidence map.
        """
        # Convert to grayscale for analysis
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Calculate color distance to background
        color_dist = np.sqrt(np.sum((rgb - bg_color) ** 2, axis=2))
        
        # Normalize distances
        max_dist = np.sqrt(3 * 255**2)  # Maximum possible distance
        color_similarity = 1.0 - (color_dist / max_dist)
        
        # Create artifact detection criteria
        # 1. Light/gray pixels in hair region
        is_light = gray > self.gray_threshold_low
        is_very_light = gray > self.gray_threshold_high
        
        # 2. Similar to background color
        is_bg_similar = color_similarity > 0.7
        is_very_bg_similar = color_similarity > 0.85
        
        # 3. Low saturation (typical of background bleed)
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        low_saturation = hsv[:, :, 1] < 30
        
        # 4. Semi-transparent (where background shows through)
        is_semi_transparent = (alpha > self.min_alpha_to_process) & (alpha < 200)
        
        # Combine criteria for artifact detection
        definite_artifacts = hair_region & is_very_light & is_very_bg_similar & is_semi_transparent
        probable_artifacts = hair_region & is_light & is_bg_similar & low_saturation & is_semi_transparent
        
        # Create confidence map
        confidence = np.zeros_like(gray, dtype=float)
        confidence[definite_artifacts] = 1.0
        confidence[probable_artifacts & ~definite_artifacts] = 0.7
        
        # If preserving dark hair, reduce confidence for dark pixels
        if self.preserve_dark_hair:
            dark_pixels = gray < 80
            confidence[dark_pixels] *= 0.2
        
        # Final artifact mask
        artifacts = confidence > 0.5
        
        logger.info(f"Detected {np.sum(artifacts)} artifact pixels")
        
        return artifacts, confidence
    
    def _clean_artifacts_graduated(self, alpha: np.ndarray, artifacts: np.ndarray,
                                   confidence: np.ndarray, hair_region: np.ndarray) -> np.ndarray:
        """Apply graduated cleaning based on confidence levels."""
        alpha_cleaned = alpha.copy()
        
        # High confidence artifacts - remove completely
        high_confidence = (confidence > 0.8) & artifacts
        alpha_cleaned[high_confidence] = 0
        
        # Medium confidence - reduce significantly
        medium_confidence = (confidence > 0.6) & (confidence <= 0.8) & artifacts
        alpha_cleaned[medium_confidence] = (alpha_cleaned[medium_confidence] * 
                                           self.alpha_reduction_moderate).astype(np.uint8)
        
        # Low confidence - reduce moderately
        low_confidence = (confidence > 0.4) & (confidence <= 0.6) & artifacts
        alpha_cleaned[low_confidence] = (alpha_cleaned[low_confidence] * 0.5).astype(np.uint8)
        
        # For pixels at the edge of artifacts, apply gradual transition
        artifact_edges = self._find_artifact_edges(artifacts)
        edge_transition = artifact_edges & hair_region & (alpha > 50)
        
        if np.any(edge_transition):
            # Create smooth transition
            dist_from_artifact = distance_transform_edt(~artifacts)
            transition_width = 5
            transition_factor = np.clip(dist_from_artifact / transition_width, 0, 1)
            
            alpha_cleaned[edge_transition] = (alpha_cleaned[edge_transition] * 
                                             transition_factor[edge_transition]).astype(np.uint8)
        
        return alpha_cleaned
    
    def _find_artifact_edges(self, artifacts: np.ndarray) -> np.ndarray:
        """Find edges of artifact regions."""
        kernel = np.ones((3, 3), np.uint8)
        dilated = cv2.dilate(artifacts.astype(np.uint8), kernel, iterations=1)
        edges = dilated - artifacts.astype(np.uint8)
        return edges > 0
    
    def _intelligent_gap_filling(self, alpha: np.ndarray, hair_region: np.ndarray) -> np.ndarray:
        """Fill small gaps within hair region intelligently."""
        alpha_filled = alpha.copy()
        
        # Find gaps (low alpha within hair region)
        gaps = hair_region & (alpha < 50)
        
        # Only fill small gaps, not large transparent areas
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        gaps_closed = cv2.morphologyEx(gaps.astype(np.uint8), cv2.MORPH_CLOSE, kernel)
        
        # Find newly filled areas
        new_fills = (gaps_closed > 0) & gaps
        
        # Check if these areas are surrounded by hair
        hair_density = cv2.boxFilter((alpha > 150).astype(float), -1, (21, 21))
        surrounded_by_hair = hair_density > 0.5
        
        # Only fill if surrounded by hair
        intelligent_fills = new_fills & surrounded_by_hair
        
        if np.any(intelligent_fills):
            # Use inpainting or interpolation
            # For simplicity, use distance-based filling
            dist_to_hair = distance_transform_edt(alpha < 150)
            max_fill_dist = 10
            
            fill_alpha = 255 * np.exp(-dist_to_hair / max_fill_dist)
            fill_alpha = np.clip(fill_alpha, 0, 255)
            
            alpha_filled[intelligent_fills] = np.maximum(
                alpha_filled[intelligent_fills],
                fill_alpha[intelligent_fills].astype(np.uint8)
            )
        
        return alpha_filled
    
    def _smooth_edges_preserve_detail(self, alpha: np.ndarray, hair_region: np.ndarray) -> np.ndarray:
        """Smooth edges while preserving hair strand details."""
        alpha_smooth = alpha.copy()
        
        # Find edges
        edges = cv2.Canny(alpha, 50, 150)
        
        # Separate hair strand edges from outer edges
        # Hair strands typically have high local gradient variation
        gray_alpha = alpha.astype(float) / 255.0
        
        # Local standard deviation
        kernel_size = 5
        local_mean = cv2.boxFilter(gray_alpha, -1, (kernel_size, kernel_size))
        local_sq_mean = cv2.boxFilter(gray_alpha**2, -1, (kernel_size, kernel_size))
        local_std = np.sqrt(np.maximum(local_sq_mean - local_mean**2, 0))
        
        # High local variation indicates hair strands
        hair_strand_edges = edges & (local_std > 0.1) & hair_region
        outer_edges = edges & ~hair_strand_edges
        
        # Apply different smoothing to different edge types
        if np.any(outer_edges):
            # Smooth outer edges more
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, 
                                              (self.edge_feather_radius * 2 + 1,
                                               self.edge_feather_radius * 2 + 1))
            edge_region = cv2.dilate(outer_edges.astype(np.uint8), kernel)
            
            blurred = cv2.GaussianBlur(alpha, (7, 7), 2.0)
            alpha_smooth[edge_region > 0] = (0.3 * alpha[edge_region > 0] + 
                                            0.7 * blurred[edge_region > 0])
        
        if np.any(hair_strand_edges):
            # Minimal smoothing for hair strands
            kernel_small = np.ones((3, 3)) / 9
            hair_edge_region = cv2.dilate(hair_strand_edges.astype(np.uint8), kernel_small)
            
            lightly_smoothed = cv2.filter2D(alpha, -1, kernel_small)
            alpha_smooth[hair_edge_region > 0] = (0.7 * alpha[hair_edge_region > 0] + 
                                                 0.3 * lightly_smoothed[hair_edge_region > 0])
        
        return alpha_smooth
    
    def _correct_edge_colors(self, rgb: np.ndarray, alpha: np.ndarray, 
                            hair_region: np.ndarray) -> np.ndarray:
        """Correct colors at semi-transparent edges."""
        rgb_corrected = rgb.copy()
        
        # Focus on semi-transparent edges
        edge_mask = hair_region & (alpha > 50) & (alpha < 200)
        
        if not np.any(edge_mask):
            return rgb_corrected
        
        # Sample good hair color from opaque regions
        opaque_hair = hair_region & (alpha > 240)
        
        if np.any(opaque_hair):
            # Get dominant hair color
            hair_pixels = rgb[opaque_hair]
            
            # Use k-means to find dominant color (simplified)
            if len(hair_pixels) > 100:
                # Simple median for efficiency
                dominant_color = np.median(hair_pixels, axis=0).astype(np.uint8)
                
                # Apply color correction to edge pixels
                for c in range(3):
                    # Blend based on alpha
                    alpha_norm = alpha[edge_mask] / 255.0
                    rgb_corrected[edge_mask, c] = (
                        rgb[edge_mask, c] * alpha_norm + 
                        dominant_color[c] * (1 - alpha_norm)
                    ).astype(np.uint8)
        
        return rgb_corrected


def process_portrait_internal_cleaning(image_path: str, 
                                     output_path: Optional[str] = None,
                                     reference_bg: Optional[Tuple[int, int, int]] = None) -> Image.Image:
    """
    Process portrait with internal hair cleaning.
    
    Args:
        image_path: Path to RGBA portrait
        output_path: Optional output path
        reference_bg: Optional background color (R, G, B)
        
    Returns:
        Cleaned portrait
    """
    # Load image
    image = Image.open(image_path)
    if image.mode != 'RGBA':
        raise ValueError("Input must be RGBA image")
    
    # Create cleaner
    cleaner = PortraitHairInternalCleaner()
    
    # Process
    result = cleaner.clean_hair_internal(image, reference_bg)
    
    # Save if requested
    if output_path:
        result.save(output_path)
        logger.info(f"Saved cleaned portrait to: {output_path}")
    
    return result


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python portrait_hair_internal_cleaner.py <image_path> [output_path]")
        print("Example: python portrait_hair_internal_cleaner.py portrait.png portrait_cleaned.png")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else "portrait_internal_cleaned.png"
    
    try:
        # Process with auto-detected background
        result = process_portrait_internal_cleaning(input_path, output_path)
        
        # Show results
        import matplotlib.pyplot as plt
        original = Image.open(input_path)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
        ax1.imshow(original)
        ax1.set_title("Original")
        ax1.axis('off')
        
        ax2.imshow(result)
        ax2.set_title("Internal Cleaned")
        ax2.axis('off')
        
        plt.tight_layout()
        plt.savefig("hair_internal_cleaning_comparison.png", dpi=150, bbox_inches='tight')
        plt.show()
        
        print("✅ Hair internal cleaning complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)