#!/usr/bin/env python3
"""
Portrait Smart Cleaner - Intelligent background removal with face protection
==========================================================================
Only removes background in hair regions while protecting face and body.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict
from scipy.ndimage import gaussian_filter, binary_dilation, label
from scipy.ndimage import binary_fill_holes
from skimage.morphology import remove_small_objects

logger = logging.getLogger("SMART-CLEANER")

class PortraitSmartCleaner:
    """
    Smart cleaner that protects face/body while removing hair background.
    """
    
    def __init__(self):
        # Parameters
        self.face_protection_expand = 50  # Pixels to expand face protection
        self.hair_region_only = True      # Only process hair regions
        self.min_face_size = 10000        # Minimum face region size
        self.background_threshold = 160   # Gray threshold for background
        
    def smart_clean(self, image_path: str, output_path: Optional[str] = None) -> Image.Image:
        """
        Smart clean portrait - remove background only from hair.
        
        Args:
            image_path: Path to RGBA portrait
            output_path: Optional output path
            
        Returns:
            Cleaned portrait
        """
        logger.info("🧠 Starting smart portrait cleaning")
        
        # Load image
        image = Image.open(image_path)
        if image.mode != 'RGBA':
            raise ValueError("Input must be RGBA")
            
        img_array = np.array(image)
        rgb = img_array[:, :, :3].copy()
        alpha = img_array[:, :, 3].copy()
        
        # Step 1: Detect and protect face/body regions
        face_mask, body_mask = self._detect_face_and_body(rgb, alpha)
        protected_region = face_mask | body_mask
        
        # Step 2: Define hair region (excluding face/body)
        hair_region = self._define_hair_region(rgb, alpha, protected_region)
        
        # Step 3: Find background pixels ONLY in hair region
        background_mask = self._find_hair_background(rgb, alpha, hair_region)
        
        # Step 4: Remove background while protecting face/body
        alpha_cleaned = self._remove_background_smart(
            alpha, background_mask, protected_region
        )
        
        # Step 5: Final cleanup
        alpha_final = self._final_cleanup(alpha_cleaned, protected_region)
        
        # Combine
        result = np.dstack((rgb, alpha_final))
        
        # Report
        pixels_removed = np.sum((alpha > 0) & (alpha_final == 0))
        face_pixels_removed = np.sum((alpha > 0) & (alpha_final == 0) & face_mask)
        logger.info(f"✅ Removed {pixels_removed:,} pixels ({face_pixels_removed} from face - should be 0!)")
        
        if output_path:
            Image.fromarray(result, 'RGBA').save(output_path)
            logger.info(f"Saved to: {output_path}")
            
        return Image.fromarray(result, 'RGBA')
    
    def _detect_face_and_body(self, rgb: np.ndarray, alpha: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Detect face and body regions to protect."""
        h, w = rgb.shape[:2]
        
        # Method 1: Skin tone detection
        skin_mask = self._detect_skin_tones(rgb)
        
        # Method 2: Central region with high alpha (likely face/body)
        center_y, center_x = h // 2, w // 2
        
        # Face region (upper-middle area)
        face_mask = np.zeros((h, w), dtype=bool)
        face_y1 = int(h * 0.15)  # Start from 15% height
        face_y2 = int(h * 0.55)  # End at 55% height
        face_x1 = int(w * 0.25)  # 25% from left
        face_x2 = int(w * 0.75)  # 75% from left
        
        # High alpha in face region
        face_candidate = np.zeros((h, w), dtype=bool)
        face_candidate[face_y1:face_y2, face_x1:face_x2] = True
        face_mask = face_candidate & (alpha > 200)
        
        # Expand face mask to include nearby high-alpha regions
        if np.any(face_mask):
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
            face_expanded = cv2.dilate(face_mask.astype(np.uint8), kernel, iterations=2)
            face_mask = (face_expanded > 0) & (alpha > 150)
        
        # Include skin tone areas
        face_mask |= skin_mask & (alpha > 100)
        
        # Body region (lower area with high alpha)
        body_mask = np.zeros((h, w), dtype=bool)
        body_mask[int(h * 0.4):, :] = True  # Lower 60%
        body_mask &= (alpha > 200)
        
        # Protect extra margin around face
        if np.any(face_mask):
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, 
                                             (self.face_protection_expand, 
                                              self.face_protection_expand))
            face_mask = cv2.dilate(face_mask.astype(np.uint8), kernel, iterations=1) > 0
        
        logger.info(f"Protected regions - Face: {np.sum(face_mask):,} pixels, Body: {np.sum(body_mask):,} pixels")
        
        return face_mask, body_mask
    
    def _detect_skin_tones(self, rgb: np.ndarray) -> np.ndarray:
        """Detect skin tone regions."""
        # Convert to YCrCb
        ycrcb = cv2.cvtColor(rgb, cv2.COLOR_RGB2YCrCb)
        
        # Skin color range
        lower_skin = np.array([0, 133, 77], dtype=np.uint8)
        upper_skin = np.array([255, 173, 127], dtype=np.uint8)
        
        # Create mask
        skin_mask = cv2.inRange(ycrcb, lower_skin, upper_skin)
        
        # Also check HSV for better skin detection
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        
        # Skin in HSV (hue range for skin)
        lower_hsv = np.array([0, 20, 70], dtype=np.uint8)
        upper_hsv = np.array([20, 150, 255], dtype=np.uint8)
        skin_hsv = cv2.inRange(hsv, lower_hsv, upper_hsv)
        
        # Combine both
        skin_combined = skin_mask | skin_hsv
        
        # Clean up
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        skin_cleaned = cv2.morphologyEx(skin_combined, cv2.MORPH_OPEN, kernel)
        skin_cleaned = cv2.morphologyEx(skin_cleaned, cv2.MORPH_CLOSE, kernel)
        
        # Keep only significant regions
        skin_cleaned = remove_small_objects(skin_cleaned > 0, min_size=500)
        
        return skin_cleaned
    
    def _define_hair_region(self, rgb: np.ndarray, alpha: np.ndarray, 
                           protected_region: np.ndarray) -> np.ndarray:
        """Define hair region excluding protected areas."""
        h, w = rgb.shape[:2]
        
        # Hair is typically in upper region
        hair_region = np.zeros((h, w), dtype=bool)
        hair_region[:int(h * 0.65), :] = True
        
        # Exclude protected regions
        hair_region &= ~protected_region
        
        # Include areas with semi-transparent pixels (likely hair edges)
        semi_transparent = (alpha > 50) & (alpha < 200)
        hair_candidates = semi_transparent & ~protected_region
        
        # Expand from hair candidates
        if np.any(hair_candidates):
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
            hair_expanded = cv2.dilate(hair_candidates.astype(np.uint8), kernel, iterations=2)
            hair_region |= (hair_expanded > 0) & ~protected_region
        
        logger.info(f"Hair region: {np.sum(hair_region):,} pixels")
        
        return hair_region
    
    def _find_hair_background(self, rgb: np.ndarray, alpha: np.ndarray, 
                             hair_region: np.ndarray) -> np.ndarray:
        """Find background pixels only within hair region."""
        background_mask = np.zeros(rgb.shape[:2], dtype=bool)
        
        # Convert to grayscale
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        
        # Only look for background in hair region
        within_hair = hair_region
        
        # 1. Light gray pixels
        light_pixels = (gray > self.background_threshold) & within_hair
        background_mask |= light_pixels
        
        # 2. Low saturation (grayish)
        low_saturation = (hsv[:, :, 1] < 30) & within_hair
        background_mask |= low_saturation
        
        # 3. Semi-transparent light pixels
        semi_transparent = (alpha > 30) & (alpha < 180)
        light_semi = semi_transparent & (gray > 140) & within_hair
        background_mask |= light_semi
        
        # 4. Very specific gray detection
        r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        
        # Gray pixels have similar RGB values
        max_channel = np.maximum(np.maximum(r, g), b)
        min_channel = np.minimum(np.minimum(r, g), b)
        channel_diff = max_channel - min_channel
        
        # Low channel difference = gray
        gray_pixels = (channel_diff < 20) & (gray > 130) & within_hair
        background_mask |= gray_pixels
        
        # 5. Known background colors (whitish/grayish)
        for gray_level in [170, 180, 190, 200, 210, 220, 230]:
            near_gray = (np.abs(gray - gray_level) < 15) & within_hair
            background_mask |= near_gray
        
        logger.info(f"Found {np.sum(background_mask):,} background pixels in hair")
        
        return background_mask
    
    def _remove_background_smart(self, alpha: np.ndarray, background_mask: np.ndarray,
                                protected_region: np.ndarray) -> np.ndarray:
        """Remove background while protecting face/body."""
        alpha_cleaned = alpha.copy()
        
        # Double-check: never remove from protected regions
        safe_to_remove = background_mask & ~protected_region
        
        # Remove background pixels
        alpha_cleaned[safe_to_remove] = 0
        
        # For pixels near removed areas, be conservative
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        removed_dilated = cv2.dilate(safe_to_remove.astype(np.uint8), kernel, iterations=1)
        
        # Near removed pixels, only remove if very light and not protected
        near_removed = (removed_dilated > 0) & ~safe_to_remove & ~protected_region
        very_light = near_removed & (alpha < 100)
        alpha_cleaned[very_light] = 0
        
        return alpha_cleaned
    
    def _final_cleanup(self, alpha: np.ndarray, protected_region: np.ndarray) -> np.ndarray:
        """Final cleanup while protecting face/body."""
        # Remove small fragments not connected to main body
        binary = alpha > 50
        
        # Label components
        labeled, num_features = label(binary)
        
        # Find component containing protected regions
        protected_labels = set()
        for i in range(1, num_features + 1):
            if np.any(protected_region & (labeled == i)):
                protected_labels.add(i)
        
        # Keep protected components and large components
        alpha_final = np.zeros_like(alpha)
        for i in range(1, num_features + 1):
            component_mask = labeled == i
            size = np.sum(component_mask)
            
            if i in protected_labels or size > 500:
                alpha_final[component_mask] = alpha[component_mask]
        
        # Gentle edge smoothing
        edges = cv2.Canny(alpha_final, 100, 200)
        edge_region = cv2.dilate(edges, np.ones((3, 3), np.uint8))
        
        blurred = cv2.GaussianBlur(alpha_final, (3, 3), 1)
        alpha_final[edge_region > 0] = (
            0.8 * alpha_final[edge_region > 0] + 
            0.2 * blurred[edge_region > 0]
        )
        
        return alpha_final


def create_smart_comparison(image_path: str):
    """Test smart cleaning with visualization."""
    import matplotlib.pyplot as plt
    
    # Load original
    original = Image.open(image_path)
    
    # Process
    cleaner = PortraitSmartCleaner()
    result = cleaner.smart_clean(image_path)
    
    # Save
    output_path = "hair_refinement_output/portrait_smart_cleaned.png"
    result.save(output_path)
    print(f"✅ Saved to: {output_path}")
    
    # Create visualization showing protection areas
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    # Original and result
    axes[0, 0].imshow(original)
    axes[0, 0].set_title("Original", fontsize=14)
    axes[0, 0].axis('off')
    
    axes[0, 1].imshow(result)
    axes[0, 1].set_title("Smart Cleaned (Face Protected)", fontsize=14)
    axes[0, 1].axis('off')
    
    # Show protection visualization
    img_array = np.array(original)
    rgb = img_array[:, :, :3]
    alpha = img_array[:, :, 3]
    
    # Detect protected regions
    face_mask, body_mask = cleaner._detect_face_and_body(rgb, alpha)
    protected = face_mask | body_mask
    
    # Show protected regions
    protection_vis = rgb.copy()
    protection_vis[protected] = protection_vis[protected] * 0.5 + np.array([0, 255, 0]) * 0.5
    
    axes[0, 2].imshow(protection_vis.astype(np.uint8))
    axes[0, 2].set_title("Protected Regions (Green)", fontsize=14)
    axes[0, 2].axis('off')
    
    # Show on checkered background
    checker_size = 20
    h, w = original.size[1], original.size[0]
    checkers = np.zeros((h, w, 3), dtype=np.uint8)
    
    for i in range(0, h, checker_size * 2):
        for j in range(0, w, checker_size * 2):
            checkers[i:i+checker_size, j:j+checker_size] = 220
            checkers[i+checker_size:i+2*checker_size, j+checker_size:j+2*checker_size] = 220
    
    def composite(img):
        img_array = np.array(img)
        alpha = img_array[:, :, 3:4] / 255.0
        rgb = img_array[:, :, :3]
        return (checkers * (1 - alpha) + rgb * alpha).astype(np.uint8)
    
    axes[1, 0].imshow(composite(original))
    axes[1, 0].set_title("Original on Checkers", fontsize=12)
    axes[1, 0].axis('off')
    
    axes[1, 1].imshow(composite(result))
    axes[1, 1].set_title("Smart Cleaned on Checkers", fontsize=12)
    axes[1, 1].axis('off')
    
    # Show what was removed
    orig_alpha = np.array(original.split()[3])
    new_alpha = np.array(result.split()[3])
    removed = (orig_alpha > 0) & (new_alpha == 0)
    
    axes[1, 2].imshow(removed, cmap='Reds')
    axes[1, 2].set_title("Removed Pixels (Red)", fontsize=12)
    axes[1, 2].axis('off')
    
    plt.tight_layout()
    comparison_path = "hair_refinement_output/smart_cleaning_comparison.png"
    plt.savefig(comparison_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Comparison saved to: {comparison_path}")
    
    # Statistics
    pixels_removed = np.sum(removed)
    face_removed = np.sum(removed & face_mask)
    print(f"\n📊 Smart Cleaning Statistics:")
    print(f"  - Total pixels removed: {pixels_removed:,}")
    print(f"  - Face pixels removed: {face_removed} (should be 0!)")
    print(f"  - Background pixels removed from hair: {pixels_removed - face_removed:,}")
    
    return result


if __name__ == "__main__":
    import sys
    
    test_image = "background_cleaner_output/1_original.png"
    
    if len(sys.argv) > 1:
        test_image = sys.argv[1]
    
    try:
        result = create_smart_comparison(test_image)
        print("\n🧠 Smart cleaning complete!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()