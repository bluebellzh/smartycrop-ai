#!/usr/bin/env python3
"""
Integration module for enhanced edge detection in icon extraction
"""

import cv2
import numpy as np
from pathlib import Path
import logging
from typing import Dict, Tuple, Optional
from icon_extractor_black_bg_improved import ImprovedBlackBgEdgeDetector

logger = logging.getLogger(__name__)

class EnhancedEdgeProcessor:
    """Integrates improved edge detection into the extraction pipeline"""
    
    def __init__(self):
        self.edge_detector = ImprovedBlackBgEdgeDetector()
        self.quality_metrics = {}
        
    def enhance_extraction_with_improved_edges(self, 
                                             icon_rgba: np.ndarray,
                                             is_black_background: bool,
                                             confidence: float) -> np.ndarray:
        """Enhance icon extraction using improved edge detection"""
        
        # Extract current alpha
        current_alpha = icon_rgba[:,:,3]
        rgb = icon_rgba[:,:,:3]
        
        # Get enhanced alpha using improved edge detection
        enhanced_alpha = self.edge_detector.create_edge_enhanced_alpha(
            rgb, current_alpha, is_black_background
        )
        
        # Apply additional refinements for black backgrounds
        if is_black_background:
            enhanced_alpha = self._refine_black_bg_alpha(rgb, enhanced_alpha)
        
        # Update alpha channel
        icon_rgba[:,:,3] = enhanced_alpha
        
        # Calculate and store quality metrics
        self.quality_metrics = self._calculate_quality_metrics(enhanced_alpha, current_alpha)
        
        return icon_rgba
    
    def _refine_black_bg_alpha(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Additional refinements specifically for black backgrounds"""
        
        # Convert to LAB for perceptual color analysis
        lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
        l_channel = lab[:,:,0]
        
        # Create mask for very dark regions
        dark_mask = l_channel < 30
        
        # Use color clustering to identify icon vs background
        # Reshape for clustering
        pixels = rgb.reshape(-1, 3)
        alpha_flat = alpha.flatten()
        
        # Weight pixels by current alpha
        weights = alpha_flat / 255.0
        
        # Simple clustering (use sklearn if available, otherwise basic method)
        try:
            from sklearn.cluster import KMeans
            kmeans = KMeans(n_clusters=2, random_state=42, n_init=10)
            
            # Fit on pixels with significant alpha
            significant_pixels = pixels[alpha_flat > 50]
            if len(significant_pixels) > 100:
                kmeans.fit(significant_pixels)
                
                # Predict for all pixels
                labels = kmeans.predict(pixels).reshape(alpha.shape)
                
                # Determine which cluster is background (darker one)
                cluster_brightness = [
                    np.mean(l_channel[labels == i]) for i in range(2)
                ]
                bg_label = 0 if cluster_brightness[0] < cluster_brightness[1] else 1
                
                # Reduce alpha for background cluster pixels in dark regions
                bg_pixels = (labels == bg_label) & dark_mask
                alpha[bg_pixels] = np.minimum(alpha[bg_pixels], 50)
        except ImportError:
            # Fallback: use simple threshold-based method
            # Pixels that are both dark and have low initial alpha are likely background
            bg_pixels = dark_mask & (alpha < 100)
            alpha[bg_pixels] = np.minimum(alpha[bg_pixels], 30)
        
        # Edge-aware smoothing
        alpha = cv2.bilateralFilter(alpha, d=9, sigmaColor=75, sigmaSpace=75)
        
        return alpha
    
    def _calculate_quality_metrics(self, enhanced_alpha: np.ndarray, 
                                  original_alpha: np.ndarray) -> Dict[str, float]:
        """Calculate quality metrics for the enhancement"""
        
        # Edge preservation metric
        edges_original = cv2.Canny(original_alpha, 50, 150)
        edges_enhanced = cv2.Canny(enhanced_alpha, 50, 150)
        
        edge_preservation = np.sum(edges_enhanced & edges_original) / (np.sum(edges_original) + 1e-6)
        
        # Edge enhancement metric
        edge_enhancement = np.sum(edges_enhanced) / (np.sum(edges_original) + 1e-6)
        
        # Smoothness metric (lower is smoother)
        laplacian = cv2.Laplacian(enhanced_alpha, cv2.CV_64F)
        smoothness = 1.0 / (1.0 + np.std(laplacian))
        
        # Coverage metric
        coverage = np.sum(enhanced_alpha > 127) / enhanced_alpha.size
        
        return {
            'edge_preservation': float(edge_preservation),
            'edge_enhancement': float(edge_enhancement),
            'smoothness': float(smoothness),
            'coverage': float(coverage),
            'overall_quality': float(
                0.3 * edge_preservation + 
                0.2 * min(edge_enhancement, 1.5) / 1.5 +
                0.3 * smoothness +
                0.2 * coverage
            )
        }
    
    def get_quality_report(self) -> Dict[str, float]:
        """Get the quality metrics from the last processing"""
        return self.quality_metrics


def integrate_improved_edge_detection():
    """Example of how to integrate the improved edge detection"""
    
    # This would be integrated into the existing PureAIIconExtractor
    # In the _apply_enhanced_post_processing method
    
    processor = EnhancedEdgeProcessor()
    
    # Example integration point (pseudo-code):
    """
    def _apply_enhanced_post_processing(self, icon_rgba, is_black_background, confidence):
        # ... existing code ...
        
        # NEW: Apply improved edge detection
        if self.use_improved_edges:  # Add this as a configuration option
            processor = EnhancedEdgeProcessor()
            icon_rgba = processor.enhance_extraction_with_improved_edges(
                icon_rgba, is_black_background, confidence
            )
            
            # Log quality metrics
            metrics = processor.get_quality_report()
            logger.info(f"Edge enhancement metrics: {metrics}")
        
        # ... rest of existing code ...
    """
    
    print("Improved edge detection integration module ready!")
    print("Add 'use_improved_edges=True' parameter to enable in PureAIIconExtractor")


# Patch function to add to PureAIIconExtractor
def patch_enhanced_post_processing(extractor_instance):
    """Monkey patch to add improved edge detection to existing extractor"""
    
    # Store original method
    original_method = extractor_instance._apply_enhanced_post_processing
    processor = EnhancedEdgeProcessor()
    
    def patched_method(icon_rgba, is_black_background, confidence):
        # Call original method first
        icon_rgba = original_method(icon_rgba, is_black_background, confidence)
        
        # Apply improved edge detection
        icon_rgba = processor.enhance_extraction_with_improved_edges(
            icon_rgba, is_black_background, confidence
        )
        
        return icon_rgba
    
    # Replace method
    extractor_instance._apply_enhanced_post_processing = patched_method
    
    return extractor_instance


if __name__ == "__main__":
    integrate_improved_edge_detection()