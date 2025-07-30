#!/usr/bin/env python3
"""
Portrait Edge Cleaner - Remove edge artifacts while preserving main subject
==========================================================================
Specifically designed for already-extracted portraits to clean up edge artifacts
without losing the main subject.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict, Any
from scipy.ndimage import gaussian_filter, binary_erosion, binary_dilation, label
from skimage.morphology import remove_small_objects

logger = logging.getLogger("PORTRAIT-EDGE-CLEANER")

class PortraitEdgeCleaner:
    """
    Clean up edge artifacts in extracted portraits while preserving the main subject.
    Focuses on removing gray/white halos around hair without affecting face or body.
    """
    
    def __init__(self):
        # Edge cleaning parameters
        self.edge_threshold = 0.3  # Threshold for edge detection
        self.halo_color_threshold = 200  # Pixels brighter than this are potential halos
        self.halo_alpha_range = (30, 180)  # Alpha range for potential halo pixels
        self.preserve_main_subject = True
        self.face_protection_strength = 0.9
        
        # Processing parameters
        self.edge_blur_radius = 3
        self.morphology_kernel_size = 5
        self.min_component_size = 100  # Minimum size for connected components
        
    def clean_portrait_edges(self, image: Image.Image, 
                           aggressive: bool = True) -> Image.Image:
        """
        Clean edge artifacts from an extracted portrait.
        
        Args:
            image: RGBA portrait image with edge artifacts
            aggressive: If True, more aggressive cleaning (may remove some hair detail)
            
        Returns:
            Cleaned portrait image
        """
        logger.info("🧹 Starting portrait edge cleaning")
        
        # Convert to numpy
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA image")
            
        rgb = img_array[:, :, :3]
        alpha = img_array[:, :, 3]
        
        # Step 1: Detect main subject to protect
        main_subject_mask = self._detect_main_subject(alpha)
        logger.info(f"Main subject pixels: {np.sum(main_subject_mask)}")
        
        # Step 2: Detect edge artifacts (halos)
        halo_mask = self._detect_halos(rgb, alpha, main_subject_mask)
        logger.info(f"Detected halo pixels: {np.sum(halo_mask)}")
        
        # Step 3: Refine detection based on color and position
        if aggressive:
            halo_mask = self._aggressive_halo_detection(rgb, alpha, halo_mask)
            
        # Step 4: Clean alpha channel
        cleaned_alpha = self._clean_alpha_channel(alpha, halo_mask, main_subject_mask)
        
        # Step 5: Optional edge smoothing
        if not aggressive:
            cleaned_alpha = self._smooth_edges(cleaned_alpha, main_subject_mask)
            
        # Step 6: Color correction for remaining edges
        cleaned_rgb = self._clean_edge_colors(rgb, cleaned_alpha, alpha)
        
        # Combine results
        result = np.dstack((cleaned_rgb, cleaned_alpha))
        
        logger.info("✅ Edge cleaning complete")
        return Image.fromarray(result, 'RGBA')
    
    def _detect_main_subject(self, alpha: np.ndarray) -> np.ndarray:
        """
        Detect the main subject (face and body) to protect from over-cleaning.
        """
        # Find the largest connected component with high alpha
        high_alpha = alpha > 200
        
        # Label connected components
        labeled, num_features = label(high_alpha)
        
        if num_features == 0:
            # Fallback: use center region
            h, w = alpha.shape
            mask = np.zeros_like(alpha, dtype=bool)
            center_y, center_x = h // 2, w // 2
            
            # Create elliptical region for main subject
            y, x = np.ogrid[:h, :w]
            ellipse_mask = ((x - center_x) / (w * 0.3))**2 + ((y - center_y) / (h * 0.4))**2 <= 1
            mask = ellipse_mask & (alpha > 100)
        else:
            # Find largest component
            component_sizes = np.bincount(labeled.ravel())
            component_sizes[0] = 0  # Ignore background
            largest_component = component_sizes.argmax()
            mask = labeled == largest_component
            
        # Dilate to include nearby regions
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
        mask = cv2.dilate(mask.astype(np.uint8), kernel, iterations=2).astype(bool)
        
        return mask
    
    def _detect_halos(self, rgb: np.ndarray, alpha: np.ndarray, 
                     protected_mask: np.ndarray) -> np.ndarray:
        """
        Detect halo artifacts around edges.
        """
        # Convert to grayscale
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Find semi-transparent pixels
        semi_transparent = (alpha > self.halo_alpha_range[0]) & (alpha < self.halo_alpha_range[1])
        
        # Find light-colored pixels
        light_pixels = gray > self.halo_color_threshold
        
        # Combine conditions
        potential_halos = semi_transparent & light_pixels
        
        # Exclude protected regions
        potential_halos = potential_halos & ~protected_mask
        
        # Additional checks for hair region (upper part of image)
        h = alpha.shape[0]
        hair_region = np.zeros_like(alpha, dtype=bool)
        hair_region[:int(h * 0.6), :] = True
        
        # In hair region, be more aggressive
        hair_halos = potential_halos & hair_region
        
        # Detect edge proximity
        edges = cv2.Canny(alpha, 50, 150)
        edge_dist = cv2.distanceTransform(255 - edges, cv2.DIST_L2, 5)
        near_edges = edge_dist < 10
        
        # Final halo mask
        halo_mask = (potential_halos & near_edges) | hair_halos
        
        return halo_mask
    
    def _aggressive_halo_detection(self, rgb: np.ndarray, alpha: np.ndarray,
                                  initial_halo_mask: np.ndarray) -> np.ndarray:
        """
        More aggressive halo detection for stubborn artifacts.
        """
        # Expand initial detection
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        expanded_halos = cv2.dilate(initial_halo_mask.astype(np.uint8), kernel, iterations=1)
        
        # Color-based detection
        # Convert to HSV for better color analysis
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        
        # Low saturation (grayish colors)
        low_saturation = hsv[:, :, 1] < 30
        
        # Semi-transparent regions
        semi_transparent = (alpha > 20) & (alpha < 200)
        
        # Combine all conditions
        aggressive_mask = (expanded_halos | (low_saturation & semi_transparent)) > 0
        
        # Remove small isolated regions
        aggressive_mask = remove_small_objects(aggressive_mask, min_size=self.min_component_size)
        
        return aggressive_mask
    
    def _clean_alpha_channel(self, alpha: np.ndarray, halo_mask: np.ndarray,
                           protected_mask: np.ndarray) -> np.ndarray:
        """
        Clean the alpha channel by removing halos while protecting main subject.
        """
        cleaned_alpha = alpha.copy()
        
        # Strongly reduce alpha in halo regions
        cleaned_alpha[halo_mask] = np.minimum(cleaned_alpha[halo_mask] * 0.1, 30).astype(np.uint8)
        
        # For pixels near halos, apply gradual reduction
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        halo_influence = cv2.dilate(halo_mask.astype(np.uint8), kernel, iterations=1)
        halo_influence = halo_influence & ~halo_mask  # Only the influence zone, not the halos themselves
        halo_influence = halo_influence & ~protected_mask  # Don't affect protected areas
        
        cleaned_alpha[halo_influence > 0] = (cleaned_alpha[halo_influence > 0] * 0.5).astype(np.uint8)
        
        # Ensure main subject remains intact
        cleaned_alpha[protected_mask] = np.maximum(cleaned_alpha[protected_mask], alpha[protected_mask])
        
        return cleaned_alpha
    
    def _smooth_edges(self, alpha: np.ndarray, protected_mask: np.ndarray) -> np.ndarray:
        """
        Apply edge smoothing for a more natural look.
        """
        # Detect edges
        edges = cv2.Canny(alpha, 50, 150)
        
        # Create edge zone for smoothing
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (self.edge_blur_radius, self.edge_blur_radius))
        edge_zone = cv2.dilate(edges, kernel, iterations=1)
        
        # Don't smooth protected areas
        edge_zone = edge_zone & ~protected_mask
        
        # Apply Gaussian smoothing to edge zones
        smoothed = cv2.GaussianBlur(alpha, (5, 5), 1.5)
        
        # Blend smoothed edges with original
        result = alpha.copy()
        result[edge_zone > 0] = smoothed[edge_zone > 0]
        
        return result
    
    def _clean_edge_colors(self, rgb: np.ndarray, new_alpha: np.ndarray,
                          old_alpha: np.ndarray) -> np.ndarray:
        """
        Clean up color contamination in edges.
        """
        # Find pixels where alpha was significantly reduced
        alpha_reduced = (old_alpha - new_alpha) > 50
        
        if not np.any(alpha_reduced):
            return rgb
            
        # For these pixels, estimate cleaner colors
        result = rgb.copy()
        
        # Simple approach: darken edge pixels to reduce white/gray contamination
        for c in range(3):
            result[:, :, c] = np.where(
                alpha_reduced,
                (result[:, :, c] * 0.7).astype(np.uint8),
                result[:, :, c]
            )
            
        return result
    
    def process_with_comparison(self, image: Image.Image, 
                               show_steps: bool = False) -> Tuple[Image.Image, Dict[str, Any]]:
        """
        Process image and return diagnostic information.
        
        Args:
            image: Input RGBA image
            show_steps: Whether to visualize intermediate steps
            
        Returns:
            Tuple of (cleaned_image, diagnostic_info)
        """
        # Get intermediate results
        img_array = np.array(image)
        rgb = img_array[:, :, :3]
        alpha = img_array[:, :, 3]
        
        # Detect components
        main_subject = self._detect_main_subject(alpha)
        halos = self._detect_halos(rgb, alpha, main_subject)
        aggressive_halos = self._aggressive_halo_detection(rgb, alpha, halos)
        
        # Process
        cleaned = self.clean_portrait_edges(image, aggressive=True)
        cleaned_gentle = self.clean_portrait_edges(image, aggressive=False)
        
        # Collect diagnostic info
        diagnostic_info = {
            'main_subject_mask': main_subject,
            'initial_halo_mask': halos,
            'aggressive_halo_mask': aggressive_halos,
            'original_alpha': alpha,
            'cleaned_alpha': np.array(cleaned)[:, :, 3],
            'cleaned_alpha_gentle': np.array(cleaned_gentle)[:, :, 3],
            'pixels_removed': np.sum(aggressive_halos),
            'pixels_protected': np.sum(main_subject)
        }
        
        if show_steps:
            self._visualize_steps(image, diagnostic_info)
            
        return cleaned, diagnostic_info
    
    def _visualize_steps(self, original: Image.Image, info: Dict[str, Any]):
        """Visualize the cleaning process steps."""
        import matplotlib.pyplot as plt
        
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        
        # Original
        axes[0, 0].imshow(original)
        axes[0, 0].set_title("Original")
        axes[0, 0].axis('off')
        
        # Main subject mask
        axes[0, 1].imshow(info['main_subject_mask'], cmap='gray')
        axes[0, 1].set_title("Protected Main Subject")
        axes[0, 1].axis('off')
        
        # Halo detection
        axes[0, 2].imshow(info['aggressive_halo_mask'], cmap='hot')
        axes[0, 2].set_title(f"Detected Halos ({info['pixels_removed']} pixels)")
        axes[0, 2].axis('off')
        
        # Original alpha
        axes[1, 0].imshow(info['original_alpha'], cmap='gray')
        axes[1, 0].set_title("Original Alpha")
        axes[1, 0].axis('off')
        
        # Cleaned alpha
        axes[1, 1].imshow(info['cleaned_alpha'], cmap='gray')
        axes[1, 1].set_title("Cleaned Alpha (Aggressive)")
        axes[1, 1].axis('off')
        
        # Difference
        diff = np.abs(info['original_alpha'].astype(float) - info['cleaned_alpha'].astype(float))
        axes[1, 2].imshow(diff, cmap='hot')
        axes[1, 2].set_title("Changes Made")
        axes[1, 2].axis('off')
        
        plt.tight_layout()
        plt.savefig('edge_cleaning_process.png', dpi=150, bbox_inches='tight')
        plt.show()


def clean_portrait_edges(image_path: str, output_path: Optional[str] = None,
                        aggressive: bool = True, show_steps: bool = False) -> Image.Image:
    """
    Convenience function to clean portrait edges.
    
    Args:
        image_path: Path to RGBA portrait image
        output_path: Optional output path
        aggressive: Use aggressive cleaning
        show_steps: Show visualization of steps
        
    Returns:
        Cleaned portrait
    """
    # Load image
    image = Image.open(image_path)
    
    # Create cleaner
    cleaner = PortraitEdgeCleaner()
    
    if show_steps:
        cleaned, info = cleaner.process_with_comparison(image, show_steps=True)
    else:
        cleaned = cleaner.clean_portrait_edges(image, aggressive=aggressive)
    
    # Save if requested
    if output_path:
        cleaned.save(output_path)
        logger.info(f"Saved cleaned portrait to: {output_path}")
        
    return cleaned


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python portrait_edge_cleaner.py <image_path> [output_path]")
        sys.exit(1)
        
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        # Process with visualization
        result = clean_portrait_edges(
            input_path,
            output_path,
            aggressive=True,
            show_steps=True
        )
        print("✅ Edge cleaning completed successfully!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)