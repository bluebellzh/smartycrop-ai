#!/usr/bin/env python3
"""
Hair Edge Optimizer - Precise hair edge cleaning for extracted portraits
========================================================================
Focuses specifically on cleaning hair edges while preserving all subject details.
Works with already-extracted portraits that have edge artifacts.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict, Any, List
from scipy.ndimage import gaussian_filter, binary_dilation, binary_erosion
from sklearn.cluster import DBSCAN

logger = logging.getLogger("HAIR-EDGE-OPT")

class HairEdgeOptimizer:
    """
    Optimize hair edges in extracted portraits by removing background residue.
    Designed to work with images that already have good extraction but need edge cleanup.
    """
    
    def __init__(self):
        # Hair detection parameters
        self.hair_region_top_ratio = 0.65  # Top 65% of image is potential hair region
        self.edge_detection_threshold = 0.2
        
        # Background removal parameters  
        self.background_similarity_threshold = 25  # Color distance threshold
        self.min_alpha_for_processing = 30  # Don't process pixels with very low alpha
        self.max_alpha_for_edge = 220  # Don't process pixels with very high alpha
        
        # Refinement parameters
        self.edge_feather_radius = 2
        self.preserve_detail_strength = 0.85
        
    def optimize_hair_edges(self, image: Image.Image, 
                          target_bg_color: Optional[Tuple[int, int, int]] = None) -> Image.Image:
        """
        Optimize hair edges by removing background artifacts.
        
        Args:
            image: RGBA image from initial extraction
            target_bg_color: If known, the background color to remove (RGB tuple)
            
        Returns:
            Optimized portrait with clean hair edges
        """
        logger.info("✂️ Starting hair edge optimization")
        
        # Convert to numpy
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA image")
            
        rgb = img_array[:, :, :3]
        alpha = img_array[:, :, 3]
        
        # Step 1: Identify hair region
        hair_region_mask = self._identify_hair_region(rgb, alpha)
        
        # Step 2: Detect edge pixels in hair region
        edge_pixels = self._detect_hair_edges(alpha, hair_region_mask)
        logger.info(f"Found {np.sum(edge_pixels)} edge pixels in hair region")
        
        # Step 3: Analyze background color if not provided
        if target_bg_color is None:
            target_bg_color = self._estimate_background_color(rgb, alpha, edge_pixels)
            logger.info(f"Estimated background color: {target_bg_color}")
        
        # Step 4: Create removal mask based on color similarity
        removal_mask = self._create_removal_mask(rgb, alpha, edge_pixels, target_bg_color)
        
        # Step 5: Refine alpha channel
        refined_alpha = self._refine_alpha_channel(alpha, removal_mask, edge_pixels)
        
        # Step 6: Clean edge colors
        cleaned_rgb = self._clean_edge_colors(rgb, refined_alpha, removal_mask)
        
        # Step 7: Final smoothing
        final_alpha = self._final_edge_smoothing(refined_alpha, hair_region_mask)
        
        # Combine results
        result = np.dstack((cleaned_rgb, final_alpha))
        
        logger.info("✅ Hair edge optimization complete")
        return Image.fromarray(result, 'RGBA')
    
    def _identify_hair_region(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """
        Identify the hair region (upper portion of portrait).
        """
        h, w = alpha.shape
        
        # Create base hair region mask (upper portion)
        hair_mask = np.zeros_like(alpha, dtype=bool)
        hair_boundary = int(h * self.hair_region_top_ratio)
        hair_mask[:hair_boundary, :] = True
        
        # Only include areas with some alpha
        hair_mask = hair_mask & (alpha > self.min_alpha_for_processing)
        
        # Detect high texture areas (characteristic of hair)
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Compute local standard deviation (texture measure)
        kernel_size = 5
        local_mean = cv2.boxFilter(gray.astype(float), -1, (kernel_size, kernel_size))
        local_sq_mean = cv2.boxFilter(gray.astype(float)**2, -1, (kernel_size, kernel_size))
        local_std = np.sqrt(local_sq_mean - local_mean**2)
        
        # High texture areas
        high_texture = local_std > np.percentile(local_std[hair_mask], 30)
        
        # Refine hair mask with texture information
        hair_mask = hair_mask & high_texture
        
        # Dilate to include edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        hair_mask = cv2.dilate(hair_mask.astype(np.uint8), kernel, iterations=1).astype(bool)
        
        return hair_mask
    
    def _detect_hair_edges(self, alpha: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """
        Detect edge pixels specifically in the hair region.
        """
        # Find semi-transparent pixels (likely edges)
        edge_alpha = (alpha > self.min_alpha_for_processing) & (alpha < self.max_alpha_for_edge)
        
        # Gradient-based edge detection
        grad_x = cv2.Sobel(alpha, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(alpha, cv2.CV_64F, 0, 1, ksize=3)
        grad_mag = np.sqrt(grad_x**2 + grad_y**2)
        
        # Normalize gradient
        grad_mag = grad_mag / (np.max(grad_mag) + 1e-6)
        
        # High gradient areas
        high_gradient = grad_mag > self.edge_detection_threshold
        
        # Combine conditions
        edge_pixels = edge_alpha & high_gradient & hair_mask
        
        # Include pixels near edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        edge_pixels = cv2.dilate(edge_pixels.astype(np.uint8), kernel, iterations=1).astype(bool)
        
        return edge_pixels
    
    def _estimate_background_color(self, rgb: np.ndarray, alpha: np.ndarray, 
                                  edge_pixels: np.ndarray) -> Tuple[int, int, int]:
        """
        Estimate the background color from edge pixels and low-alpha regions.
        """
        # Collect candidate background pixels
        candidates = []
        
        # 1. Very low alpha pixels (likely background)
        bg_mask = alpha < 30
        if np.any(bg_mask):
            candidates.append(rgb[bg_mask])
        
        # 2. Edge pixels with low alpha
        edge_low_alpha = edge_pixels & (alpha < 100)
        if np.any(edge_low_alpha):
            candidates.append(rgb[edge_low_alpha])
        
        # 3. Image borders where alpha is low
        h, w = alpha.shape
        border_size = 10
        border_mask = np.zeros_like(alpha, dtype=bool)
        border_mask[:border_size, :] = True
        border_mask[-border_size:, :] = True
        border_mask[:, :border_size] = True
        border_mask[:, -border_size:] = True
        border_low_alpha = border_mask & (alpha < 100)
        
        if np.any(border_low_alpha):
            candidates.append(rgb[border_low_alpha])
        
        if not candidates:
            # Default to light gray if no candidates
            return (240, 240, 240)
        
        # Combine all candidates
        all_pixels = np.vstack(candidates)
        
        # Use clustering to find dominant background color
        if len(all_pixels) > 100:
            # Cluster to find dominant colors
            clustering = DBSCAN(eps=20, min_samples=10).fit(all_pixels)
            labels = clustering.labels_
            
            # Find largest cluster (excluding noise)
            unique_labels = set(labels)
            unique_labels.discard(-1)  # Remove noise label
            
            if unique_labels:
                largest_cluster = max(unique_labels, key=lambda l: np.sum(labels == l))
                cluster_pixels = all_pixels[labels == largest_cluster]
                bg_color = np.median(cluster_pixels, axis=0).astype(int)
            else:
                bg_color = np.median(all_pixels, axis=0).astype(int)
        else:
            bg_color = np.median(all_pixels, axis=0).astype(int)
        
        return tuple(bg_color)
    
    def _create_removal_mask(self, rgb: np.ndarray, alpha: np.ndarray,
                           edge_pixels: np.ndarray, bg_color: Tuple[int, int, int]) -> np.ndarray:
        """
        Create mask of pixels to remove based on similarity to background.
        """
        # Calculate color distance to background
        bg_array = np.array(bg_color)
        color_distance = np.sqrt(np.sum((rgb - bg_array)**2, axis=2))
        
        # Pixels similar to background
        similar_to_bg = color_distance < self.background_similarity_threshold
        
        # Only remove pixels that are:
        # 1. In edge regions
        # 2. Similar to background color
        # 3. Have semi-transparent alpha
        removal_mask = edge_pixels & similar_to_bg & (alpha < 180)
        
        # Don't remove pixels with very high alpha (solid subject)
        removal_mask = removal_mask & (alpha < 200)
        
        return removal_mask
    
    def _refine_alpha_channel(self, alpha: np.ndarray, removal_mask: np.ndarray,
                            edge_pixels: np.ndarray) -> np.ndarray:
        """
        Refine alpha channel by reducing opacity of background artifacts.
        """
        refined_alpha = alpha.copy()
        
        # Strongly reduce alpha for removal pixels
        refined_alpha[removal_mask] = np.minimum(refined_alpha[removal_mask] * 0.1, 20).astype(np.uint8)
        
        # For edge pixels not marked for removal, apply gentler reduction
        other_edges = edge_pixels & ~removal_mask
        refined_alpha[other_edges] = (refined_alpha[other_edges] * 0.7).astype(np.uint8)
        
        # Preserve solid areas
        solid_mask = alpha > 230
        refined_alpha[solid_mask] = alpha[solid_mask]
        
        return refined_alpha
    
    def _clean_edge_colors(self, rgb: np.ndarray, alpha: np.ndarray,
                         removal_mask: np.ndarray) -> np.ndarray:
        """
        Clean color contamination in edge pixels.
        """
        cleaned_rgb = rgb.copy()
        
        # For removed pixels, darken to reduce white/gray contamination
        if np.any(removal_mask):
            for c in range(3):
                cleaned_rgb[removal_mask, c] = (cleaned_rgb[removal_mask, c] * 0.5).astype(np.uint8)
        
        # For semi-transparent edges, apply color decontamination
        edge_mask = (alpha > 30) & (alpha < 200)
        
        if np.any(edge_mask):
            # Simple decontamination: push toward darker values
            for c in range(3):
                channel = cleaned_rgb[:, :, c].astype(float)
                
                # Apply local contrast enhancement
                blurred = gaussian_filter(channel, sigma=2)
                enhanced = channel + 0.5 * (channel - blurred)
                enhanced = np.clip(enhanced, 0, 255)
                
                cleaned_rgb[:, :, c] = np.where(edge_mask, enhanced, cleaned_rgb[:, :, c]).astype(np.uint8)
        
        return cleaned_rgb
    
    def _final_edge_smoothing(self, alpha: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """
        Apply final smoothing to create natural edges.
        """
        # Detect edges
        edges = cv2.Canny(alpha, 50, 150)
        
        # Create narrow edge zone
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        edge_zone = cv2.dilate(edges, kernel, iterations=1)
        
        # Only smooth in hair region
        edge_zone = edge_zone & hair_mask
        
        # Apply gentle Gaussian blur
        smoothed = cv2.GaussianBlur(alpha, (3, 3), 0.8)
        
        # Blend
        result = alpha.copy()
        result[edge_zone > 0] = (
            alpha[edge_zone > 0] * 0.3 + 
            smoothed[edge_zone > 0] * 0.7
        ).astype(np.uint8)
        
        return result
    
    def process_with_visualization(self, image: Image.Image) -> Tuple[Image.Image, Dict[str, Any]]:
        """
        Process image and return visualization data.
        """
        # Convert to numpy
        img_array = np.array(image)
        rgb = img_array[:, :, :3]
        alpha = img_array[:, :, 3]
        
        # Get intermediate results
        hair_mask = self._identify_hair_region(rgb, alpha)
        edge_pixels = self._detect_hair_edges(alpha, hair_mask)
        bg_color = self._estimate_background_color(rgb, alpha, edge_pixels)
        removal_mask = self._create_removal_mask(rgb, alpha, edge_pixels, bg_color)
        
        # Process
        result = self.optimize_hair_edges(image)
        
        # Collect info
        info = {
            'hair_mask': hair_mask,
            'edge_pixels': edge_pixels,
            'removal_mask': removal_mask,
            'background_color': bg_color,
            'original_alpha': alpha,
            'optimized_alpha': np.array(result)[:, :, 3],
            'pixels_modified': np.sum(removal_mask)
        }
        
        return result, info


def optimize_portrait_hair(image_path: str, output_path: Optional[str] = None,
                         visualize: bool = False) -> Image.Image:
    """
    Optimize hair edges in a portrait image.
    
    Args:
        image_path: Path to RGBA portrait
        output_path: Optional output path
        visualize: Show visualization of process
        
    Returns:
        Optimized portrait
    """
    # Load image
    image = Image.open(image_path)
    
    # Create optimizer
    optimizer = HairEdgeOptimizer()
    
    if visualize:
        result, info = optimizer.process_with_visualization(image)
        
        # Create visualization
        import matplotlib.pyplot as plt
        
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        
        # Original
        axes[0, 0].imshow(image)
        axes[0, 0].set_title("Original")
        axes[0, 0].axis('off')
        
        # Hair region
        axes[0, 1].imshow(info['hair_mask'], cmap='gray')
        axes[0, 1].set_title("Hair Region")
        axes[0, 1].axis('off')
        
        # Edge pixels
        axes[0, 2].imshow(info['edge_pixels'], cmap='hot')
        axes[0, 2].set_title(f"Edge Pixels")
        axes[0, 2].axis('off')
        
        # Removal mask
        axes[1, 0].imshow(info['removal_mask'], cmap='hot')
        axes[1, 0].set_title(f"Pixels to Remove ({info['pixels_modified']})")
        axes[1, 0].axis('off')
        
        # Alpha comparison
        axes[1, 1].imshow(info['original_alpha'], cmap='gray')
        axes[1, 1].set_title("Original Alpha")
        axes[1, 1].axis('off')
        
        axes[1, 2].imshow(info['optimized_alpha'], cmap='gray')
        axes[1, 2].set_title("Optimized Alpha")
        axes[1, 2].axis('off')
        
        plt.suptitle(f"Background Color: RGB{info['background_color']}")
        plt.tight_layout()
        plt.savefig('hair_optimization_process.png', dpi=150, bbox_inches='tight')
        plt.show()
    else:
        result = optimizer.optimize_hair_edges(image)
    
    # Save if requested
    if output_path:
        result.save(output_path)
        print(f"✅ Saved optimized portrait to: {output_path}")
        
    return result


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python hair_edge_optimizer.py <image_path> [output_path]")
        sys.exit(1)
        
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        result = optimize_portrait_hair(
            input_path,
            output_path,
            visualize=True
        )
        print("✅ Hair edge optimization completed!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)