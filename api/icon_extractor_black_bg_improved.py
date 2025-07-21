#!/usr/bin/env python3
"""
Improved Icon Extractor with Enhanced Black Background Edge Detection
"""

import cv2
import numpy as np
from pathlib import Path
import logging
from typing import Tuple, Optional, Dict, List
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ImprovedBlackBgEdgeDetector:
    """Advanced edge detection optimized for black backgrounds"""
    
    def __init__(self):
        self.edge_quality_threshold = 0.85
        self.adaptive_kernel_sizes = [(3,3), (5,5), (7,7)]
        
    def detect_edges_multi_scale(self, image: np.ndarray, is_black_bg: bool) -> np.ndarray:
        """Multi-scale edge detection with adaptive parameters"""
        
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image.copy()
            
        h, w = gray.shape
        
        # For black backgrounds, enhance contrast first
        if is_black_bg:
            # Apply CLAHE with higher clip limit for black backgrounds
            clahe = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8,8))
            gray = clahe.apply(gray)
            
            # Adaptive histogram equalization for better contrast
            gray = self._adaptive_histogram_equalization(gray)
        
        # Multi-scale edge detection
        edges_multi = np.zeros_like(gray, dtype=np.float32)
        
        # Scale 1: Fine details
        edges1 = self._detect_edges_adaptive(gray, scale='fine', is_black_bg=is_black_bg)
        
        # Scale 2: Medium features
        gray_medium = cv2.GaussianBlur(gray, (3,3), 1.0)
        edges2 = self._detect_edges_adaptive(gray_medium, scale='medium', is_black_bg=is_black_bg)
        
        # Scale 3: Coarse structures
        gray_coarse = cv2.GaussianBlur(gray, (5,5), 2.0)
        edges3 = self._detect_edges_adaptive(gray_coarse, scale='coarse', is_black_bg=is_black_bg)
        
        # Combine multi-scale edges with weights
        if is_black_bg:
            # For black backgrounds, emphasize fine and medium scales
            edges_multi = 0.5 * edges1 + 0.35 * edges2 + 0.15 * edges3
        else:
            # Balanced combination for other backgrounds
            edges_multi = 0.33 * edges1 + 0.34 * edges2 + 0.33 * edges3
            
        # Normalize
        edges_multi = np.clip(edges_multi, 0, 255).astype(np.uint8)
        
        # Post-process edges
        edges_final = self._post_process_edges(edges_multi, is_black_bg)
        
        return edges_final
    
    def _adaptive_histogram_equalization(self, gray: np.ndarray) -> np.ndarray:
        """Apply adaptive histogram equalization for better contrast"""
        
        # Split image into tiles
        h, w = gray.shape
        tile_size = 64
        
        # Ensure tile size divides evenly
        pad_h = (tile_size - h % tile_size) % tile_size
        pad_w = (tile_size - w % tile_size) % tile_size
        
        if pad_h > 0 or pad_w > 0:
            gray = cv2.copyMakeBorder(gray, 0, pad_h, 0, pad_w, cv2.BORDER_REFLECT)
        
        # Process each tile
        result = np.zeros_like(gray)
        
        for y in range(0, gray.shape[0], tile_size):
            for x in range(0, gray.shape[1], tile_size):
                tile = gray[y:y+tile_size, x:x+tile_size]
                
                # Calculate local histogram
                hist = cv2.calcHist([tile], [0], None, [256], [0, 256])
                
                # Skip if tile is mostly uniform
                if np.std(tile) < 5:
                    result[y:y+tile_size, x:x+tile_size] = tile
                    continue
                
                # Apply local equalization
                tile_eq = cv2.equalizeHist(tile)
                
                # Blend with original based on local variance
                alpha = min(1.0, np.std(tile) / 50)
                result[y:y+tile_size, x:x+tile_size] = (
                    alpha * tile_eq + (1 - alpha) * tile
                ).astype(np.uint8)
        
        # Remove padding if added
        if pad_h > 0 or pad_w > 0:
            result = result[:h, :w]
            
        return result
    
    def _detect_edges_adaptive(self, gray: np.ndarray, scale: str, is_black_bg: bool) -> np.ndarray:
        """Adaptive edge detection based on scale and background"""
        
        # Adaptive Canny thresholds
        if is_black_bg:
            if scale == 'fine':
                low, high = 20, 60
            elif scale == 'medium':
                low, high = 30, 90
            else:  # coarse
                low, high = 40, 120
        else:
            if scale == 'fine':
                low, high = 50, 150
            elif scale == 'medium':
                low, high = 70, 170
            else:  # coarse
                low, high = 90, 200
        
        # Calculate gradient magnitude for adaptive thresholding
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        grad_mag = np.sqrt(grad_x**2 + grad_y**2)
        
        # Adaptive threshold based on gradient statistics
        grad_mean = np.mean(grad_mag)
        grad_std = np.std(grad_mag)
        
        if is_black_bg and grad_mean < 10:
            # Very low contrast - use percentile-based thresholds
            low = np.percentile(grad_mag[grad_mag > 0], 70)
            high = np.percentile(grad_mag[grad_mag > 0], 90)
        
        # Apply Canny with adaptive thresholds
        edges = cv2.Canny(gray, low, high)
        
        # For black backgrounds, also use gradient magnitude directly
        if is_black_bg:
            # Threshold gradient magnitude
            grad_thresh = grad_mag > (grad_mean + 0.5 * grad_std)
            edges = cv2.bitwise_or(edges, (grad_thresh * 255).astype(np.uint8))
        
        return edges.astype(np.float32)
    
    def _post_process_edges(self, edges: np.ndarray, is_black_bg: bool) -> np.ndarray:
        """Post-process edges for better quality"""
        
        # Morphological operations to clean edges
        if is_black_bg:
            # More aggressive cleaning for black backgrounds
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3,3))
            edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
            
            # Connect nearby edges
            edges = cv2.dilate(edges, kernel, iterations=1)
            edges = cv2.erode(edges, kernel, iterations=1)
        else:
            # Standard cleaning
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2,2))
            edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        
        # Remove small components
        min_component_size = 50 if is_black_bg else 30
        edges = self._remove_small_components(edges, min_component_size)
        
        return edges
    
    def _remove_small_components(self, binary_img: np.ndarray, min_size: int) -> np.ndarray:
        """Remove small connected components"""
        
        # Find connected components
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
            binary_img.astype(np.uint8), connectivity=8
        )
        
        # Create output image
        result = np.zeros_like(binary_img)
        
        # Keep only components larger than min_size
        for label in range(1, num_labels):
            if stats[label, cv2.CC_STAT_AREA] >= min_size:
                result[labels == label] = 255
                
        return result.astype(np.uint8)
    
    def create_edge_enhanced_alpha(self, image: np.ndarray, alpha: np.ndarray, 
                                  is_black_bg: bool) -> np.ndarray:
        """Create edge-enhanced alpha channel"""
        
        # Detect edges using multi-scale approach
        edges = self.detect_edges_multi_scale(image, is_black_bg)
        
        # Create edge zone mask
        edge_zone = self._create_edge_zone(edges, is_black_bg)
        
        # Enhance alpha in edge zones
        alpha_enhanced = alpha.copy().astype(np.float32) / 255.0
        
        if is_black_bg:
            # For black backgrounds, be more aggressive in preserving edges
            edge_alpha = self._compute_edge_alpha(image, edges, edge_zone)
            
            # Blend original alpha with edge-based alpha
            blend_weight = 0.7  # Higher weight for edge-based alpha
            alpha_enhanced = (1 - blend_weight) * alpha_enhanced + blend_weight * edge_alpha
            
            # Apply guided filter for smoothing while preserving edges
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            alpha_enhanced = self._guided_filter_fallback(
                gray, alpha_enhanced.astype(np.float32), 
                radius=7, eps=1e-4
            )
        else:
            # Standard edge enhancement
            edge_strength = edges.astype(np.float32) / 255.0
            alpha_enhanced = np.maximum(alpha_enhanced, edge_strength * 0.5)
            
            # Guided filter with standard parameters
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            alpha_enhanced = self._guided_filter_fallback(
                gray, alpha_enhanced.astype(np.float32), 
                radius=5, eps=1e-3
            )
        
        # Ensure alpha is in valid range
        alpha_enhanced = np.clip(alpha_enhanced * 255, 0, 255).astype(np.uint8)
        
        return alpha_enhanced
    
    def _create_edge_zone(self, edges: np.ndarray, is_black_bg: bool) -> np.ndarray:
        """Create zone around edges for special processing"""
        
        # Dilate edges to create zone
        kernel_size = 7 if is_black_bg else 5
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
        edge_zone = cv2.dilate(edges, kernel, iterations=2)
        
        # Apply gaussian blur for smooth transition
        edge_zone = cv2.GaussianBlur(edge_zone, (9,9), 2.0)
        
        return edge_zone.astype(np.float32) / 255.0
    
    def _compute_edge_alpha(self, image: np.ndarray, edges: np.ndarray, 
                           edge_zone: np.ndarray) -> np.ndarray:
        """Compute alpha values based on edge information"""
        
        h, w = edges.shape
        alpha = np.zeros((h, w), dtype=np.float32)
        
        # Convert to LAB for better color analysis
        lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        l_channel = lab[:,:,0]
        
        # Compute local statistics
        kernel_size = 15
        local_mean = cv2.blur(l_channel, (kernel_size, kernel_size))
        local_std = np.sqrt(cv2.blur((l_channel - local_mean)**2, (kernel_size, kernel_size)))
        
        # Edge pixels get full opacity
        alpha[edges > 0] = 1.0
        
        # In edge zones, compute alpha based on color difference from local background
        in_zone = edge_zone > 0.1
        
        # Adaptive threshold based on local statistics
        threshold = local_mean - 0.5 * local_std
        threshold = np.maximum(threshold, 20)  # Minimum threshold
        
        # Pixels brighter than threshold in edge zones get opacity
        bright_pixels = (l_channel > threshold) & in_zone
        alpha[bright_pixels] = np.maximum(alpha[bright_pixels], 0.8)
        
        # Smooth alpha values
        alpha = cv2.GaussianBlur(alpha, (5,5), 1.0)
        
        return alpha
    
    def _guided_filter_fallback(self, guide: np.ndarray, src: np.ndarray, 
                               radius: int, eps: float) -> np.ndarray:
        """Fallback implementation of guided filter when opencv-contrib is not available"""
        
        # Simple edge-preserving filter using bilateral filter as approximation
        # This is not as good as guided filter but works without opencv-contrib
        
        # Normalize inputs
        guide_norm = guide.astype(np.float32) / 255.0
        src_norm = src.astype(np.float32)
        
        # Use bilateral filter as approximation
        # Adjust parameters based on guided filter params
        sigma_color = 255 * np.sqrt(eps)
        sigma_space = radius
        
        filtered = cv2.bilateralFilter(
            src_norm, 
            d=2*radius+1, 
            sigmaColor=sigma_color, 
            sigmaSpace=sigma_space
        )
        
        # Edge-aware smoothing using joint bilateral approach
        # Weight by guide image gradients
        grad_x = cv2.Sobel(guide_norm, cv2.CV_32F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(guide_norm, cv2.CV_32F, 0, 1, ksize=3)
        grad_mag = np.sqrt(grad_x**2 + grad_y**2)
        
        # Areas with high gradients should preserve more detail
        edge_weight = 1.0 / (1.0 + grad_mag * 10)
        
        # Blend filtered and original based on edge strength
        result = filtered * edge_weight + src_norm * (1 - edge_weight)
        
        return result.astype(np.float32)


def test_improved_edge_detection():
    """Test the improved edge detection on sample images"""
    
    detector = ImprovedBlackBgEdgeDetector()
    
    # Test on a sample image
    test_image_path = Path("test-image.png")
    if test_image_path.exists():
        # Load image
        image = cv2.imread(str(test_image_path))
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Simulate alpha channel
        gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
        _, alpha = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        
        # Test edge detection
        print("Testing standard edge detection...")
        edges_normal = detector.detect_edges_multi_scale(image_rgb, is_black_bg=False)
        
        print("Testing black background edge detection...")
        edges_black = detector.detect_edges_multi_scale(image_rgb, is_black_bg=True)
        
        # Test alpha enhancement
        print("Testing alpha enhancement...")
        alpha_enhanced = detector.create_edge_enhanced_alpha(image_rgb, alpha, is_black_bg=True)
        
        # Save results
        cv2.imwrite("edges_normal.png", edges_normal)
        cv2.imwrite("edges_black_bg.png", edges_black)
        cv2.imwrite("alpha_enhanced.png", alpha_enhanced)
        
        print("Results saved!")
        
        # Calculate edge quality metrics
        edge_pixels_normal = np.sum(edges_normal > 0)
        edge_pixels_black = np.sum(edges_black > 0)
        
        print(f"\nEdge detection statistics:")
        print(f"Normal mode: {edge_pixels_normal} edge pixels")
        print(f"Black BG mode: {edge_pixels_black} edge pixels")
        print(f"Increase: {(edge_pixels_black/edge_pixels_normal - 1)*100:.1f}%")
    else:
        print(f"Test image not found: {test_image_path}")


if __name__ == "__main__":
    test_improved_edge_detection()