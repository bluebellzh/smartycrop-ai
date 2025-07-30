#!/usr/bin/env python3
"""
Hair Edge Refiner - Remove background color artifacts from hair
==============================================================
Focuses on cleaning up hair edges without aggressive matting.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional
from scipy.ndimage import gaussian_filter, uniform_filter

logger = logging.getLogger("HAIR-REFINER")

class HairEdgeRefiner:
    """
    Refine hair edges by removing background color contamination
    and increasing contrast for better separation.
    """
    
    def __init__(self):
        self.contrast_boost = 2.0  # Increased hair contrast enhancement
        self.edge_cleanup_radius = 5  # Larger radius for edge cleanup
        self.artifact_threshold = 30  # Lower threshold for more aggressive removal
        
    def refine_hair_edges(self, image: Image.Image, 
                         background_color: Optional[Tuple[int, int, int]] = None) -> Image.Image:
        """
        Refine hair edges by removing background artifacts and enhancing contrast.
        
        Args:
            image: RGBA image from basic extraction
            background_color: Optional background color to remove (auto-detected if None)
            
        Returns:
            Enhanced image with clean hair edges
        """
        logger.info("🎨 Starting hair edge refinement")
        
        # Convert to numpy
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            logger.error("Image must have alpha channel")
            return image
            
        rgb = img_array[:, :, :3]
        alpha = img_array[:, :, 3]
        
        # Step 1: Detect background color if not provided
        if background_color is None:
            background_color = self._detect_background_color(rgb, alpha)
            logger.info(f"Detected background color: {background_color}")
        
        # Step 2: Detect hair regions
        hair_mask = self._detect_hair_regions(rgb, alpha)
        
        # Step 3: Increase contrast in hair regions
        rgb_enhanced = self._enhance_hair_contrast(rgb, hair_mask)
        
        # Step 4: Remove background color from edges
        alpha_refined = self._remove_background_artifacts(
            rgb_enhanced, alpha, background_color, hair_mask
        )
        
        # Step 5: Clean up edge pixels
        rgb_cleaned = self._clean_edge_colors(
            rgb_enhanced, alpha_refined, background_color
        )
        
        # Step 6: Final edge smoothing
        alpha_final = self._smooth_hair_edges(alpha_refined, hair_mask)
        
        # Combine results
        result = np.dstack((rgb_cleaned, alpha_final))
        
        logger.info("✅ Hair refinement complete")
        return Image.fromarray(result, 'RGBA')
    
    def _detect_background_color(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Auto-detect background color from image corners"""
        h, w = rgb.shape[:2]
        
        # Sample from corners where alpha is low
        corner_size = 50
        corners = []
        
        # Define corner regions
        regions = [
            (0, corner_size, 0, corner_size),  # Top-left
            (0, corner_size, w-corner_size, w),  # Top-right
            (h-corner_size, h, 0, corner_size),  # Bottom-left
            (h-corner_size, h, w-corner_size, w)  # Bottom-right
        ]
        
        for y1, y2, x1, x2 in regions:
            corner_alpha = alpha[y1:y2, x1:x2]
            # Only sample pixels with low alpha (background)
            bg_mask = corner_alpha < 50
            if np.any(bg_mask):
                corner_rgb = rgb[y1:y2, x1:x2][bg_mask]
                corners.extend(corner_rgb)
        
        if corners:
            corners = np.array(corners)
            # Use median for robustness
            bg_color = np.median(corners, axis=0).astype(np.uint8)
        else:
            # Default to white if no background found
            bg_color = np.array([255, 255, 255], dtype=np.uint8)
            
        return bg_color
    
    def _detect_hair_regions(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Detect hair regions using texture and position"""
        
        # Convert to grayscale
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Hair is typically in the upper portion of the image
        h, w = gray.shape
        hair_region = np.zeros_like(gray, dtype=bool)
        
        # Expand to top 50% and sides for better coverage
        hair_region[:int(h * 0.5), :] = True
        
        # Also include sides in upper region (for hair that extends to sides)
        hair_region[:int(h * 0.4), :int(w * 0.15)] = True  # Left side
        hair_region[:int(h * 0.4), int(w * 0.85):] = True  # Right side
        
        # Detect high-frequency texture (hair characteristic)
        # Use Laplacian for texture detection
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        texture = np.abs(laplacian)
        
        # Normalize texture
        texture = (texture - texture.min()) / (texture.max() - texture.min() + 1e-6)
        
        # Hair has high texture and is in the foreground
        hair_mask = (texture > 0.2) & (alpha > 50) & hair_region
        
        # Connect hair regions
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        hair_mask = cv2.morphologyEx(hair_mask.astype(np.uint8), cv2.MORPH_CLOSE, kernel)
        
        # Dilate to include edges
        hair_mask = cv2.dilate(hair_mask, kernel, iterations=2)
        
        return hair_mask.astype(bool)
    
    def _enhance_hair_contrast(self, rgb: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """Increase contrast in hair regions for better separation"""
        
        rgb_enhanced = rgb.copy().astype(float)
        
        # Convert to LAB for better contrast enhancement
        lab = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(float)
        
        # Enhance L channel in hair regions
        l_channel = lab[:, :, 0]
        
        # Calculate local mean
        local_mean = uniform_filter(l_channel, size=15)
        
        # Increase contrast around local mean
        enhanced_l = np.where(
            hair_mask,
            local_mean + (l_channel - local_mean) * self.contrast_boost,
            l_channel
        )
        
        # Clip values
        lab[:, :, 0] = np.clip(enhanced_l, 0, 255)
        
        # Convert back to RGB
        rgb_enhanced = cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2RGB)
        
        # Blend with original based on mask
        result = rgb.copy()
        result[hair_mask] = rgb_enhanced[hair_mask]
        
        return result
    
    def _remove_background_artifacts(self, rgb: np.ndarray, alpha: np.ndarray, 
                                   bg_color: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """Remove background color from semi-transparent pixels"""
        
        alpha_refined = alpha.copy()
        
        # Expand edge detection to catch more artifacts
        edge_mask = (alpha > 10) & (alpha < 240)
        
        # Calculate color similarity to background
        color_diff = np.sqrt(np.sum((rgb.astype(float) - bg_color.astype(float))**2, axis=2))
        
        # More aggressive threshold for background similarity
        bg_similar = color_diff < self.artifact_threshold
        
        # Detect whitish/grayish artifacts in hair region
        # These often appear as halos around dark hair
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Check for light pixels that are likely artifacts
        # In hair regions, very light pixels are usually background bleed
        light_artifacts = gray > 200  # Lower threshold
        
        # Remove background artifacts in hair edges
        remove_mask = edge_mask & (bg_similar | light_artifacts) & hair_mask
        
        # Aggressively reduce these pixels
        alpha_refined[remove_mask] = alpha_refined[remove_mask] * 0.1
        
        # For pixels that are somewhat similar to background
        moderate_similar = (color_diff < self.artifact_threshold * 2) & edge_mask & hair_mask
        alpha_refined[moderate_similar] = alpha_refined[moderate_similar] * 0.5
        
        # Clean up isolated semi-transparent pixels in hair
        # These are often artifacts
        kernel = np.ones((3, 3), np.uint8)
        alpha_binary = (alpha > 128).astype(np.uint8)
        
        # Find small disconnected components
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(alpha_binary, connectivity=8)
        
        # Remove small components in hair region
        min_size = 50
        for i in range(1, num_labels):
            if stats[i, cv2.CC_STAT_AREA] < min_size:
                component_mask = (labels == i) & hair_mask
                alpha_refined[component_mask] = 0
        
        return alpha_refined
    
    def _clean_edge_colors(self, rgb: np.ndarray, alpha: np.ndarray, 
                          bg_color: np.ndarray) -> np.ndarray:
        """Clean edge pixel colors by removing background contamination"""
        
        rgb_cleaned = rgb.copy()
        
        # Find edge pixels
        edge_mask = (alpha > 30) & (alpha < 220)
        
        if not np.any(edge_mask):
            return rgb_cleaned
            
        # For each edge pixel, estimate true color
        edge_coords = np.where(edge_mask)
        
        for idx in range(0, len(edge_coords[0]), 10):  # Process every 10th pixel for speed
            y, x = edge_coords[0][idx], edge_coords[1][idx]
            
            # Get local neighborhood
            y1, y2 = max(0, y-5), min(rgb.shape[0], y+6)
            x1, x2 = max(0, x-5), min(rgb.shape[1], x+6)
            
            # Find solid foreground pixels in neighborhood
            local_alpha = alpha[y1:y2, x1:x2]
            solid_mask = local_alpha > 240
            
            if np.any(solid_mask):
                # Use median of solid pixels as true color
                local_rgb = rgb[y1:y2, x1:x2]
                true_color = np.median(local_rgb[solid_mask], axis=0)
                
                # Decontaminate current pixel
                current_alpha = alpha[y, x] / 255.0
                observed = rgb[y, x].astype(float)
                
                # Estimate clean color
                if current_alpha > 0:
                    clean_color = (observed - (1 - current_alpha) * bg_color) / current_alpha
                    clean_color = np.clip(clean_color, 0, 255)
                    
                    # Blend with neighborhood estimate
                    final_color = 0.7 * clean_color + 0.3 * true_color
                    rgb_cleaned[y, x] = final_color.astype(np.uint8)
        
        return rgb_cleaned
    
    def _smooth_hair_edges(self, alpha: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """Apply gentle smoothing to hair edges"""
        
        # Find hair edge pixels
        hair_dilated = cv2.dilate(hair_mask.astype(np.uint8), 
                                  np.ones((7, 7), np.uint8), iterations=1)
        hair_eroded = cv2.erode(hair_mask.astype(np.uint8), 
                               np.ones((7, 7), np.uint8), iterations=1)
        hair_edges = (hair_dilated - hair_eroded) > 0
        
        # Apply gentle Gaussian blur only to edges
        alpha_smooth = alpha.copy()
        
        # Create smooth version
        blurred = cv2.GaussianBlur(alpha.astype(float), (5, 5), 1.5)
        
        # Blend only at edges
        alpha_smooth = np.where(hair_edges, 
                               0.7 * alpha + 0.3 * blurred,
                               alpha)
        
        return alpha_smooth.astype(np.uint8)


def refine_portrait_hair(image_path: str, output_path: str = None):
    """
    Convenience function to refine hair in a portrait.
    
    Args:
        image_path: Path to RGBA image
        output_path: Where to save result (optional)
    """
    # Load image
    image = Image.open(image_path)
    
    # Create refiner and process
    refiner = HairEdgeRefiner()
    refined = refiner.refine_hair_edges(image)
    
    # Save if output path provided
    if output_path:
        refined.save(output_path)
        logger.info(f"Saved refined image to: {output_path}")
    
    return refined