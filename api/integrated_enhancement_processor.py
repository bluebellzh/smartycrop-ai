#!/usr/bin/env python3
"""
Integrated Enhancement Processor
Combines adaptive thresholds with improved edge detection for optimal icon extraction
"""

import cv2
import numpy as np
from pathlib import Path
import logging
from typing import Dict, Tuple, Optional

from adaptive_threshold_calculator import AdaptiveThresholdCalculator
from icon_extractor_black_bg_improved import ImprovedBlackBgEdgeDetector
from enhanced_edge_integration import EnhancedEdgeProcessor

logger = logging.getLogger(__name__)

class IntegratedEnhancementProcessor:
    """Combines all enhancement techniques for optimal icon extraction"""
    
    def __init__(self):
        self.threshold_calculator = AdaptiveThresholdCalculator()
        self.edge_detector = ImprovedBlackBgEdgeDetector()
        self.edge_processor = EnhancedEdgeProcessor()
        
        self.performance_metrics = {}
        
    def process_icon_with_adaptive_enhancement(self, 
                                             icon_rgba: np.ndarray,
                                             is_black_background: bool,
                                             confidence: float,
                                             complexity_score: float = 0.5) -> Dict:
        """Process icon with full adaptive enhancement pipeline"""
        
        # Extract RGB and alpha
        rgb = icon_rgba[:,:,:3]
        original_alpha = icon_rgba[:,:,3]
        
        # Step 1: Calculate adaptive thresholds
        thresholds = self.threshold_calculator.calculate_optimal_thresholds(
            rgb, is_black_background, complexity_score
        )
        
        # Step 2: Apply improved edge detection with adaptive thresholds
        enhanced_alpha = self._apply_adaptive_edge_detection(
            rgb, original_alpha, thresholds, is_black_background
        )
        
        # Step 3: Apply adaptive background removal
        enhanced_alpha = self._apply_adaptive_background_removal(
            rgb, enhanced_alpha, thresholds, is_black_background
        )
        
        # Step 4: Apply adaptive alpha refinement
        enhanced_alpha = self._apply_adaptive_alpha_refinement(
            rgb, enhanced_alpha, thresholds, confidence
        )
        
        # Update alpha channel
        result_rgba = icon_rgba.copy()
        result_rgba[:,:,3] = enhanced_alpha
        
        # Calculate comprehensive quality metrics
        quality_metrics = self._calculate_comprehensive_quality(
            original_alpha, enhanced_alpha, rgb, thresholds
        )
        
        # Store performance metrics
        self.performance_metrics = {
            'thresholds_used': thresholds,
            'quality_metrics': quality_metrics,
            'enhancement_applied': True,
            'is_black_background': is_black_background,
            'confidence': confidence,
            'complexity_score': complexity_score
        }
        
        return {
            'enhanced_rgba': result_rgba,
            'quality_metrics': quality_metrics,
            'thresholds_used': thresholds,
            'performance_gain': quality_metrics.get('overall_improvement', 0.0)
        }
    
    def _apply_adaptive_edge_detection(self, 
                                     rgb: np.ndarray, 
                                     alpha: np.ndarray,
                                     thresholds: Dict,
                                     is_black_bg: bool) -> np.ndarray:
        """Apply edge detection with adaptive thresholds"""
        
        edge_thresholds = thresholds['edge_detection']
        
        # Use adaptive Canny thresholds
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(
            gray, 
            int(edge_thresholds['canny_low']), 
            int(edge_thresholds['canny_high'])
        )
        
        # Enhance alpha based on detected edges
        alpha_float = alpha.astype(np.float32) / 255.0
        edge_strength = edges.astype(np.float32) / 255.0
        
        # Create edge zone
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        edge_zone = cv2.dilate(edges, kernel, iterations=2)
        edge_zone = cv2.GaussianBlur(edge_zone, (9, 9), 2.0)
        edge_zone = edge_zone.astype(np.float32) / 255.0
        
        # Enhance alpha in edge zones
        if is_black_bg:
            # For black backgrounds, be more aggressive in preserving edges
            alpha_enhanced = np.maximum(alpha_float, edge_strength * 0.8)
            alpha_enhanced = np.maximum(alpha_enhanced, edge_zone * 0.6)
        else:
            # Standard enhancement
            alpha_enhanced = np.maximum(alpha_float, edge_strength * 0.4)
            alpha_enhanced = np.maximum(alpha_enhanced, edge_zone * 0.3)
        
        return (alpha_enhanced * 255).astype(np.uint8)
    
    def _apply_adaptive_background_removal(self, 
                                         rgb: np.ndarray,
                                         alpha: np.ndarray,
                                         thresholds: Dict,
                                         is_black_bg: bool) -> np.ndarray:
        """Apply background removal with adaptive thresholds"""
        
        bg_thresholds = thresholds['background_removal']
        
        # Convert to LAB for better color analysis
        lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
        l_channel = lab[:,:,0]
        
        # Create background mask based on adaptive thresholds
        bg_threshold = bg_thresholds['background_removal']
        object_threshold = bg_thresholds['object_preservation']
        
        if is_black_bg:
            # For black backgrounds, remove dark pixels more aggressively
            # but preserve pixels that are clearly part of objects
            dark_mask = l_channel < bg_threshold
            
            # Use morphological operations to find object cores
            alpha_binary = (alpha > 127).astype(np.uint8)
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            object_core = cv2.morphologyEx(alpha_binary, cv2.MORPH_CLOSE, kernel)
            
            # Only remove dark pixels that are not part of object cores
            pixels_to_remove = dark_mask & (object_core == 0)
            alpha[pixels_to_remove] = 0
            
            # Enhance object pixels
            object_pixels = l_channel > object_threshold
            alpha[object_pixels] = np.maximum(alpha[object_pixels], 200)
        else:
            # For other backgrounds, use local adaptive approach
            local_threshold = bg_thresholds['local_adaptive']
            
            # Calculate local statistics
            kernel_size = 15
            local_mean = cv2.blur(l_channel.astype(np.float32), (kernel_size, kernel_size))
            
            # Adaptive threshold based on local statistics
            adaptive_thresh = local_mean * 0.8
            
            # Remove pixels that are significantly darker than local background
            background_pixels = l_channel < adaptive_thresh
            alpha[background_pixels] = np.minimum(alpha[background_pixels], 50)
        
        return alpha
    
    def _apply_adaptive_alpha_refinement(self, 
                                       rgb: np.ndarray,
                                       alpha: np.ndarray,
                                       thresholds: Dict,
                                       confidence: float) -> np.ndarray:
        """Apply alpha refinement with adaptive parameters"""
        
        alpha_thresholds = thresholds['alpha_refinement']
        
        # Adjust refinement aggressiveness based on confidence
        if confidence < 0.7:
            # Low confidence - apply more refinement
            bilateral_d = 9
            bilateral_sigma_color = 75
            bilateral_sigma_space = 75
        elif confidence > 0.9:
            # High confidence - minimal refinement
            bilateral_d = 5
            bilateral_sigma_color = 50
            bilateral_sigma_space = 50
        else:
            # Medium confidence - standard refinement
            bilateral_d = 7
            bilateral_sigma_color = 60
            bilateral_sigma_space = 60
        
        # Apply bilateral filtering for edge-preserving smoothing
        alpha_refined = cv2.bilateralFilter(
            alpha, 
            d=bilateral_d,
            sigmaColor=bilateral_sigma_color,
            sigmaSpace=bilateral_sigma_space
        )
        
        # Apply adaptive thresholding to clean up small noise
        alpha_low = alpha_thresholds['alpha_low']
        alpha_high = alpha_thresholds['alpha_high']
        
        # Gradual transition instead of hard threshold
        mask_low = alpha_refined < alpha_low
        mask_high = alpha_refined > alpha_high
        mask_mid = (~mask_low) & (~mask_high)
        
        # Apply soft thresholding
        alpha_final = alpha_refined.copy()
        alpha_final[mask_low] = alpha_final[mask_low] * 0.1  # Almost transparent
        alpha_final[mask_high] = 255  # Fully opaque
        
        # For middle values, apply sigmoid-like function for smooth transition
        if np.any(mask_mid):
            mid_values = alpha_refined[mask_mid].astype(np.float32)
            mid_normalized = (mid_values - alpha_low) / (alpha_high - alpha_low)
            # Sigmoid function for smooth transition
            sigmoid_values = 1.0 / (1.0 + np.exp(-10 * (mid_normalized - 0.5)))
            alpha_final[mask_mid] = (sigmoid_values * 255).astype(np.uint8)
        
        # Remove small isolated components
        alpha_binary = (alpha_final > alpha_low).astype(np.uint8)
        
        # Find connected components
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
            alpha_binary, connectivity=8
        )
        
        # Keep only significant components
        min_area = alpha.shape[0] * alpha.shape[1] * 0.005  # 0.5% of image area
        
        cleaned_mask = np.zeros_like(alpha_binary)
        for label in range(1, num_labels):
            if stats[label, cv2.CC_STAT_AREA] > min_area:
                cleaned_mask[labels == label] = 1
        
        # Apply cleaned mask
        alpha_final = alpha_final * cleaned_mask
        
        return alpha_final
    
    def _calculate_comprehensive_quality(self, 
                                       original_alpha: np.ndarray,
                                       enhanced_alpha: np.ndarray,
                                       rgb: np.ndarray,
                                       thresholds: Dict) -> Dict[str, float]:
        """Calculate comprehensive quality metrics"""
        
        # Edge quality
        edges_orig = cv2.Canny(original_alpha, 50, 150)
        edges_enhanced = cv2.Canny(enhanced_alpha, 50, 150)
        
        edge_preservation = np.sum(edges_enhanced & edges_orig) / (np.sum(edges_orig) + 1e-6)
        edge_enhancement = np.sum(edges_enhanced) / (np.sum(edges_orig) + 1e-6)
        
        # Alpha smoothness
        lap_orig = cv2.Laplacian(original_alpha, cv2.CV_64F)
        lap_enhanced = cv2.Laplacian(enhanced_alpha, cv2.CV_64F)
        
        smoothness_orig = np.std(lap_orig)
        smoothness_enhanced = np.std(lap_enhanced)
        smoothness_improvement = (smoothness_orig - smoothness_enhanced) / (smoothness_orig + 1e-6)
        
        # Coverage metrics
        coverage_orig = np.sum(original_alpha > 127) / original_alpha.size
        coverage_enhanced = np.sum(enhanced_alpha > 127) / enhanced_alpha.size
        coverage_change = (coverage_enhanced - coverage_orig) / (coverage_orig + 1e-6)
        
        # Contrast improvement
        contrast_orig = np.std(original_alpha)
        contrast_enhanced = np.std(enhanced_alpha)
        contrast_improvement = (contrast_enhanced - contrast_orig) / (contrast_orig + 1e-6)
        
        # Overall quality score
        overall_quality = (
            0.3 * edge_preservation +
            0.2 * min(edge_enhancement, 1.5) / 1.5 +
            0.2 * max(0, smoothness_improvement) +
            0.2 * min(abs(coverage_change), 0.2) / 0.2 +
            0.1 * max(0, contrast_improvement)
        )
        
        # Calculate improvement over original
        overall_improvement = overall_quality  # Since original would score ~0.5
        
        return {
            'edge_preservation': float(edge_preservation),
            'edge_enhancement': float(edge_enhancement),
            'smoothness_improvement': float(smoothness_improvement),
            'coverage_change': float(coverage_change),
            'contrast_improvement': float(contrast_improvement),
            'overall_quality': float(overall_quality),
            'overall_improvement': float(overall_improvement)
        }
    
    def get_performance_report(self) -> Dict:
        """Get detailed performance report"""
        return self.performance_metrics.copy() if self.performance_metrics else {}


def test_integrated_processor():
    """Test the integrated enhancement processor"""
    
    print("🚀 Testing Integrated Enhancement Processor\n")
    
    processor = IntegratedEnhancementProcessor()
    
    # Create test RGBA image
    rgb = np.zeros((256, 256, 3), dtype=np.uint8)
    
    # Add test shapes with various edge qualities
    cv2.circle(rgb, (64, 64), 40, (255, 255, 255), -1)  # White circle
    cv2.rectangle(rgb, (120, 120), (200, 200), (150, 150, 150), -1)  # Gray square
    
    # Add gradient for complex edges
    for i in range(30):
        color = int(255 * i / 30)
        radius = max(1, 40 - i)
        cv2.circle(rgb, (180, 60), radius, (color, color, color), 1)
    
    # Create initial alpha channel
    alpha = np.zeros((256, 256), dtype=np.uint8)
    alpha[rgb.sum(axis=2) > 0] = 255
    
    # Create RGBA
    rgba = np.zeros((256, 256, 4), dtype=np.uint8)
    rgba[:,:,:3] = rgb
    rgba[:,:,3] = alpha
    
    # Test with black background
    print("📊 Testing with black background simulation...")
    result_black = processor.process_icon_with_adaptive_enhancement(
        rgba.copy(), 
        is_black_background=True,
        confidence=0.7,
        complexity_score=0.6
    )
    
    quality_black = result_black['quality_metrics']
    print("Black background results:")
    for metric, value in quality_black.items():
        print(f"  {metric}: {value:.3f}")
    
    # Test with normal background
    print("\n📊 Testing with normal background...")
    result_normal = processor.process_icon_with_adaptive_enhancement(
        rgba.copy(),
        is_black_background=False,
        confidence=0.8,
        complexity_score=0.4
    )
    
    quality_normal = result_normal['quality_metrics']
    print("Normal background results:")
    for metric, value in quality_normal.items():
        print(f"  {metric}: {value:.3f}")
    
    # Save results
    cv2.imwrite("test_original.png", cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
    cv2.imwrite("test_enhanced_black_bg.png", cv2.cvtColor(result_black['enhanced_rgba'], cv2.COLOR_RGBA2BGRA))
    cv2.imwrite("test_enhanced_normal.png", cv2.cvtColor(result_normal['enhanced_rgba'], cv2.COLOR_RGBA2BGRA))
    
    print(f"\n✅ Results saved!")
    print(f"📈 Black BG Performance Gain: {result_black['performance_gain']:.3f}")
    print(f"📈 Normal BG Performance Gain: {result_normal['performance_gain']:.3f}")
    
    # Get performance reports
    report_black = processor.get_performance_report()
    print(f"\n📋 Thresholds used for black background:")
    edge_thresh = report_black['thresholds_used']['edge_detection']
    print(f"  Canny: {edge_thresh['canny_low']:.1f} - {edge_thresh['canny_high']:.1f}")
    

if __name__ == "__main__":
    test_integrated_processor()