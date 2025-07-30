#!/usr/bin/env python3
"""
Portrait Balanced Cleaner - Smart background removal with hair preservation
==========================================================================
Intelligently removes background while preserving real hair details.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict
from scipy.ndimage import gaussian_filter, binary_dilation, label
from scipy.ndimage import minimum_filter, maximum_filter
from skimage.morphology import remove_small_objects

logger = logging.getLogger("PORTRAIT-BALANCED")

class PortraitBalancedCleaner:
    """
    Balanced approach to remove background while preserving hair.
    """
    
    def __init__(self):
        # Balanced parameters
        self.background_color_threshold = 180  # Light colors are likely background
        self.saturation_threshold = 25  # Very low saturation = gray
        self.alpha_keep_threshold = 200  # Keep pixels with high alpha
        self.texture_threshold = 0.3  # Hair texture detection threshold
        
    def clean_portrait(self, image_path: str, output_path: Optional[str] = None) -> Image.Image:
        """
        Clean portrait with balanced approach.
        
        Args:
            image_path: Path to RGBA portrait
            output_path: Optional output path
            
        Returns:
            Cleaned portrait
        """
        logger.info("⚖️ Starting balanced portrait cleaning")
        
        # Load image
        image = Image.open(image_path)
        if image.mode != 'RGBA':
            raise ValueError("Input must be RGBA")
            
        img_array = np.array(image)
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        
        # Step 1: Analyze image to understand hair vs background
        hair_mask, background_mask = self._analyze_image(rgb, alpha)
        
        # Step 2: Detect real hair texture
        hair_texture_mask = self._detect_hair_texture(rgb, alpha)
        
        # Step 3: Identify background pixels to remove
        remove_mask = self._identify_background_pixels(
            rgb, alpha, hair_mask, background_mask, hair_texture_mask
        )
        
        # Step 4: Apply smart removal
        alpha_cleaned = self._smart_removal(alpha, remove_mask, hair_texture_mask)
        
        # Step 5: Post-processing
        alpha_final = self._post_process(alpha_cleaned)
        
        # Combine
        result = np.dstack((rgb, alpha_final))
        
        # Analysis
        self._analyze_results(alpha, alpha_final, hair_texture_mask)
        
        if output_path:
            Image.fromarray(result, 'RGBA').save(output_path)
            logger.info(f"Saved to: {output_path}")
            
        return Image.fromarray(result, 'RGBA')
    
    def _analyze_image(self, rgb: np.ndarray, alpha: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Analyze image to separate hair and background regions."""
        h, w = rgb.shape[:2]
        
        # Hair region (top portion + high alpha areas)
        hair_region = np.zeros((h, w), dtype=bool)
        hair_region[:int(h * 0.6), :] = True
        
        # High alpha pixels are likely foreground
        high_alpha = alpha > 200
        
        # Expand from high alpha regions
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        high_alpha_expanded = cv2.dilate(high_alpha.astype(np.uint8), kernel, iterations=2)
        
        hair_mask = hair_region & (high_alpha_expanded > 0)
        
        # Background is low alpha areas
        background_mask = alpha < 50
        
        return hair_mask, background_mask
    
    def _detect_hair_texture(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Detect real hair texture using multiple methods."""
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # 1. Gabor filters for hair-like textures
        hair_gabor = self._apply_gabor_filters(gray)
        
        # 2. Edge density (hair has many fine edges)
        edges = cv2.Canny(gray, 30, 90)
        kernel = np.ones((15, 15)) / 225
        edge_density = cv2.filter2D(edges.astype(float), -1, kernel)
        
        # 3. Local standard deviation (hair has texture variation)
        local_std = self._local_std(gray, 7)
        
        # 4. Directional coherence (hair has directional structure)
        coherence = self._directional_coherence(gray)
        
        # Combine features
        hair_score = (
            hair_gabor * 0.3 +
            edge_density * 0.2 +
            (local_std / 255.0) * 0.25 +
            coherence * 0.25
        )
        
        # Consider alpha channel
        hair_score *= (alpha > 100).astype(float)
        
        # Threshold
        hair_texture_mask = hair_score > self.texture_threshold
        
        # Clean up
        hair_texture_mask = remove_small_objects(hair_texture_mask, min_size=50)
        
        return hair_texture_mask
    
    def _apply_gabor_filters(self, gray: np.ndarray) -> np.ndarray:
        """Apply Gabor filters for hair detection."""
        responses = []
        
        for theta in np.linspace(0, np.pi, 6, endpoint=False):
            kernel = cv2.getGaborKernel(
                (21, 21), 4.0, theta, 10.0, 0.5, 0, cv2.CV_32F
            )
            response = cv2.filter2D(gray, cv2.CV_32F, kernel)
            responses.append(np.abs(response))
        
        # Maximum response
        max_response = np.max(responses, axis=0)
        
        # Normalize
        max_response = (max_response - max_response.min()) / (max_response.max() - max_response.min() + 1e-6)
        
        return max_response
    
    def _local_std(self, gray: np.ndarray, window_size: int) -> np.ndarray:
        """Calculate local standard deviation."""
        # Local mean
        kernel = np.ones((window_size, window_size)) / (window_size ** 2)
        local_mean = cv2.filter2D(gray.astype(float), -1, kernel)
        
        # Local mean of squares
        local_mean_sq = cv2.filter2D(gray.astype(float) ** 2, -1, kernel)
        
        # Local variance
        local_var = local_mean_sq - local_mean ** 2
        local_var = np.maximum(local_var, 0)
        
        # Local standard deviation
        local_std = np.sqrt(local_var)
        
        return local_std
    
    def _directional_coherence(self, gray: np.ndarray) -> np.ndarray:
        """Calculate directional coherence (how aligned gradients are)."""
        # Calculate gradients
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        
        # Calculate orientation
        orientation = np.arctan2(grad_y, grad_x)
        
        # Calculate coherence in local windows
        window_size = 9
        kernel = np.ones((window_size, window_size)) / (window_size ** 2)
        
        # Average cos and sin
        cos_avg = cv2.filter2D(np.cos(2 * orientation), -1, kernel)
        sin_avg = cv2.filter2D(np.sin(2 * orientation), -1, kernel)
        
        # Coherence measure
        coherence = np.sqrt(cos_avg ** 2 + sin_avg ** 2)
        
        return coherence
    
    def _identify_background_pixels(self, rgb: np.ndarray, alpha: np.ndarray,
                                   hair_mask: np.ndarray, background_mask: np.ndarray,
                                   hair_texture_mask: np.ndarray) -> np.ndarray:
        """Identify background pixels to remove."""
        remove_mask = np.zeros(rgb.shape[:2], dtype=bool)
        
        # Convert to various color spaces
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        
        # 1. Light gray pixels in hair region (but not textured hair)
        light_gray = gray > self.background_color_threshold
        low_saturation = hsv[:, :, 1] < self.saturation_threshold
        
        gray_background = light_gray & low_saturation & hair_mask & ~hair_texture_mask
        remove_mask |= gray_background
        
        # 2. Semi-transparent light pixels
        semi_transparent = (alpha > 30) & (alpha < 150)
        light_semi = semi_transparent & (gray > 160) & ~hair_texture_mask
        remove_mask |= light_semi
        
        # 3. Isolated light pixels surrounded by transparency
        for y in range(1, rgb.shape[0] - 1):
            for x in range(1, rgb.shape[1] - 1):
                if alpha[y, x] > 50 and gray[y, x] > 180:
                    # Check neighbors
                    neighbors = alpha[y-1:y+2, x-1:x+2]
                    if np.mean(neighbors) < 100:  # Surrounded by low alpha
                        remove_mask[y, x] = True
        
        # Don't remove high alpha pixels unless very confident
        high_alpha_protection = alpha > self.alpha_keep_threshold
        remove_mask &= ~high_alpha_protection
        
        logger.info(f"Identified {np.sum(remove_mask):,} pixels for removal")
        
        return remove_mask
    
    def _smart_removal(self, alpha: np.ndarray, remove_mask: np.ndarray,
                      hair_texture_mask: np.ndarray) -> np.ndarray:
        """Apply smart removal preserving hair texture."""
        alpha_cleaned = alpha.copy()
        
        # Direct removal for clear background
        alpha_cleaned[remove_mask] = 0
        
        # For pixels near hair texture, be more conservative
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        hair_texture_dilated = cv2.dilate(hair_texture_mask.astype(np.uint8), kernel, iterations=2)
        
        # Near hair texture, only remove if very confident
        near_hair = (hair_texture_dilated > 0) & ~hair_texture_mask
        conservative_remove = remove_mask & near_hair & (alpha < 100)
        
        # Restore some pixels near hair
        restore_mask = near_hair & remove_mask & (alpha >= 100)
        alpha_cleaned[restore_mask] = alpha[restore_mask]
        
        return alpha_cleaned
    
    def _post_process(self, alpha: np.ndarray) -> np.ndarray:
        """Post-process to clean up results."""
        # Remove small isolated components
        binary = alpha > 50
        labeled, num_features = label(binary)
        
        # Keep only significant components
        min_size = 200
        alpha_final = np.zeros_like(alpha)
        
        sizes = []
        for i in range(1, num_features + 1):
            component_mask = labeled == i
            size = np.sum(component_mask)
            sizes.append(size)
            
            if size >= min_size:
                alpha_final[component_mask] = alpha[component_mask]
        
        # Gentle edge smoothing
        edges = cv2.Canny(alpha_final, 100, 200)
        edge_region = cv2.dilate(edges, np.ones((3, 3), np.uint8))
        
        blurred = cv2.GaussianBlur(alpha_final, (5, 5), 1)
        alpha_final[edge_region > 0] = (
            0.8 * alpha_final[edge_region > 0] + 
            0.2 * blurred[edge_region > 0]
        )
        
        return alpha_final
    
    def _analyze_results(self, original_alpha: np.ndarray, cleaned_alpha: np.ndarray,
                        hair_texture_mask: np.ndarray):
        """Analyze cleaning results."""
        pixels_removed = np.sum((original_alpha > 0) & (cleaned_alpha == 0))
        hair_pixels_removed = np.sum((original_alpha > 0) & (cleaned_alpha == 0) & hair_texture_mask)
        
        total_pixels = np.sum(original_alpha > 0)
        total_hair_pixels = np.sum(hair_texture_mask)
        
        logger.info(f"📊 Cleaning Statistics:")
        logger.info(f"  - Total pixels removed: {pixels_removed:,} ({pixels_removed/total_pixels*100:.1f}%)")
        logger.info(f"  - Hair pixels removed: {hair_pixels_removed:,} ({hair_pixels_removed/total_hair_pixels*100:.1f}% of detected hair)")
        logger.info(f"  - Background pixels removed: {pixels_removed - hair_pixels_removed:,}")


def create_detailed_comparison(image_path: str):
    """Create detailed comparison showing hair preservation."""
    import matplotlib.pyplot as plt
    
    # Load original
    original = Image.open(image_path)
    
    # Clean
    cleaner = PortraitBalancedCleaner()
    result = cleaner.clean_portrait(image_path)
    
    # Save
    output_path = "hair_refinement_output/portrait_balanced.png"
    result.save(output_path)
    print(f"✅ Saved to: {output_path}")
    
    # Create comparison figure
    fig = plt.figure(figsize=(20, 12))
    
    # Original and result
    ax1 = plt.subplot(2, 4, 1)
    ax1.imshow(original)
    ax1.set_title("Original", fontsize=14)
    ax1.axis('off')
    
    ax2 = plt.subplot(2, 4, 2)
    ax2.imshow(result)
    ax2.set_title("Balanced Cleaned", fontsize=14)
    ax2.axis('off')
    
    # Alpha channels
    orig_alpha = np.array(original.split()[3])
    new_alpha = np.array(result.split()[3])
    
    ax3 = plt.subplot(2, 4, 3)
    ax3.imshow(orig_alpha, cmap='gray')
    ax3.set_title("Original Alpha", fontsize=14)
    ax3.axis('off')
    
    ax4 = plt.subplot(2, 4, 4)
    ax4.imshow(new_alpha, cmap='gray')
    ax4.set_title("Cleaned Alpha", fontsize=14)
    ax4.axis('off')
    
    # Hair detail comparison
    h, w = original.size[1], original.size[0]
    crop = (w//3, 0, 2*w//3, h//3)
    
    # Create checkered background
    checker_size = 10
    ch, cw = h//3, w//3
    checkers = np.zeros((ch, cw, 3), dtype=np.uint8)
    for i in range(0, ch, checker_size * 2):
        for j in range(0, cw, checker_size * 2):
            checkers[i:i+checker_size, j:j+checker_size] = 220
            checkers[i+checker_size:i+2*checker_size, j+checker_size:j+2*checker_size] = 220
    
    # Composite function
    def composite(img, bg, crop_box):
        cropped = img.crop(crop_box)
        img_array = np.array(cropped)
        alpha = img_array[:, :, 3:4] / 255.0
        rgb = img_array[:, :, :3]
        return (bg * (1 - alpha) + rgb * alpha).astype(np.uint8)
    
    ax5 = plt.subplot(2, 4, 5)
    ax5.imshow(composite(original, checkers, crop))
    ax5.set_title("Original Hair Detail", fontsize=12)
    ax5.axis('off')
    
    ax6 = plt.subplot(2, 4, 6)
    ax6.imshow(composite(result, checkers, crop))
    ax6.set_title("Cleaned Hair Detail", fontsize=12)
    ax6.axis('off')
    
    # Show what was removed
    removed_mask = (orig_alpha > 0) & (new_alpha == 0)
    ax7 = plt.subplot(2, 4, 7)
    removed_crop = removed_mask[crop[1]:crop[3], crop[0]:crop[2]]
    ax7.imshow(removed_crop, cmap='Reds')
    ax7.set_title("Removed Pixels (Red)", fontsize=12)
    ax7.axis('off')
    
    # Show preserved hair
    preserved_mask = (orig_alpha > 100) & (new_alpha > 100)
    ax8 = plt.subplot(2, 4, 8)
    preserved_crop = preserved_mask[crop[1]:crop[3], crop[0]:crop[2]]
    ax8.imshow(preserved_crop, cmap='Greens')
    ax8.set_title("Preserved Hair (Green)", fontsize=12)
    ax8.axis('off')
    
    plt.tight_layout()
    comparison_path = "hair_refinement_output/balanced_comparison.png"
    plt.savefig(comparison_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Detailed comparison saved to: {comparison_path}")
    
    return result


if __name__ == "__main__":
    import sys
    
    test_image = "background_cleaner_output/1_original.png"
    
    if len(sys.argv) > 1:
        test_image = sys.argv[1]
    
    try:
        result = create_detailed_comparison(test_image)
        print("\n⚖️ Balanced cleaning complete!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()