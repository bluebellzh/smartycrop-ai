#!/usr/bin/env python3
"""
Portrait Hair Refinement V2 - Advanced hair edge processing for portraits
=========================================================================
Specifically designed for portrait mode with focus on hair region refinement.
Implements advanced edge detection, alpha matting, and fine hair strand recovery.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict, Any
from scipy.ndimage import gaussian_filter, binary_dilation, minimum_filter, maximum_filter
from scipy.signal import convolve2d
from skimage.morphology import skeletonize

logger = logging.getLogger("PORTRAIT-HAIR-V2")

class PortraitHairRefinementV2:
    """
    Advanced hair refinement specifically for portrait images.
    Focuses on removing gray halos and preserving fine hair details.
    """
    
    def __init__(self):
        # Hair detection parameters
        self.hair_region_expand = 0.6  # Extend hair region to 60% of image height
        self.edge_sensitivity = 0.85  # High sensitivity for fine hair strands
        
        # Refinement parameters
        self.halo_removal_strength = 0.9  # Aggressive halo removal
        self.detail_preservation = 0.95  # Maximum detail preservation
        self.alpha_contrast = 1.5  # Enhance alpha channel contrast
        
        # Advanced processing flags
        self.use_guided_filter = True
        self.use_color_decontamination = True
        self.use_fine_strand_recovery = True
        
    def refine_portrait_hair(self, image: Image.Image, 
                            ai_mask: Optional[np.ndarray] = None,
                            original_image: Optional[Image.Image] = None) -> Image.Image:
        """
        Apply advanced hair refinement to portrait extraction.
        
        Args:
            image: RGBA image from AI model extraction
            ai_mask: Optional AI-generated mask/alpha channel
            original_image: Optional original image for reference
            
        Returns:
            Refined portrait with clean hair edges
        """
        logger.info("🎯 Starting advanced portrait hair refinement V2")
        
        # Convert to numpy arrays
        img_array = np.array(image)
        if img_array.shape[2] != 4:
            raise ValueError("Input must be RGBA image")
            
        rgb = img_array[:, :, :3]
        alpha = img_array[:, :, 3]
        
        # Use AI mask if provided, otherwise use alpha channel
        if ai_mask is not None:
            alpha = ai_mask
            
        # Use original for better color reference if available
        if original_image is not None:
            orig_rgb = np.array(original_image.convert('RGB'))
        else:
            orig_rgb = rgb
        
        # Step 1: Detect and isolate hair region
        hair_mask, hair_confidence = self._detect_hair_region_advanced(orig_rgb, alpha)
        logger.info(f"Hair region detected: {np.sum(hair_mask)} pixels")
        
        # Step 2: Analyze and remove gray halos
        alpha_cleaned = self._remove_gray_halos(rgb, alpha, hair_mask, orig_rgb)
        
        # Step 3: Advanced edge detection for fine hair strands
        fine_edges = self._detect_fine_hair_strands(orig_rgb, alpha_cleaned, hair_mask)
        
        # Step 4: Guided filter refinement with edge preservation
        if self.use_guided_filter:
            alpha_refined = self._guided_filter_refinement(
                orig_rgb, alpha_cleaned, fine_edges, hair_confidence
            )
        else:
            alpha_refined = alpha_cleaned
            
        # Step 5: Recover lost hair strands
        if self.use_fine_strand_recovery:
            alpha_refined = self._recover_fine_strands(
                orig_rgb, alpha_refined, fine_edges, hair_mask
            )
        
        # Step 6: Color decontamination
        if self.use_color_decontamination:
            rgb_refined = self._advanced_color_decontamination(
                orig_rgb, rgb, alpha_refined, hair_mask
            )
        else:
            rgb_refined = rgb
            
        # Step 7: Final alpha channel enhancement
        alpha_final = self._enhance_alpha_contrast(alpha_refined, hair_mask)
        
        # Step 8: Apply final smoothing only to non-hair edges
        alpha_final = self._selective_edge_smoothing(alpha_final, hair_mask)
        
        # Combine results
        result = np.dstack((rgb_refined, alpha_final))
        
        logger.info("✅ Portrait hair refinement V2 complete")
        return Image.fromarray(result, 'RGBA')
    
    def _detect_hair_region_advanced(self, rgb: np.ndarray, 
                                    alpha: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Advanced hair region detection using multiple cues.
        Returns hair mask and confidence map.
        """
        h, w = rgb.shape[:2]
        
        # Initialize masks
        hair_mask = np.zeros((h, w), dtype=bool)
        confidence = np.zeros((h, w), dtype=float)
        
        # 1. Position-based prior (hair typically in upper region)
        position_prior = np.zeros((h, w), dtype=float)
        position_prior[:int(h * self.hair_region_expand), :] = 1.0
        
        # Add gradient falloff
        falloff_start = int(h * 0.4)
        falloff_end = int(h * self.hair_region_expand)
        if falloff_end > falloff_start:
            for y in range(falloff_start, falloff_end):
                weight = 1.0 - (y - falloff_start) / (falloff_end - falloff_start)
                position_prior[y, :] *= weight
        
        # 2. Texture analysis using Gabor filters
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        hair_texture = self._compute_hair_texture_score(gray)
        
        # 3. Color analysis (detect dark regions typical of hair)
        hair_color_score = self._compute_hair_color_score(rgb)
        
        # 4. Edge density (hair has high edge density)
        edge_density = self._compute_edge_density(gray)
        
        # 5. Alpha channel analysis (foreground regions)
        alpha_norm = alpha.astype(float) / 255.0
        foreground_mask = alpha_norm > 0.3
        
        # Combine all cues
        hair_score = (
            position_prior * 0.3 +
            hair_texture * 0.25 +
            hair_color_score * 0.2 +
            edge_density * 0.25
        ) * foreground_mask
        
        # Threshold to create mask
        hair_mask = hair_score > 0.4
        
        # Refine mask with morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        hair_mask = cv2.morphologyEx(hair_mask.astype(np.uint8), 
                                     cv2.MORPH_CLOSE, kernel).astype(bool)
        
        # Expand slightly to include edges
        hair_mask = binary_dilation(hair_mask, structure=kernel, iterations=2)
        
        # Create confidence map
        confidence = gaussian_filter(hair_score, sigma=3)
        confidence = np.clip(confidence, 0, 1)
        
        return hair_mask, confidence
    
    def _compute_hair_texture_score(self, gray: np.ndarray) -> np.ndarray:
        """Compute hair-like texture score using Gabor filters"""
        
        # Gabor parameters optimized for hair detection
        ksize = 31
        sigma = 4.0
        lambd = 8.0
        gamma = 0.7
        
        # Multiple orientations
        orientations = np.linspace(0, np.pi, 12, endpoint=False)
        
        responses = []
        for theta in orientations:
            kernel = cv2.getGaborKernel(
                (ksize, ksize), sigma, theta, lambd, gamma, 0, cv2.CV_32F
            )
            filtered = cv2.filter2D(gray, cv2.CV_32F, kernel)
            responses.append(np.abs(filtered))
        
        # Combine using maximum response
        texture_score = np.max(responses, axis=0)
        
        # Normalize
        texture_score = (texture_score - texture_score.min()) / (
            texture_score.max() - texture_score.min() + 1e-6
        )
        
        return texture_score
    
    def _compute_hair_color_score(self, rgb: np.ndarray) -> np.ndarray:
        """Compute likelihood of hair based on color"""
        
        # Convert to HSV for better color analysis
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        h, s, v = cv2.split(hsv)
        
        # Hair typically has low saturation and varies in value
        # Dark hair: low value, low saturation
        # Light hair: higher value, low saturation
        
        low_saturation = 1.0 - (s.astype(float) / 255.0)
        
        # Create score based on typical hair characteristics
        hair_color_score = low_saturation * 0.7
        
        # Add bonus for very dark or very light regions (common hair colors)
        very_dark = (v < 50).astype(float) * 0.3
        very_light = (v > 200).astype(float) * (s < 50).astype(float) * 0.3
        
        hair_color_score += very_dark + very_light
        
        return np.clip(hair_color_score, 0, 1)
    
    def _compute_edge_density(self, gray: np.ndarray) -> np.ndarray:
        """Compute local edge density (hair has high edge density)"""
        
        # Multi-scale edge detection
        edges1 = cv2.Canny(gray, 30, 80)
        edges2 = cv2.Canny(cv2.GaussianBlur(gray, (3, 3), 1), 50, 120)
        
        combined_edges = (edges1 | edges2).astype(float)
        
        # Compute local density
        kernel_size = 15
        kernel = np.ones((kernel_size, kernel_size)) / (kernel_size ** 2)
        edge_density = cv2.filter2D(combined_edges, -1, kernel)
        
        return edge_density
    
    def _remove_gray_halos(self, rgb: np.ndarray, alpha: np.ndarray, 
                          hair_mask: np.ndarray, orig_rgb: np.ndarray) -> np.ndarray:
        """
        Specifically target and remove gray/white halos around hair.
        """
        alpha_refined = alpha.copy()
        
        # Detect halo regions
        # 1. Find semi-transparent pixels in hair region
        semi_transparent = (alpha > 20) & (alpha < 200) & hair_mask
        
        # 2. Detect light-colored pixels that are likely halos
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Calculate local contrast
        local_mean = cv2.boxFilter(gray, -1, (15, 15))
        local_diff = np.abs(gray.astype(float) - local_mean.astype(float))
        
        # Halos typically have low contrast and light color
        light_pixels = gray > 180
        low_contrast = local_diff < 30
        
        # 3. Combine conditions to find halo pixels
        halo_candidates = semi_transparent & (light_pixels | low_contrast)
        
        # 4. Analyze color similarity to background
        # Estimate background color from image edges
        h, w = rgb.shape[:2]
        edge_size = 20
        edge_regions = []
        
        # Sample from edges where alpha is low
        if alpha[0:edge_size, :].min() < 50:
            edge_regions.append(orig_rgb[0:edge_size, :])
        if alpha[-edge_size:, :].min() < 50:
            edge_regions.append(orig_rgb[-edge_size:, :])
        if alpha[:, 0:edge_size].min() < 50:
            edge_regions.append(orig_rgb[:, 0:edge_size])
        if alpha[:, -edge_size:].min() < 50:
            edge_regions.append(orig_rgb[:, -edge_size:])
            
        if edge_regions:
            bg_color = np.median(np.concatenate([r.reshape(-1, 3) for r in edge_regions]), axis=0)
        else:
            bg_color = np.array([240, 240, 240])  # Default light gray
            
        # Calculate color distance to background
        color_dist = np.sqrt(np.sum((rgb - bg_color) ** 2, axis=2))
        
        # Pixels similar to background are likely halos
        bg_similar = color_dist < 50
        
        # 5. Final halo mask
        halo_mask = halo_candidates & bg_similar
        
        # 6. Aggressively reduce alpha in halo regions
        alpha_refined[halo_mask] = alpha_refined[halo_mask] * 0.1
        
        # 7. For less certain halo regions, apply moderate reduction
        maybe_halo = semi_transparent & (light_pixels | (color_dist < 80))
        maybe_halo = maybe_halo & ~halo_mask  # Exclude already processed
        alpha_refined[maybe_halo] = alpha_refined[maybe_halo] * 0.5
        
        logger.info(f"Removed {np.sum(halo_mask)} halo pixels")
        
        return alpha_refined
    
    def _detect_fine_hair_strands(self, rgb: np.ndarray, alpha: np.ndarray, 
                                  hair_mask: np.ndarray) -> np.ndarray:
        """
        Detect fine hair strands using advanced edge detection.
        """
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # 1. Multi-scale line detection
        line_responses = []
        
        for scale in [0.5, 1.0, 1.5, 2.0]:
            # Apply Gaussian blur at current scale
            blurred = cv2.GaussianBlur(gray, None, scale)
            
            # Compute second derivatives (Hessian)
            hxx = cv2.Sobel(blurred, cv2.CV_64F, 2, 0, ksize=3)
            hxy = cv2.Sobel(blurred, cv2.CV_64F, 1, 1, ksize=3)
            hyy = cv2.Sobel(blurred, cv2.CV_64F, 0, 2, ksize=3)
            
            # Compute eigenvalues of Hessian
            trace = hxx + hyy
            det = hxx * hyy - hxy * hxy
            
            # Discriminant
            discriminant = trace * trace - 4 * det
            discriminant = np.maximum(discriminant, 0)
            
            # Eigenvalues
            sqrt_disc = np.sqrt(discriminant)
            lambda1 = (trace + sqrt_disc) / 2
            lambda2 = (trace - sqrt_disc) / 2
            
            # Frangi vesselness measure
            with np.errstate(divide='ignore', invalid='ignore'):
                rb = lambda1 / (lambda2 + 1e-10)
                s = np.sqrt(lambda1 ** 2 + lambda2 ** 2)
                
                # Vesselness response
                beta = 0.5
                c = 0.5 * s.max()
                
                response = np.zeros_like(gray, dtype=float)
                mask = lambda2 < 0  # Bright lines on dark background
                
                response[mask] = np.exp(-rb[mask] ** 2 / (2 * beta ** 2)) * (
                    1 - np.exp(-s[mask] ** 2 / (2 * c ** 2))
                )
            
            line_responses.append(response)
        
        # Combine multi-scale responses
        fine_edges = np.max(line_responses, axis=0)
        
        # 2. Ridge detection for hair strands
        ridge_mask = self._detect_ridges(gray)
        
        # 3. Combine with alpha channel information
        # Fine strands often have lower alpha values
        alpha_edge = (alpha > 30) & (alpha < 150)
        
        # 4. Final fine edge mask
        fine_hair_edges = (fine_edges > 0.1) | ridge_mask
        fine_hair_edges = fine_hair_edges & hair_mask & alpha_edge
        
        # Thin the edges to get strand centerlines
        fine_hair_edges = skeletonize(fine_hair_edges)
        
        return fine_hair_edges
    
    def _detect_ridges(self, gray: np.ndarray) -> np.ndarray:
        """Detect ridge-like structures (hair strands)"""
        
        # Use morphological operations to detect ridges
        se = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        
        # Top-hat transform to extract bright structures
        tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, se)
        
        # Black-hat transform to extract dark structures
        blackhat = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, se)
        
        # Combine both (hair can be lighter or darker than background)
        ridges = np.maximum(tophat, blackhat)
        
        # Threshold
        _, ridge_mask = cv2.threshold(ridges, 20, 255, cv2.THRESH_BINARY)
        
        return ridge_mask > 0
    
    def _guided_filter_refinement(self, rgb: np.ndarray, alpha: np.ndarray,
                                 fine_edges: np.ndarray, confidence: np.ndarray) -> np.ndarray:
        """
        Apply guided filter with edge preservation for hair.
        """
        # Convert to grayscale for guide image
        guide = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(float) / 255.0
        alpha_float = alpha.astype(float) / 255.0
        
        # Adaptive parameters based on confidence
        radius = 60  # Large radius for smooth transition
        
        # Smaller epsilon in high-confidence hair regions for detail preservation
        eps_map = np.where(confidence > 0.7, 1e-6, 1e-3)
        
        # Apply guided filter
        refined = self._adaptive_guided_filter(guide, alpha_float, radius, eps_map)
        
        # Preserve fine edges
        edge_dilated = cv2.dilate(fine_edges.astype(np.uint8), 
                                 np.ones((3, 3)), iterations=1)
        
        # Blend to preserve fine strands
        refined = np.where(edge_dilated > 0,
                          alpha_float * 0.7 + refined * 0.3,
                          refined)
        
        return (np.clip(refined, 0, 1) * 255).astype(np.uint8)
    
    def _adaptive_guided_filter(self, I: np.ndarray, p: np.ndarray, 
                               r: int, eps_map: np.ndarray) -> np.ndarray:
        """Guided filter with spatially varying regularization"""
        
        # Box filter for means
        mean_I = cv2.boxFilter(I, -1, (r, r))
        mean_p = cv2.boxFilter(p, -1, (r, r))
        mean_Ip = cv2.boxFilter(I * p, -1, (r, r))
        
        # Covariance
        cov_Ip = mean_Ip - mean_I * mean_p
        
        # Variance
        mean_II = cv2.boxFilter(I * I, -1, (r, r))
        var_I = mean_II - mean_I * mean_I
        
        # Adaptive coefficients
        a = cov_Ip / (var_I + eps_map)
        b = mean_p - a * mean_I
        
        # Box filter on coefficients
        mean_a = cv2.boxFilter(a, -1, (r, r))
        mean_b = cv2.boxFilter(b, -1, (r, r))
        
        # Output
        q = mean_a * I + mean_b
        
        return q
    
    def _recover_fine_strands(self, rgb: np.ndarray, alpha: np.ndarray,
                             fine_edges: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """
        Recover fine hair strands that may have been lost.
        """
        alpha_recovered = alpha.copy()
        
        # Dilate fine edges to create influence region
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        edge_influence = cv2.dilate(fine_edges.astype(np.uint8), kernel, iterations=2)
        
        # For pixels near fine edges, enhance alpha if they're in hair region
        enhance_mask = (edge_influence > 0) & hair_mask & (alpha < 200)
        
        # Calculate enhancement factor based on local structure
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # Local gradient magnitude
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        grad_mag = np.sqrt(grad_x ** 2 + grad_y ** 2)
        
        # Normalize gradient
        grad_mag = (grad_mag - grad_mag.min()) / (grad_mag.max() - grad_mag.min() + 1e-6)
        
        # Enhance alpha based on gradient strength
        enhancement = 1.0 + grad_mag * 0.5
        
        alpha_recovered[enhance_mask] = np.minimum(
            alpha_recovered[enhance_mask] * enhancement[enhance_mask],
            255
        ).astype(np.uint8)
        
        return alpha_recovered
    
    def _advanced_color_decontamination(self, orig_rgb: np.ndarray, current_rgb: np.ndarray,
                                       alpha: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """
        Remove color contamination using advanced matting equation.
        """
        alpha_norm = alpha.astype(float) / 255.0
        result = current_rgb.copy()
        
        # Focus on edge pixels in hair region
        edge_mask = (alpha_norm > 0.1) & (alpha_norm < 0.9) & hair_mask
        
        if not np.any(edge_mask):
            return result
            
        # Estimate background color
        bg_mask = alpha_norm < 0.1
        if np.any(bg_mask):
            bg_color = np.median(orig_rgb[bg_mask], axis=0)
        else:
            # Estimate from image borders
            h, w = orig_rgb.shape[:2]
            border = np.concatenate([
                orig_rgb[0, :], orig_rgb[-1, :],
                orig_rgb[:, 0], orig_rgb[:, -1]
            ])
            bg_color = np.median(border, axis=0)
        
        # For each edge pixel, solve matting equation
        for c in range(3):
            channel = orig_rgb[:, :, c].astype(float)
            bg_c = bg_color[c]
            
            # Solve: observed = alpha * foreground + (1 - alpha) * background
            # Therefore: foreground = (observed - (1 - alpha) * background) / alpha
            
            with np.errstate(divide='ignore', invalid='ignore'):
                decontaminated = (channel - (1 - alpha_norm) * bg_c) / (alpha_norm + 1e-10)
                
            # Only update edge pixels
            decontaminated = np.clip(decontaminated, 0, 255)
            
            # Smooth transition
            result[:, :, c] = np.where(
                edge_mask,
                decontaminated,
                current_rgb[:, :, c]
            )
        
        # Apply bilateral filter to smooth while preserving edges
        for c in range(3):
            result[:, :, c] = cv2.bilateralFilter(
                result[:, :, c].astype(np.uint8),
                d=5,
                sigmaColor=25,
                sigmaSpace=25
            )
        
        return result.astype(np.uint8)
    
    def _enhance_alpha_contrast(self, alpha: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """
        Enhance alpha channel contrast specifically in hair regions.
        """
        alpha_enhanced = alpha.copy().astype(float)
        
        # Apply contrast enhancement in hair regions
        if np.any(hair_mask):
            # Get hair region alpha values
            hair_alpha = alpha[hair_mask]
            
            # Calculate enhancement curve
            # Push values towards 0 or 255
            threshold = 128
            
            # Sigmoid-like enhancement
            enhanced = np.where(
                alpha_enhanced < threshold,
                alpha_enhanced * (alpha_enhanced / threshold) ** self.alpha_contrast,
                255 - (255 - alpha_enhanced) * ((255 - alpha_enhanced) / (255 - threshold)) ** self.alpha_contrast
            )
            
            # Apply only to hair regions
            alpha_enhanced[hair_mask] = enhanced[hair_mask]
        
        return np.clip(alpha_enhanced, 0, 255).astype(np.uint8)
    
    def _selective_edge_smoothing(self, alpha: np.ndarray, hair_mask: np.ndarray) -> np.ndarray:
        """
        Apply smoothing only to non-hair edges.
        """
        # Detect all edges
        edges = cv2.Canny(alpha, 50, 150)
        
        # Separate hair and non-hair edges
        hair_edges = edges & hair_mask
        other_edges = edges & ~hair_mask
        
        # Dilate non-hair edges for smoothing region
        kernel = np.ones((5, 5), np.uint8)
        smooth_region = cv2.dilate(other_edges, kernel, iterations=1)
        
        # Apply Gaussian smoothing only to non-hair edges
        alpha_smooth = alpha.copy()
        if np.any(smooth_region):
            blurred = cv2.GaussianBlur(alpha, (5, 5), 1.5)
            alpha_smooth[smooth_region > 0] = blurred[smooth_region > 0]
        
        return alpha_smooth


def process_portrait_with_hair_refinement(
    image_path: str, 
    output_path: Optional[str] = None,
    show_comparison: bool = False
) -> Image.Image:
    """
    Process a portrait image with advanced hair refinement.
    
    Args:
        image_path: Path to RGBA portrait image
        output_path: Optional output path
        show_comparison: Show before/after comparison
        
    Returns:
        Refined portrait image
    """
    # Load image
    image = Image.open(image_path)
    if image.mode != 'RGBA':
        raise ValueError("Input must be RGBA image")
    
    # Create processor
    processor = PortraitHairRefinementV2()
    
    # Process image
    refined = processor.refine_portrait_hair(image)
    
    # Save if requested
    if output_path:
        refined.save(output_path)
        logger.info(f"Saved refined portrait to: {output_path}")
    
    # Show comparison if requested
    if show_comparison:
        import matplotlib.pyplot as plt
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
        
        ax1.imshow(image)
        ax1.set_title("Original")
        ax1.axis('off')
        
        ax2.imshow(refined)
        ax2.set_title("Refined")
        ax2.axis('off')
        
        plt.tight_layout()
        plt.show()
    
    return refined


if __name__ == "__main__":
    # Example usage
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python portrait_hair_refinement_v2.py <image_path> [output_path]")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        result = process_portrait_with_hair_refinement(
            input_path, 
            output_path,
            show_comparison=True
        )
        print("✅ Portrait hair refinement completed successfully!")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)