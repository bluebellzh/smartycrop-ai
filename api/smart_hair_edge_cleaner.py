#!/usr/bin/env python3
"""
Smart Hair Edge Cleaner - Intelligent edge cleaning for portraits
================================================================
Uses multiple techniques to identify and remove only the unwanted edge artifacts
while preserving all important details.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict, Any
from rembg import remove, new_session

logger = logging.getLogger("SMART-HAIR-CLEANER")

class SmartHairEdgeCleaner:
    """
    Intelligently clean hair edges using a combination of traditional CV and AI.
    Designed to work on already-extracted portraits that need edge refinement.
    """
    
    def __init__(self):
        self.session = None
        self.use_ai_assistance = True
        
    def clean_hair_edges(self, image_path: str, output_path: str) -> Image.Image:
        """
        Clean hair edges using smart detection and removal.
        
        Args:
            image_path: Path to input image (can be RGB or RGBA)
            output_path: Path to save cleaned image
            
        Returns:
            Cleaned image
        """
        logger.info(f"🧠 Smart hair edge cleaning: {image_path}")
        
        # Load image
        image = Image.open(image_path)
        original_mode = image.mode
        
        # Step 1: If RGB, first do a basic extraction
        if original_mode == 'RGB':
            logger.info("Converting RGB to RGBA with AI extraction...")
            
            # Use rembg for initial extraction
            if self.session is None:
                self.session = new_session('u2net_human_seg')
            
            # Remove background
            image = remove(image, session=self.session, alpha_matting=True,
                         alpha_matting_foreground_threshold=270,
                         alpha_matting_background_threshold=0,
                         alpha_matting_erode_size=0)
            
            logger.info("Initial extraction complete")
        
        # Convert to numpy
        img_array = np.array(image)
        
        if len(img_array.shape) == 2:
            # Grayscale
            rgb = cv2.cvtColor(img_array, cv2.COLOR_GRAY2RGB)
            alpha = np.ones_like(img_array) * 255
        elif img_array.shape[2] == 3:
            # RGB without alpha
            rgb = img_array
            alpha = np.ones((img_array.shape[0], img_array.shape[1]), dtype=np.uint8) * 255
        else:
            # RGBA
            rgb = img_array[:, :, :3]
            alpha = img_array[:, :, 3]
        
        # Step 2: Smart edge detection and cleaning
        cleaned_alpha = self._smart_edge_cleaning(rgb, alpha)
        
        # Step 3: Color refinement
        cleaned_rgb = self._refine_edge_colors(rgb, cleaned_alpha, alpha)
        
        # Step 4: Final polish
        final_alpha = self._final_polish(cleaned_alpha, rgb)
        
        # Combine
        result = np.dstack((cleaned_rgb, final_alpha))
        result_image = Image.fromarray(result, 'RGBA')
        
        # Save
        result_image.save(output_path)
        logger.info(f"✅ Saved to: {output_path}")
        
        return result_image
    
    def _smart_edge_cleaning(self, rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """
        Smart edge cleaning that identifies and removes only problematic edges.
        """
        h, w = alpha.shape
        cleaned_alpha = alpha.copy()
        
        # 1. Identify hair region (top 60%)
        hair_region = np.zeros_like(alpha, dtype=bool)
        hair_region[:int(h * 0.6), :] = True
        
        # 2. Find semi-transparent edges
        edge_mask = (alpha > 20) & (alpha < 240) & hair_region
        
        # 3. Analyze color in edge regions
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Look for light-colored edges (common in halos)
        light_edges = edge_mask & (gray > 200)
        
        # 4. Check color consistency
        # Edges that have very different color from nearby solid pixels are likely artifacts
        kernel = np.ones((5, 5), np.float32) / 25
        local_avg = cv2.filter2D(gray.astype(float), -1, kernel)
        color_diff = np.abs(gray.astype(float) - local_avg)
        
        inconsistent_edges = edge_mask & (color_diff > 30)
        
        # 5. Combine detection methods
        problematic_edges = light_edges | inconsistent_edges
        
        # 6. Remove problematic edges
        cleaned_alpha[problematic_edges] = np.minimum(cleaned_alpha[problematic_edges] * 0.2, 50).astype(np.uint8)
        
        # 7. Smooth transition
        # Create gradient mask around removed edges
        gradient_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        gradient_mask = cv2.dilate(problematic_edges.astype(np.uint8), gradient_kernel, iterations=1)
        gradient_mask = gradient_mask & ~problematic_edges
        
        cleaned_alpha[gradient_mask > 0] = (cleaned_alpha[gradient_mask > 0] * 0.7).astype(np.uint8)
        
        logger.info(f"Cleaned {np.sum(problematic_edges)} edge pixels")
        
        return cleaned_alpha
    
    def _refine_edge_colors(self, rgb: np.ndarray, new_alpha: np.ndarray, 
                           old_alpha: np.ndarray) -> np.ndarray:
        """
        Refine colors in edge regions to remove contamination.
        """
        refined_rgb = rgb.copy()
        
        # Find pixels where alpha was reduced
        alpha_reduced = (old_alpha - new_alpha) > 30
        
        if np.any(alpha_reduced):
            # Darken these pixels to remove white/gray contamination
            for c in range(3):
                refined_rgb[alpha_reduced, c] = (refined_rgb[alpha_reduced, c] * 0.7).astype(np.uint8)
        
        # For semi-transparent edges, enhance contrast
        semi_transparent = (new_alpha > 50) & (new_alpha < 200)
        
        if np.any(semi_transparent):
            # Local contrast enhancement
            for c in range(3):
                channel = refined_rgb[:, :, c].astype(float)
                
                # Unsharp mask
                blurred = cv2.GaussianBlur(channel, (5, 5), 1.0)
                sharpened = channel + 0.5 * (channel - blurred)
                sharpened = np.clip(sharpened, 0, 255)
                
                refined_rgb[:, :, c] = np.where(semi_transparent, 
                                               sharpened.astype(np.uint8),
                                               refined_rgb[:, :, c])
        
        return refined_rgb
    
    def _final_polish(self, alpha: np.ndarray, rgb: np.ndarray) -> np.ndarray:
        """
        Final polish pass to ensure smooth, natural edges.
        """
        polished_alpha = alpha.copy()
        
        # 1. Edge detection
        edges = cv2.Canny(alpha, 50, 150)
        
        # 2. Create narrow smoothing zone
        smooth_kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        smooth_zone = cv2.dilate(edges, smooth_kernel, iterations=1)
        
        # 3. Apply bilateral filter for edge-preserving smoothing
        smoothed = cv2.bilateralFilter(alpha, 5, 50, 50)
        
        # 4. Blend in smooth zones only
        polished_alpha[smooth_zone > 0] = (
            alpha[smooth_zone > 0] * 0.3 + 
            smoothed[smooth_zone > 0] * 0.7
        ).astype(np.uint8)
        
        # 5. Ensure no isolated pixels
        # Remove very small components
        kernel = np.ones((3, 3), np.uint8)
        opened = cv2.morphologyEx(polished_alpha, cv2.MORPH_OPEN, kernel)
        
        # Only apply where it doesn't remove too much
        diff = polished_alpha.astype(int) - opened.astype(int)
        small_components = diff > 200  # Significant difference means it was a small component
        
        polished_alpha[small_components] = 0
        
        return polished_alpha
    
    def process_batch(self, input_files: list, output_dir: str):
        """
        Process multiple files.
        """
        import os
        
        os.makedirs(output_dir, exist_ok=True)
        
        for input_file in input_files:
            if os.path.exists(input_file):
                base_name = os.path.basename(input_file)
                name_without_ext = os.path.splitext(base_name)[0]
                output_file = os.path.join(output_dir, f"{name_without_ext}_cleaned.png")
                
                try:
                    self.clean_hair_edges(input_file, output_file)
                except Exception as e:
                    logger.error(f"Error processing {input_file}: {e}")


def main():
    """Test the smart cleaner on various inputs."""
    import os
    
    cleaner = SmartHairEdgeCleaner()
    
    # Test on your portrait
    test_files = [
        "portrait_test.png",
        "ai_refined_birefnet_recommended.png",
        "ai_refined_enhanced_rembg.png"
    ]
    
    # Create output directory
    output_dir = "smart_cleaned_output"
    os.makedirs(output_dir, exist_ok=True)
    
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"\n🔄 Processing: {test_file}")
            output_path = os.path.join(output_dir, f"{os.path.splitext(test_file)[0]}_smart_cleaned.png")
            
            try:
                result = cleaner.clean_hair_edges(test_file, output_path)
                
                # Create comparison
                original = Image.open(test_file)
                
                # Make comparison image
                width = original.width
                height = original.height
                
                comparison = Image.new('RGBA', (width * 2, height))
                comparison.paste(original.convert('RGBA') if original.mode != 'RGBA' else original, (0, 0))
                comparison.paste(result, (width, 0))
                
                comp_path = os.path.join(output_dir, f"{os.path.splitext(test_file)[0]}_comparison.png")
                comparison.save(comp_path)
                print(f"✅ Saved comparison: {comp_path}")
                
            except Exception as e:
                print(f"❌ Error: {e}")
                import traceback
                traceback.print_exc()
    
    print(f"\n✅ All files processed! Check the '{output_dir}' directory for results.")


if __name__ == "__main__":
    main()