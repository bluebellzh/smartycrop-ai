#!/usr/bin/env python3
"""
Portrait Final Optimizer - Ultimate hair cleaning solution
=========================================================
Combines all techniques for perfect portrait extraction.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional
from scipy.ndimage import gaussian_filter, binary_dilation, binary_erosion
from scipy.ndimage import binary_fill_holes

logger = logging.getLogger("PORTRAIT-FINAL")

class PortraitFinalOptimizer:
    """
    Final optimization for perfect portrait extraction.
    Removes ALL background artifacts and creates clean edges.
    """
    
    def __init__(self):
        self.aggressive_mode = True
        self.edge_feather = 2
        self.min_alpha_threshold = 240  # Very high threshold
        
    def optimize_portrait(self, image_path: str) -> Image.Image:
        """
        Apply final optimization to portrait.
        
        Args:
            image_path: Path to RGBA portrait
            
        Returns:
            Optimized portrait
        """
        logger.info("🎯 Starting final portrait optimization")
        
        # Load image
        image = Image.open(image_path)
        img_array = np.array(image)
        
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA")
            
        rgb = img_array[:, :, :3]
        alpha = img_array[:, :, 3]
        
        # Step 1: Create clean mask with high threshold
        clean_mask = self._create_clean_mask(alpha)
        
        # Step 2: Remove ALL semi-transparent pixels aggressively
        alpha_hard = self._apply_hard_cutoff(alpha, clean_mask)
        
        # Step 3: Fill internal gaps
        alpha_filled = self._fill_all_gaps(alpha_hard)
        
        # Step 4: Smooth edges minimally
        alpha_smooth = self._minimal_edge_smoothing(alpha_filled)
        
        # Step 5: Ensure pure white background
        result_rgb = self._ensure_white_background(rgb, alpha_smooth)
        
        # Combine
        result = np.dstack((result_rgb, alpha_smooth))
        
        logger.info("✅ Final optimization complete")
        return Image.fromarray(result, 'RGBA')
    
    def _create_clean_mask(self, alpha: np.ndarray) -> np.ndarray:
        """Create very clean mask with high standards."""
        # Only keep very opaque pixels
        mask = alpha > self.min_alpha_threshold
        
        # Remove small components
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, kernel)
        
        # Fill holes
        mask = binary_fill_holes(mask)
        
        return mask.astype(bool)
    
    def _apply_hard_cutoff(self, alpha: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Apply hard cutoff - no semi-transparent pixels."""
        alpha_hard = np.zeros_like(alpha)
        alpha_hard[mask] = 255
        
        # Expand mask slightly to catch edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        mask_expanded = cv2.dilate(mask.astype(np.uint8), kernel, iterations=1)
        
        # For expanded region, use high threshold
        expanded_only = mask_expanded & ~mask.astype(np.uint8)
        alpha_hard[expanded_only > 0] = np.where(
            alpha[expanded_only > 0] > 200, 255, 0
        )
        
        return alpha_hard
    
    def _fill_all_gaps(self, alpha: np.ndarray) -> np.ndarray:
        """Fill ALL internal gaps."""
        # Get largest component
        binary = alpha > 128
        
        # Label components
        num_labels, labels = cv2.connectedComponents(binary.astype(np.uint8))
        
        # Keep only largest component
        if num_labels > 1:
            # Find largest component (excluding background)
            component_sizes = []
            for i in range(1, num_labels):
                size = np.sum(labels == i)
                component_sizes.append((size, i))
            
            if component_sizes:
                component_sizes.sort(reverse=True)
                largest_label = component_sizes[0][1]
                
                # Create mask with only largest component
                largest_mask = labels == largest_label
                
                # Fill holes in this component
                filled = binary_fill_holes(largest_mask)
                
                return filled.astype(np.uint8) * 255
        
        return alpha
    
    def _minimal_edge_smoothing(self, alpha: np.ndarray) -> np.ndarray:
        """Apply minimal edge smoothing for anti-aliasing."""
        # Detect edges
        edges = cv2.Canny(alpha, 128, 255)
        
        # Very small dilation
        kernel = np.ones((self.edge_feather, self.edge_feather), np.uint8)
        edge_region = cv2.dilate(edges, kernel, iterations=1)
        
        # Apply minimal Gaussian blur
        alpha_smooth = alpha.copy()
        blurred = cv2.GaussianBlur(alpha, (3, 3), 0.5)
        
        # Blend only at immediate edges
        alpha_smooth[edge_region > 0] = blurred[edge_region > 0]
        
        return alpha_smooth
    
    def _ensure_white_background(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Ensure pure white background."""
        result = np.ones_like(rgb) * 255  # Start with white
        
        # Copy only opaque pixels
        opaque_mask = alpha > 250
        result[opaque_mask] = rgb[opaque_mask]
        
        # For edge pixels, blend with white
        edge_mask = (alpha > 0) & (alpha <= 250)
        if np.any(edge_mask):
            alpha_norm = alpha[edge_mask] / 255.0
            result[edge_mask] = (
                rgb[edge_mask] * alpha_norm[:, np.newaxis] +
                255 * (1 - alpha_norm[:, np.newaxis])
            ).astype(np.uint8)
        
        return result


def create_final_comparison(original_path: str, cleaned_path: str):
    """Create comparison visualization."""
    import matplotlib.pyplot as plt
    
    original = Image.open(original_path)
    optimizer = PortraitFinalOptimizer()
    final = optimizer.optimize_portrait(original_path)
    
    # Save final result
    final_path = "hair_refinement_output/portrait_final.png"
    final.save(final_path)
    logger.info(f"Saved final result to: {final_path}")
    
    # Create comparison
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    axes[0].imshow(original)
    axes[0].set_title("Original AI Extraction", fontsize=14)
    axes[0].axis('off')
    
    # Load previous attempt if exists
    try:
        deep_cleaned = Image.open(cleaned_path)
        axes[1].imshow(deep_cleaned)
        axes[1].set_title("Deep Cleaned", fontsize=14)
    except:
        axes[1].text(0.5, 0.5, "Not Available", ha='center', va='center')
        axes[1].set_title("Previous Attempt", fontsize=14)
    axes[1].axis('off')
    
    axes[2].imshow(final)
    axes[2].set_title("Final Optimized", fontsize=14)
    axes[2].axis('off')
    
    plt.tight_layout()
    comparison_path = "hair_refinement_output/final_comparison.png"
    plt.savefig(comparison_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    
    print(f"✅ Comparison saved to: {comparison_path}")
    
    # Create detail comparison
    fig2, axes2 = plt.subplots(1, 2, figsize=(12, 6))
    
    # Show alpha channels
    orig_alpha = np.array(original.split()[3])
    final_alpha = np.array(final.split()[3])
    
    axes2[0].imshow(orig_alpha, cmap='gray')
    axes2[0].set_title("Original Alpha Channel", fontsize=14)
    axes2[0].axis('off')
    
    axes2[1].imshow(final_alpha, cmap='gray')
    axes2[1].set_title("Final Alpha (Clean)", fontsize=14)
    axes2[1].axis('off')
    
    plt.tight_layout()
    alpha_path = "hair_refinement_output/alpha_comparison.png"
    plt.savefig(alpha_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Alpha comparison saved to: {alpha_path}")
    
    return final


if __name__ == "__main__":
    import sys
    
    # Test with the problematic image
    test_image = "background_cleaner_output/1_original.png"
    cleaned_image = "hair_refinement_output/deep_cleaned.png"
    
    if len(sys.argv) > 1:
        test_image = sys.argv[1]
    
    try:
        final_result = create_final_comparison(test_image, cleaned_image)
        print("\n✨ Final optimization complete!")
        print("Check hair_refinement_output/portrait_final.png for the result")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()