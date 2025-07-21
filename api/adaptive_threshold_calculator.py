#!/usr/bin/env python3
"""
Adaptive Threshold Calculator for Icon Extraction
Dynamically calculates optimal thresholds based on image characteristics
"""

import cv2
import numpy as np
from typing import Dict, Tuple, List, Optional
from pathlib import Path
import logging
from enum import Enum

logger = logging.getLogger(__name__)

class ThresholdMethod(Enum):
    """Available threshold calculation methods"""
    OTSU = "otsu"
    ADAPTIVE_MEAN = "adaptive_mean"
    ADAPTIVE_GAUSSIAN = "adaptive_gaussian"
    TRIANGLE = "triangle"
    HISTOGRAM_ANALYSIS = "histogram_analysis"
    MULTI_SCALE = "multi_scale"
    CONTENT_AWARE = "content_aware"

class AdaptiveThresholdCalculator:
    """Calculates optimal thresholds based on image content and characteristics"""
    
    def __init__(self):
        self.threshold_cache = {}
        self.analysis_results = {}
        
    def calculate_optimal_thresholds(self, 
                                   image: np.ndarray,
                                   is_black_background: bool = False,
                                   complexity_score: float = 0.5) -> Dict[str, Dict[str, float]]:
        """Calculate optimal thresholds for various image processing tasks"""
        
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image.copy()
        
        # Analyze image characteristics
        image_stats = self._analyze_image_characteristics(gray, is_black_background)
        
        # Calculate thresholds for different purposes
        thresholds = {
            'edge_detection': self._calculate_edge_thresholds(gray, image_stats, is_black_background),
            'binarization': self._calculate_binary_thresholds(gray, image_stats, is_black_background),
            'background_removal': self._calculate_background_thresholds(gray, image_stats, is_black_background),
            'alpha_refinement': self._calculate_alpha_thresholds(gray, image_stats, complexity_score)
        }
        
        # Store analysis results
        self.analysis_results = {
            'image_stats': image_stats,
            'thresholds': thresholds,
            'is_black_background': is_black_background,
            'complexity_score': complexity_score
        }
        
        return thresholds
    
    def _analyze_image_characteristics(self, gray: np.ndarray, is_black_bg: bool) -> Dict[str, float]:
        """Analyze image characteristics for threshold calculation"""
        
        h, w = gray.shape
        
        # Basic statistics
        mean_intensity = np.mean(gray)
        std_intensity = np.std(gray)
        min_intensity = np.min(gray)
        max_intensity = np.max(gray)
        
        # Histogram analysis
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256]).flatten()
        hist_norm = hist / np.sum(hist)
        
        # Find peaks in histogram
        peaks = self._find_histogram_peaks(hist_norm)
        
        # Calculate entropy (measure of randomness/complexity)
        entropy = -np.sum(hist_norm[hist_norm > 0] * np.log2(hist_norm[hist_norm > 0]))
        
        # Gradient analysis
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        grad_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        
        mean_gradient = np.mean(grad_magnitude)
        std_gradient = np.std(grad_magnitude)
        
        # Edge density
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges > 0) / (h * w)
        
        # Local contrast analysis
        local_contrast = self._calculate_local_contrast(gray)
        
        # Background uniformity (particularly important for black backgrounds)
        background_uniformity = self._calculate_background_uniformity(gray, is_black_bg)
        
        return {
            'mean_intensity': float(mean_intensity),
            'std_intensity': float(std_intensity),
            'min_intensity': float(min_intensity),
            'max_intensity': float(max_intensity),
            'dynamic_range': float(max_intensity - min_intensity),
            'entropy': float(entropy),
            'mean_gradient': float(mean_gradient),
            'std_gradient': float(std_gradient),
            'edge_density': float(edge_density),
            'local_contrast': float(local_contrast),
            'background_uniformity': float(background_uniformity),
            'histogram_peaks': peaks,
            'contrast_ratio': float((max_intensity - min_intensity) / max(1.0, max_intensity + min_intensity))
        }
    
    def _find_histogram_peaks(self, hist: np.ndarray, min_height: float = 0.01) -> List[int]:
        """Find peaks in histogram"""
        
        # Smooth histogram first
        kernel = np.ones(5) / 5
        hist_smooth = np.convolve(hist, kernel, mode='same')
        
        peaks = []
        for i in range(1, len(hist_smooth) - 1):
            if (hist_smooth[i] > hist_smooth[i-1] and 
                hist_smooth[i] > hist_smooth[i+1] and 
                hist_smooth[i] > min_height):
                peaks.append(i)
        
        return peaks
    
    def _calculate_local_contrast(self, gray: np.ndarray, window_size: int = 15) -> float:
        """Calculate local contrast measure"""
        
        # Use sliding window to calculate local standard deviation
        kernel = np.ones((window_size, window_size), np.float32) / (window_size**2)
        
        # Local mean
        local_mean = cv2.filter2D(gray.astype(np.float32), -1, kernel)
        
        # Local variance
        local_var = cv2.filter2D((gray.astype(np.float32) - local_mean)**2, -1, kernel)
        
        # Average local contrast (standard deviation) 
        # Clamp negative values to avoid sqrt warnings
        local_var = np.maximum(local_var, 0)
        return np.mean(np.sqrt(local_var))
    
    def _calculate_background_uniformity(self, gray: np.ndarray, is_black_bg: bool) -> float:
        """Calculate background uniformity measure"""
        
        h, w = gray.shape
        
        # Sample background regions (corners and edges)
        regions = [
            gray[:h//10, :w//10],           # Top-left
            gray[:h//10, -w//10:],          # Top-right
            gray[-h//10:, :w//10],          # Bottom-left
            gray[-h//10:, -w//10:],         # Bottom-right
            gray[:h//10, w//2-w//20:w//2+w//20],  # Top-center
            gray[-h//10:, w//2-w//20:w//2+w//20], # Bottom-center
        ]
        
        # Calculate variance across regions
        region_means = [np.mean(region) for region in regions]
        
        if is_black_bg:
            # For black backgrounds, uniformity is how close all regions are to black
            uniformity = 1.0 / (1.0 + np.std(region_means))
        else:
            # For other backgrounds, uniformity is consistency across regions
            overall_mean = np.mean(region_means)
            deviations = [abs(rm - overall_mean) for rm in region_means]
            uniformity = 1.0 / (1.0 + np.mean(deviations))
        
        return uniformity
    
    def _calculate_edge_thresholds(self, gray: np.ndarray, stats: Dict, is_black_bg: bool) -> Dict[str, float]:
        """Calculate optimal thresholds for edge detection"""
        
        # Base thresholds on gradient statistics
        mean_grad = stats['mean_gradient']
        std_grad = stats['std_gradient']
        
        if is_black_bg:
            # For black backgrounds, use lower thresholds to catch subtle edges
            # Use percentile-based approach
            grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
            grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
            grad_mag = np.sqrt(grad_x**2 + grad_y**2)
            
            # Filter out very low gradients (noise)
            non_zero_grads = grad_mag[grad_mag > mean_grad * 0.1]
            
            if len(non_zero_grads) > 0:
                low_thresh = np.percentile(non_zero_grads, 60)
                high_thresh = np.percentile(non_zero_grads, 85)
            else:
                low_thresh = max(10, mean_grad - 0.5 * std_grad)
                high_thresh = max(30, mean_grad + 0.5 * std_grad)
        else:
            # Standard approach based on image statistics
            if stats['entropy'] > 6.0:  # High complexity
                low_thresh = mean_grad
                high_thresh = mean_grad + std_grad
            else:  # Lower complexity
                low_thresh = max(50, mean_grad - 0.3 * std_grad)
                high_thresh = max(150, mean_grad + 0.8 * std_grad)
        
        # Adaptive scaling based on dynamic range
        dynamic_range = stats['dynamic_range']
        if dynamic_range < 50:  # Low contrast image
            scale_factor = 0.5
        elif dynamic_range > 200:  # High contrast image
            scale_factor = 1.5
        else:
            scale_factor = 1.0
        
        return {
            'canny_low': float(low_thresh * scale_factor),
            'canny_high': float(high_thresh * scale_factor),
            'sobel_threshold': float(mean_grad + 0.5 * std_grad),
            'laplacian_threshold': float(std_grad)
        }
    
    def _calculate_binary_thresholds(self, gray: np.ndarray, stats: Dict, is_black_bg: bool) -> Dict[str, float]:
        """Calculate optimal thresholds for binarization"""
        
        # Otsu's method
        otsu_thresh, _ = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Triangle method
        triangle_thresh = self._triangle_threshold(gray)
        
        # Adaptive based on histogram
        adaptive_thresh = self._histogram_based_threshold(gray, stats)
        
        # For black backgrounds, adjust thresholds
        if is_black_bg:
            # Lower thresholds to preserve more content
            otsu_thresh *= 0.7
            triangle_thresh *= 0.8
            adaptive_thresh *= 0.75
        
        return {
            'otsu': float(otsu_thresh),
            'triangle': float(triangle_thresh),
            'adaptive': float(adaptive_thresh),
            'mean_based': float(stats['mean_intensity'] + 0.5 * stats['std_intensity'])
        }
    
    def _calculate_background_thresholds(self, gray: np.ndarray, stats: Dict, is_black_bg: bool) -> Dict[str, float]:
        """Calculate thresholds for background removal"""
        
        if is_black_bg:
            # For black backgrounds, be more aggressive in removing dark pixels
            dark_thresh = min(30, stats['mean_intensity'] + stats['std_intensity'])
            
            # But preserve pixels that are clearly part of objects
            object_thresh = max(50, stats['mean_intensity'] + 2 * stats['std_intensity'])
        else:
            # For other backgrounds, use statistical approach
            dark_thresh = max(20, stats['mean_intensity'] - stats['std_intensity'])
            object_thresh = stats['mean_intensity'] + 0.5 * stats['std_intensity']
        
        return {
            'background_removal': float(dark_thresh),
            'object_preservation': float(object_thresh),
            'local_adaptive': float(stats['mean_intensity'] * 0.8)
        }
    
    def _calculate_alpha_thresholds(self, gray: np.ndarray, stats: Dict, complexity: float) -> Dict[str, float]:
        """Calculate thresholds for alpha channel refinement"""
        
        # Base threshold on complexity
        if complexity > 0.8:  # High complexity - be conservative
            alpha_low = 30
            alpha_high = 200
        elif complexity < 0.3:  # Low complexity - be more aggressive
            alpha_low = 50
            alpha_high = 180
        else:  # Medium complexity
            alpha_low = 40
            alpha_high = 190
        
        # Adjust based on contrast
        contrast_ratio = stats['contrast_ratio']
        if contrast_ratio < 0.3:  # Low contrast
            alpha_low *= 0.8
            alpha_high *= 1.1
        
        return {
            'alpha_low': float(alpha_low),
            'alpha_high': float(alpha_high),
            'alpha_smooth': float((alpha_low + alpha_high) / 2),
            'edge_preserve': float(alpha_high * 0.9)
        }
    
    def _triangle_threshold(self, gray: np.ndarray) -> float:
        """Calculate threshold using triangle method"""
        
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256]).flatten()
        
        # Find the maximum of the histogram
        max_idx = np.argmax(hist)
        
        # Find the point farthest from the line connecting histogram ends
        max_distance = 0
        threshold = 0
        
        for i in range(256):
            # Calculate distance from point to line
            distance = abs((hist[255] - hist[0]) * i - (255 - 0) * hist[i] + 255 * hist[0] - 0 * hist[255])
            distance /= np.sqrt((hist[255] - hist[0])**2 + (255 - 0)**2)
            
            if distance > max_distance:
                max_distance = distance
                threshold = i
        
        return float(threshold)
    
    def _histogram_based_threshold(self, gray: np.ndarray, stats: Dict) -> float:
        """Calculate threshold based on histogram analysis"""
        
        peaks = stats['histogram_peaks']
        
        if len(peaks) >= 2:
            # Find valley between first two peaks
            peak1, peak2 = sorted(peaks[:2])
            
            hist = cv2.calcHist([gray], [0], None, [256], [0, 256]).flatten()
            
            # Find minimum between peaks
            valley_region = hist[peak1:peak2+1]
            valley_idx = np.argmin(valley_region) + peak1
            
            return float(valley_idx)
        else:
            # Fallback to mean-based threshold
            return stats['mean_intensity'] + 0.5 * stats['std_intensity']
    
    def get_analysis_report(self) -> Dict:
        """Get detailed analysis report"""
        return self.analysis_results.copy() if self.analysis_results else {}


def test_adaptive_thresholds():
    """Test adaptive threshold calculation"""
    
    calculator = AdaptiveThresholdCalculator()
    
    # Create test images
    test_images = []
    
    # Black background with white objects
    black_bg = np.zeros((256, 256), dtype=np.uint8)
    cv2.circle(black_bg, (128, 128), 50, 255, -1)
    cv2.rectangle(black_bg, (50, 50), (100, 100), 180, -1)
    test_images.append(('black_background', black_bg, True))
    
    # White background with dark objects  
    white_bg = np.ones((256, 256), dtype=np.uint8) * 255
    cv2.circle(white_bg, (128, 128), 50, 50, -1)
    cv2.rectangle(white_bg, (150, 150), (200, 200), 100, -1)
    test_images.append(('white_background', white_bg, False))
    
    # Complex image with gradient
    gradient = np.zeros((256, 256), dtype=np.uint8)
    for i in range(256):
        gradient[i, :] = i
    # Add some objects
    cv2.circle(gradient, (64, 64), 30, 50, -1)
    cv2.circle(gradient, (192, 192), 30, 200, -1)
    test_images.append(('gradient_background', gradient, False))
    
    print("🔧 Testing Adaptive Threshold Calculator\n")
    
    for name, image, is_black_bg in test_images:
        print(f"📊 Testing on {name}:")
        
        thresholds = calculator.calculate_optimal_thresholds(
            image, is_black_background=is_black_bg, complexity_score=0.6
        )
        
        print(f"  Edge Detection:")
        for key, value in thresholds['edge_detection'].items():
            print(f"    {key}: {value:.1f}")
        
        print(f"  Binarization:")
        for key, value in thresholds['binarization'].items():
            print(f"    {key}: {value:.1f}")
        
        print(f"  Background Removal:")
        for key, value in thresholds['background_removal'].items():
            print(f"    {key}: {value:.1f}")
        
        # Save test result
        cv2.imwrite(f"test_{name}.png", image)
        
        print()
    
    print("✅ Adaptive threshold calculation test complete!")


if __name__ == "__main__":
    test_adaptive_thresholds()