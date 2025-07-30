#!/usr/bin/env python3
"""
Portrait Studio Enhancer - Professional-grade portrait extraction
================================================================
Achieves studio-quality results with advanced matting and refinement techniques.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict, Any
from scipy.ndimage import gaussian_filter, binary_erosion, binary_dilation
from scipy.signal import convolve2d

logger = logging.getLogger("PORTRAIT-STUDIO")

class PortraitStudioEnhancer:
    """
    Professional portrait enhancement with studio-quality results.
    Uses advanced matting techniques for perfect edges and hair detail.
    """
    
    def __init__(self):
        self.edge_quality = "ultra"  # ultra, high, medium
        self.feather_radius = 3  # Reduced for less aggressive feathering
        self.halo_strength = 0.08  # Reduced for subtler effect
        self.preserve_detail = True  # New flag for detail preservation
        
    def enhance_portrait(self, image: Image.Image, alpha: np.ndarray, 
                        original_image: Optional[Image.Image] = None) -> Image.Image:
        """
        Apply studio-quality enhancement to portrait extraction.
        
        Args:
            image: RGBA image from initial extraction
            alpha: Alpha channel from extraction
            original_image: Original image for reference
            
        Returns:
            Enhanced portrait with studio-quality edges
        """
        logger.info("🎨 Starting studio-quality portrait enhancement")
        
        # Convert inputs
        img_array = np.array(image)
        if original_image:
            orig_array = np.array(original_image.convert('RGB'))
        else:
            orig_array = img_array[:, :, :3]
        
        # Step 1: Generate trimap for matting
        trimap = self._generate_trimap(alpha)
        
        # Step 2: Detect facial regions for protection
        face_mask = self._detect_facial_regions(orig_array, alpha)
        
        # Step 3: Apply advanced alpha matting
        refined_alpha = self._advanced_alpha_matting(orig_array, alpha, trimap)
        
        # Step 4: Professional edge refinement with face protection
        refined_alpha = self._professional_edge_refinement(refined_alpha, orig_array, face_mask)
        
        # Step 4: Hair and fine detail enhancement
        refined_alpha = self._enhance_hair_details(refined_alpha, orig_array)
        
        # Step 5: Apply subtle studio effects
        refined_alpha = self._apply_studio_effects(refined_alpha)
        
        # Step 6: Color decontamination
        rgb_refined = self._color_decontamination(img_array[:, :, :3], refined_alpha, orig_array)
        
        # Combine refined RGB and alpha
        result = np.dstack((rgb_refined, refined_alpha))
        
        logger.info("✅ Studio enhancement complete")
        return Image.fromarray(result, 'RGBA')
    
    def _generate_trimap(self, alpha: np.ndarray) -> np.ndarray:
        """Generate trimap for alpha matting"""
        # Create trimap: 0=background, 128=unknown, 255=foreground
        trimap = np.zeros_like(alpha)
        
        # More conservative thresholds to preserve detail
        # Definite foreground (very high alpha only)
        trimap[alpha > 250] = 255
        
        # Definite background (very low alpha only)
        trimap[alpha < 5] = 0
        
        # Unknown region (everything else - much larger range)
        unknown_mask = (alpha >= 5) & (alpha <= 250)
        trimap[unknown_mask] = 128
        
        # Only slightly expand unknown region
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        unknown_dilated = cv2.dilate((trimap == 128).astype(np.uint8), kernel, iterations=1)
        trimap[unknown_dilated > 0] = 128
        
        return trimap
    
    def _advanced_alpha_matting(self, image: np.ndarray, alpha: np.ndarray, 
                               trimap: np.ndarray) -> np.ndarray:
        """Apply advanced alpha matting using guided filter approach"""
        
        # Convert to float
        I = image.astype(np.float32) / 255.0
        alpha_float = alpha.astype(np.float32) / 255.0
        
        # Guided filter parameters - reduced for less aggressive smoothing
        radius = 10  # Reduced from 20
        eps = 1e-4  # Smaller epsilon for better detail preservation
        
        # Apply guided filter for alpha refinement
        refined_alpha = self._guided_filter(I, alpha_float, radius, eps)
        
        # Constrain by trimap
        refined_alpha = np.where(trimap == 255, 1.0, refined_alpha)
        refined_alpha = np.where(trimap == 0, 0.0, refined_alpha)
        
        # Confidence-based refinement in unknown regions
        unknown_mask = trimap == 128
        if np.any(unknown_mask):
            # Calculate local color similarity
            confidence = self._calculate_matting_confidence(I, unknown_mask)
            
            # Blend based on confidence - bias towards original alpha
            # Use 0.7 weight for original to preserve more detail
            refined_alpha[unknown_mask] = (
                refined_alpha[unknown_mask] * confidence[unknown_mask] * 0.3 +
                alpha_float[unknown_mask] * (1 - confidence[unknown_mask] * 0.3)
            )
        
        return (refined_alpha * 255).astype(np.uint8)
    
    def _guided_filter(self, I: np.ndarray, p: np.ndarray, r: int, eps: float) -> np.ndarray:
        """Guided filter implementation for edge-preserving smoothing"""
        
        # Convert to grayscale if needed
        if len(I.shape) == 3:
            I_gray = cv2.cvtColor(I, cv2.COLOR_RGB2GRAY)
        else:
            I_gray = I
        
        # Mean filters
        mean_I = cv2.boxFilter(I_gray, cv2.CV_32F, (r, r))
        mean_p = cv2.boxFilter(p, cv2.CV_32F, (r, r))
        mean_Ip = cv2.boxFilter(I_gray * p, cv2.CV_32F, (r, r))
        
        # Covariance and variance
        cov_Ip = mean_Ip - mean_I * mean_p
        mean_II = cv2.boxFilter(I_gray * I_gray, cv2.CV_32F, (r, r))
        var_I = mean_II - mean_I * mean_I
        
        # Coefficients
        a = cov_Ip / (var_I + eps)
        b = mean_p - a * mean_I
        
        # Filter coefficients
        mean_a = cv2.boxFilter(a, cv2.CV_32F, (r, r))
        mean_b = cv2.boxFilter(b, cv2.CV_32F, (r, r))
        
        # Output
        q = mean_a * I_gray + mean_b
        
        return np.clip(q, 0, 1)
    
    def _calculate_matting_confidence(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Calculate confidence map for matting decisions"""
        
        # Convert to LAB for better color analysis
        lab = cv2.cvtColor((image * 255).astype(np.uint8), cv2.COLOR_RGB2LAB)
        l_channel = lab[:, :, 0].astype(float) / 255.0
        
        # Calculate local variance as confidence metric
        kernel_size = 15
        local_mean = gaussian_filter(l_channel, kernel_size)
        local_var = gaussian_filter(l_channel**2, kernel_size) - local_mean**2
        
        # Normalize variance to confidence (low variance = high confidence)
        confidence = 1.0 - np.sqrt(local_var)
        confidence = np.clip(confidence, 0, 1)
        
        return confidence
    
    def _detect_facial_regions(self, image: np.ndarray, alpha: np.ndarray) -> np.ndarray:
        """Detect facial regions to protect from over-smoothing"""
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Use edge detection to find facial features
        edges = cv2.Canny(gray, 50, 150)
        
        # Focus on central region where face is likely to be
        h, w = gray.shape
        center_y, center_x = h // 2, w // 2
        
        # Create a mask for the central face region
        face_mask = np.zeros_like(alpha, dtype=np.uint8)
        
        # Elliptical region for face
        cv2.ellipse(face_mask, (center_x, center_y), 
                   (int(w * 0.35), int(h * 0.45)), 0, 0, 360, 255, -1)
        
        # Convert to boolean
        face_mask = face_mask > 0
        
        # Combine with alpha to ensure we're only protecting actual face areas
        face_mask = face_mask & (alpha > 100)
        
        # Dilate slightly to protect surrounding areas
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        face_mask = cv2.dilate(face_mask.astype(np.uint8), kernel, iterations=1).astype(bool)
        
        return face_mask
    
    def _professional_edge_refinement(self, alpha: np.ndarray, image: np.ndarray, 
                                     face_mask: Optional[np.ndarray] = None) -> np.ndarray:
        """Apply professional-grade edge refinement with facial protection"""
        
        # Multi-scale edge detection
        edges_fine = cv2.Canny(alpha, 30, 90)
        edges_medium = cv2.Canny(cv2.GaussianBlur(alpha, (3, 3), 1), 50, 150)
        edges_coarse = cv2.Canny(cv2.GaussianBlur(alpha, (5, 5), 2), 70, 200)
        
        # Combine multi-scale edges
        combined_edges = edges_fine | edges_medium | edges_coarse
        
        # Create edge influence map
        edge_dist = cv2.distanceTransform(255 - combined_edges, cv2.DIST_L2, 5)
        edge_influence = np.exp(-edge_dist / self.feather_radius)
        
        # Apply adaptive feathering
        alpha_float = alpha.astype(float) / 255.0
        
        # Calculate local gradient for adaptive processing
        grad_x = cv2.Sobel(alpha_float, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(alpha_float, cv2.CV_64F, 0, 1, ksize=3)
        grad_mag = np.sqrt(grad_x**2 + grad_y**2)
        
        # Adaptive smoothing based on gradient
        for scale in [1, 2, 3]:
            sigma = scale * 0.5
            smooth_alpha = gaussian_filter(alpha_float, sigma)
            
            # Blend based on gradient and edge influence
            blend_weight = edge_influence * (1 - grad_mag)
            
            # Reduce blending in face regions if mask provided
            if face_mask is not None:
                # Much less smoothing in face areas
                blend_weight = np.where(face_mask, blend_weight * 0.3, blend_weight)
            
            alpha_float = alpha_float * (1 - blend_weight) + smooth_alpha * blend_weight
        
        # Sub-pixel anti-aliasing
        alpha_float = self._subpixel_antialiasing(alpha_float)
        
        return (alpha_float * 255).astype(np.uint8)
    
    def _subpixel_antialiasing(self, alpha: np.ndarray) -> np.ndarray:
        """Apply sub-pixel anti-aliasing for ultra-smooth edges"""
        
        # Create sub-pixel kernel
        kernel = np.array([
            [0.0625, 0.125, 0.0625],
            [0.125,  0.25,  0.125],
            [0.0625, 0.125, 0.0625]
        ])
        
        # Apply only to edge regions
        edges = cv2.Canny((alpha * 255).astype(np.uint8), 50, 150)
        edge_mask = cv2.dilate(edges, np.ones((5, 5), np.uint8), iterations=1) > 0
        
        # Convolve for anti-aliasing
        smoothed = convolve2d(alpha, kernel, mode='same', boundary='symm')
        
        # Apply only to edges
        result = alpha.copy()
        result[edge_mask] = smoothed[edge_mask]
        
        return result
    
    def _enhance_hair_details(self, alpha: np.ndarray, image: np.ndarray) -> np.ndarray:
        """Enhance fine hair details while maintaining smoothness"""
        
        # Detect hair regions using texture analysis
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Gabor filters for hair texture detection
        hair_response = self._detect_hair_texture(gray)
        
        # Create hair mask
        hair_mask = hair_response > 0.3
        
        # Apply specialized processing for hair
        if np.any(hair_mask):
            # Use bilateral filter to preserve hair strands
            hair_alpha = cv2.bilateralFilter(
                alpha.astype(np.float32), 
                d=5, 
                sigmaColor=30, 
                sigmaSpace=30
            )
            
            # Enhance contrast in hair regions
            hair_alpha = self._enhance_local_contrast(hair_alpha, hair_mask)
            
            # Blend with original
            alpha_float = alpha.astype(float)
            alpha_float[hair_mask] = hair_alpha[hair_mask]
            alpha = alpha_float.astype(np.uint8)
        
        return alpha
    
    def _detect_hair_texture(self, gray: np.ndarray) -> np.ndarray:
        """Detect hair-like textures using Gabor filters"""
        
        # Gabor filter parameters for hair detection
        ksize = 21
        sigma = 4.0
        lambd = 10.0
        gamma = 0.5
        
        # Multiple orientations to capture different hair directions
        orientations = np.linspace(0, np.pi, 8, endpoint=False)
        
        responses = []
        for theta in orientations:
            kernel = cv2.getGaborKernel(
                (ksize, ksize), sigma, theta, lambd, gamma, 0, cv2.CV_32F
            )
            filtered = cv2.filter2D(gray, cv2.CV_32F, kernel)
            responses.append(np.abs(filtered))
        
        # Combine responses
        hair_response = np.max(responses, axis=0)
        
        # Normalize
        hair_response = (hair_response - hair_response.min()) / (hair_response.max() - hair_response.min() + 1e-6)
        
        return hair_response
    
    def _enhance_local_contrast(self, alpha: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Enhance local contrast in specified regions"""
        
        # CLAHE for local contrast enhancement
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        
        # Apply to masked region
        alpha_uint8 = (alpha * 255).astype(np.uint8)
        enhanced = clahe.apply(alpha_uint8)
        
        # Blend based on mask
        result = alpha.copy()
        result[mask] = enhanced[mask] / 255.0
        
        return result
    
    def _apply_studio_effects(self, alpha: np.ndarray) -> np.ndarray:
        """Apply subtle studio effects for professional look"""
        
        alpha_float = alpha.astype(float) / 255.0
        
        # 1. Subtle inner glow (halo effect)
        if self.halo_strength > 0:
            # Create soft edge mask
            edges = cv2.Canny(alpha, 100, 200)
            soft_edges = cv2.GaussianBlur(edges.astype(float), (15, 15), 5)
            soft_edges = soft_edges / (soft_edges.max() + 1e-6)
            
            # Apply subtle brightening near edges
            halo = 1.0 + soft_edges * self.halo_strength
            alpha_float = np.minimum(alpha_float * halo, 1.0)
        
        # 2. Edge sharpening for crispness
        # Unsharp mask
        blurred = cv2.GaussianBlur(alpha_float, (0, 0), 2)
        sharpened = alpha_float + 0.5 * (alpha_float - blurred)
        alpha_float = np.clip(sharpened, 0, 1)
        
        # 3. Final smoothing pass
        # Very subtle to not lose detail
        alpha_float = cv2.bilateralFilter(
            alpha_float.astype(np.float32),
            d=3,
            sigmaColor=0.1,
            sigmaSpace=3
        )
        
        return (alpha_float * 255).astype(np.uint8)
    
    def _color_decontamination(self, rgb: np.ndarray, alpha: np.ndarray, 
                               original: np.ndarray) -> np.ndarray:
        """Remove color contamination from edges"""
        
        # Find edge pixels
        alpha_norm = alpha.astype(float) / 255.0
        edge_mask = (alpha_norm > 0.1) & (alpha_norm < 0.9)
        
        if not np.any(edge_mask):
            return rgb
        
        # Estimate foreground and background colors
        fg_mask = alpha_norm > 0.9
        bg_mask = alpha_norm < 0.1
        
        result = rgb.copy()
        
        # For each edge pixel, decontaminate color
        edge_coords = np.where(edge_mask)
        
        for y, x in zip(edge_coords[0], edge_coords[1]):
            # Local neighborhood
            y1, y2 = max(0, y-10), min(original.shape[0], y+11)
            x1, x2 = max(0, x-10), min(original.shape[1], x+11)
            
            local_fg = original[y1:y2, x1:x2][fg_mask[y1:y2, x1:x2]]
            local_bg = original[y1:y2, x1:x2][bg_mask[y1:y2, x1:x2]]
            
            if len(local_fg) > 0 and len(local_bg) > 0:
                # Estimate true foreground color
                fg_color = np.median(local_fg, axis=0)
                bg_color = np.median(local_bg, axis=0)
                
                # Decontaminate
                alpha_val = alpha_norm[y, x]
                observed = original[y, x].astype(float)
                
                # Solve for true foreground: observed = alpha * fg + (1-alpha) * bg
                if alpha_val > 0:
                    estimated_fg = (observed - (1 - alpha_val) * bg_color) / alpha_val
                    estimated_fg = np.clip(estimated_fg, 0, 255)
                    result[y, x] = estimated_fg.astype(np.uint8)
        
        return result


def enhance_portrait_extraction(image_path: str, alpha_channel: Optional[np.ndarray] = None) -> Image.Image:
    """
    Convenience function to enhance portrait extraction.
    
    Args:
        image_path: Path to RGBA image from initial extraction
        alpha_channel: Optional pre-extracted alpha channel
        
    Returns:
        Enhanced portrait with studio-quality results
    """
    # Load image
    image = Image.open(image_path)
    
    # Extract alpha if not provided
    if alpha_channel is None and image.mode == 'RGBA':
        alpha_channel = np.array(image)[:, :, 3]
    
    # Create enhancer and process
    enhancer = PortraitStudioEnhancer()
    enhanced = enhancer.enhance_portrait(image, alpha_channel)
    
    return enhanced