#!/usr/bin/env python3
"""
Hair Halo Remover - Smart background artifact removal for hair
=============================================================
Removes background halos around hair without touching face or hair content.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, List
from scipy.ndimage import gaussian_filter, distance_transform_edt

logger = logging.getLogger("HAIR-HALO-REMOVER")

class HairHaloRemover:
    """
    Remove background halos around hair using spatial and texture analysis.
    """
    
    def __init__(self):
        self.face_protection_ratio = 0.55  # Protect bottom 45% (face area)
        self.halo_thickness = 30  # Increased - Expected halo thickness in pixels
        self.texture_threshold = 0.25  # Increased - Low texture indicates background
        self.color_threshold = 60  # Increased - More aggressive color matching
        self.alpha_threshold = 220  # Increased - Consider more pixels as semi-transparent
        
    def remove_hair_halos(self, image: Image.Image) -> Image.Image:
        """
        Remove background halos around hair edges.
        
        Args:
            image: RGBA image with hair
            
        Returns:
            Cleaned image with halos removed
        """
        logger.info("🎯 Starting smart halo removal")
        
        # Convert to numpy
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            logger.error("Image must have alpha channel")
            return image
            
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        h, w = alpha.shape
        
        # Step 1: Create strict hair-only processing region
        hair_region = self._create_hair_region_mask(h, w, alpha)
        
        # Step 2: Detect hair edges and create halo search area
        hair_edges, halo_region = self._detect_hair_edges_and_halos(alpha, hair_region)
        
        # Step 3: Detect background color from true background areas
        bg_color = self._detect_true_background_color(rgb, alpha)
        logger.info(f"Detected background color: {bg_color}")
        
        # Step 4: Find halo artifacts using multiple criteria
        halo_mask = self._detect_halo_artifacts(
            rgb, alpha, hair_edges, halo_region, bg_color
        )
        
        # Step 5: Remove halos conservatively
        alpha_cleaned = self._remove_halos(alpha, halo_mask)
        
        # Step 6: Clean RGB in removed areas
        rgb_cleaned = self._clean_halo_colors(rgb, alpha_cleaned, halo_mask, bg_color)
        
        # Step 7: Final edge smoothing (very light)
        alpha_final = self._smooth_edges(alpha_cleaned, hair_edges)
        
        # Combine results
        result = np.dstack((rgb_cleaned, alpha_final))
        
        logger.info("✅ Halo removal complete")
        return Image.fromarray(result, 'RGBA')
    
    def _create_hair_region_mask(self, h: int, w: int, alpha: np.ndarray) -> np.ndarray:
        """Create mask for hair-only region, excluding face"""
        
        # Start with top portion only
        hair_region = np.zeros((h, w), dtype=bool)
        
        # Only process top portion (exclude face)
        hair_bottom = int(h * self.face_protection_ratio)
        hair_region[:hair_bottom, :] = True
        
        # Further restrict to areas with actual content
        hair_region = hair_region & (alpha > 30)
        
        # Exclude any detected face regions (conservative)
        # Simple heuristic: central lower area is likely face
        face_top = int(h * 0.3)
        face_bottom = int(h * 0.7)
        face_left = int(w * 0.25)
        face_right = int(w * 0.75)
        
        # Create face exclusion zone
        hair_region[face_top:face_bottom, face_left:face_right] = False
        
        return hair_region
    
    def _detect_hair_edges_and_halos(self, alpha: np.ndarray, 
                                     hair_region: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Detect hair edges and potential halo regions"""
        
        # Find solid hair areas
        hair_solid = (alpha > 200) & hair_region
        
        # Get hair boundary
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        hair_dilated = cv2.dilate(hair_solid.astype(np.uint8), kernel, iterations=2)
        hair_eroded = cv2.erode(hair_solid.astype(np.uint8), kernel, iterations=2)
        
        # Hair edges are the boundary
        hair_edges = (hair_dilated - hair_eroded) > 0
        
        # Halo region is outside the hair but near edges
        halo_search_kernel = cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE, 
            (self.halo_thickness, self.halo_thickness)
        )
        potential_halo = cv2.dilate(hair_edges.astype(np.uint8), halo_search_kernel, iterations=1)
        
        # Halo region is outside solid hair
        halo_region = (potential_halo > 0) & ~hair_solid & hair_region
        
        return hair_edges, halo_region
    
    def _detect_true_background_color(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Detect background color from image edges"""
        
        h, w = alpha.shape
        edge_size = 30
        
        # Sample from image edges where alpha is low
        edge_regions = []
        
        # Top edge
        top_region = rgb[:edge_size, :][alpha[:edge_size, :] < 50]
        if len(top_region) > 0:
            edge_regions.append(top_region)
        
        # Side edges
        left_region = rgb[:, :edge_size][alpha[:, :edge_size] < 50]
        if len(left_region) > 0:
            edge_regions.append(left_region)
            
        right_region = rgb[:, -edge_size:][alpha[:, -edge_size:] < 50]
        if len(right_region) > 0:
            edge_regions.append(right_region)
        
        if edge_regions:
            all_edge_pixels = np.vstack(edge_regions)
            # Use mode or median for robustness
            bg_color = np.median(all_edge_pixels, axis=0).astype(np.uint8)
        else:
            # Default to light gray if no background found
            bg_color = np.array([230, 230, 230], dtype=np.uint8)
            
        return bg_color
    
    def _detect_halo_artifacts(self, rgb: np.ndarray, alpha: np.ndarray,
                              hair_edges: np.ndarray, halo_region: np.ndarray,
                              bg_color: np.ndarray) -> np.ndarray:
        """Detect halo artifacts using multiple criteria"""
        
        # Criterion 1: Color similarity to background
        color_diff = np.sqrt(np.sum((rgb.astype(float) - bg_color.astype(float))**2, axis=2))
        similar_to_bg = color_diff < self.color_threshold
        
        # Also detect grayish colors (common artifact color)
        # Gray colors have low saturation (R≈G≈B)
        color_variance = np.var(rgb, axis=2)
        is_grayish = color_variance < 20  # Low variance means grayish
        gray_level = np.mean(rgb, axis=2)
        is_light_gray = (gray_level > 180) & is_grayish  # Light gray artifacts
        
        # Combine: similar to background OR light gray
        color_artifact = similar_to_bg | is_light_gray
        
        # Criterion 2: Low texture (smooth areas)
        texture_map = self._compute_texture_map(rgb)
        low_texture = texture_map < self.texture_threshold
        
        # Criterion 3: Semi-transparent (more aggressive threshold)
        semi_transparent = (alpha > 10) & (alpha < self.alpha_threshold)
        
        # Criterion 4: Smoothness in alpha channel
        alpha_smooth = self._compute_alpha_smoothness(alpha)
        smooth_alpha = alpha_smooth > 0.6  # Reduced from 0.8 for less strict requirement
        
        # Criterion 5: Distance from hair edge (halos are close to edges)
        edge_distance = distance_transform_edt(~hair_edges)
        near_edge = edge_distance < self.halo_thickness
        
        # Combine all criteria
        # Must be in halo region AND meet other criteria
        halo_artifacts = (
            halo_region &
            color_artifact &  # Changed to use combined color criteria
            low_texture &
            semi_transparent &
            smooth_alpha &
            near_edge
        )
        
        # Remove small isolated regions (likely false positives)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        halo_artifacts = cv2.morphologyEx(
            halo_artifacts.astype(np.uint8), 
            cv2.MORPH_OPEN, 
            kernel
        ).astype(bool)
        
        return halo_artifacts
    
    def _compute_texture_map(self, rgb: np.ndarray) -> np.ndarray:
        """Compute local texture using gradient magnitude"""
        
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(float)
        
        # Compute gradients
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        
        # Gradient magnitude
        grad_mag = np.sqrt(grad_x**2 + grad_y**2)
        
        # Local average of gradient (texture measure)
        kernel_size = 5
        texture = cv2.blur(grad_mag, (kernel_size, kernel_size))
        
        # Normalize
        if texture.max() > 0:
            texture = texture / texture.max()
            
        return texture
    
    def _compute_alpha_smoothness(self, alpha: np.ndarray) -> np.ndarray:
        """Compute local smoothness of alpha channel"""
        
        # Compute local variance
        kernel_size = 7
        alpha_float = alpha.astype(float) / 255.0
        
        # Local mean
        local_mean = cv2.blur(alpha_float, (kernel_size, kernel_size))
        
        # Local variance
        local_var = cv2.blur(alpha_float**2, (kernel_size, kernel_size)) - local_mean**2
        
        # Smoothness is inverse of variance
        smoothness = 1.0 / (1.0 + local_var * 100)
        
        return smoothness
    
    def _remove_halos(self, alpha: np.ndarray, halo_mask: np.ndarray) -> np.ndarray:
        """Remove halos by adjusting alpha"""
        
        alpha_cleaned = alpha.copy()
        
        # Make halo pixels transparent
        alpha_cleaned[halo_mask] = 0
        
        # Feather the edges slightly
        # Get boundary of removed region
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        halo_boundary = cv2.dilate(halo_mask.astype(np.uint8), kernel, iterations=1)
        halo_boundary = halo_boundary & ~halo_mask
        
        # Reduce alpha at boundary for smooth transition
        alpha_cleaned[halo_boundary] = alpha_cleaned[halo_boundary] * 0.5
        
        return alpha_cleaned
    
    def _clean_halo_colors(self, rgb: np.ndarray, alpha: np.ndarray,
                          halo_mask: np.ndarray, bg_color: np.ndarray) -> np.ndarray:
        """Clean RGB values where halos were removed"""
        
        rgb_cleaned = rgb.copy()
        
        # Use inpainting for removed areas
        if np.any(halo_mask):
            # Dilate mask slightly for inpainting
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            inpaint_mask = cv2.dilate(halo_mask.astype(np.uint8), kernel, iterations=1)
            
            # Inpaint
            rgb_cleaned = cv2.inpaint(rgb, inpaint_mask, 3, cv2.INPAINT_TELEA)
        
        return rgb_cleaned
    
    def _smooth_edges(self, alpha: np.ndarray, hair_edges: np.ndarray) -> np.ndarray:
        """Apply very light smoothing to edges"""
        
        # Only smooth actual hair edges, not entire image
        alpha_smooth = alpha.copy().astype(float)
        
        # Very light gaussian blur
        blurred = gaussian_filter(alpha, sigma=0.5)
        
        # Apply only to edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        edge_region = cv2.dilate(hair_edges.astype(np.uint8), kernel, iterations=1)
        
        # Gentle blend
        alpha_smooth[edge_region > 0] = (
            0.7 * alpha[edge_region > 0] + 
            0.3 * blurred[edge_region > 0]
        )
        
        return alpha_smooth.astype(np.uint8)


def remove_hair_halos(image_path: str, output_path: str = None):
    """
    Convenience function to remove hair halos.
    
    Args:
        image_path: Path to RGBA image
        output_path: Where to save result (optional)
    """
    # Load image
    image = Image.open(image_path)
    
    # Create remover and process
    remover = HairHaloRemover()
    cleaned = remover.remove_hair_halos(image)
    
    # Save if output path provided
    if output_path:
        cleaned.save(output_path)
        logger.info(f"Saved cleaned image to: {output_path}")
    
    return cleaned