#!/usr/bin/env python3
"""
Portrait AI Refinement - Advanced AI-powered hair segmentation
==============================================================
Uses state-of-the-art segmentation models for precise hair extraction.
Supports multiple backends: SAM, BiRefNet, RMBG models.
"""
import cv2
import numpy as np
from PIL import Image
import logging
from typing import Tuple, Optional, Dict, Any, List
import os
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger("PORTRAIT-AI-REFINE")

class ModelBackend(Enum):
    """Available AI model backends"""
    SAM = "sam"  # Segment Anything Model
    MOBILE_SAM = "mobile_sam"  # Lightweight SAM
    BIREFNET = "birefnet"  # BiRefNet for portrait
    RMBG_ENHANCED = "rmbg_enhanced"  # Enhanced RemBG
    DICHOTOMOUS = "dichotomous"  # DIS model

@dataclass
class RefinementConfig:
    """Configuration for AI refinement"""
    model_backend: ModelBackend = ModelBackend.BIREFNET
    use_onnx: bool = True
    edge_refinement_strength: float = 0.95
    background_removal_aggressive: bool = True
    hair_detail_preservation: float = 0.9
    use_iterative_refinement: bool = True
    refinement_iterations: int = 3
    confidence_threshold: float = 0.8

class PortraitAIRefinement:
    """
    Advanced AI-based portrait refinement focusing on hair regions.
    Combines multiple AI models for best results.
    """
    
    def __init__(self, config: Optional[RefinementConfig] = None):
        self.config = config or RefinementConfig()
        self.model = None
        self.model_loaded = False
        
        # Model-specific parameters
        self.model_params = {
            ModelBackend.SAM: {
                "model_type": "vit_b",
                "checkpoint": "sam_vit_b.pth",
                "device": "cpu"
            },
            ModelBackend.MOBILE_SAM: {
                "model_type": "vit_t",
                "checkpoint": "mobile_sam.pt",
                "device": "cpu"
            },
            ModelBackend.BIREFNET: {
                "model_name": "birefnet-portrait",
                "use_gpu": False
            },
            ModelBackend.RMBG_ENHANCED: {
                "model_name": "u2net_human_seg",
                "alpha_matting": True,
                "alpha_matting_foreground_threshold": 270,
                "alpha_matting_background_threshold": 0,
                "alpha_matting_erode_size": 0
            }
        }
        
    def refine_portrait(self, 
                       image: Image.Image,
                       initial_mask: Optional[np.ndarray] = None,
                       original_image: Optional[Image.Image] = None) -> Image.Image:
        """
        Apply AI-powered refinement to portrait extraction.
        
        Args:
            image: RGBA image from initial extraction
            initial_mask: Optional initial mask/alpha channel
            original_image: Optional original image for reference
            
        Returns:
            Refined portrait with precise hair extraction
        """
        logger.info(f"🚀 Starting AI refinement with {self.config.model_backend.value}")
        
        # Ensure model is loaded
        if not self.model_loaded:
            self._load_model()
        
        # Convert inputs
        img_array = np.array(image)
        if img_array.shape[2] == 4:
            rgb = img_array[:, :, :3]
            alpha = img_array[:, :, 3]
        else:
            rgb = img_array
            alpha = initial_mask if initial_mask is not None else np.ones(rgb.shape[:2]) * 255
            
        # Use original image if available for better quality
        if original_image is not None:
            process_rgb = np.array(original_image.convert('RGB'))
        else:
            process_rgb = rgb
            
        # Step 1: Initial AI segmentation
        ai_mask = self._run_ai_segmentation(process_rgb, alpha)
        
        # Step 2: Focus on hair region refinement
        hair_mask = self._detect_and_refine_hair_region(process_rgb, ai_mask)
        
        # Step 3: Iterative refinement if enabled
        if self.config.use_iterative_refinement:
            refined_mask = self._iterative_refinement(
                process_rgb, hair_mask, self.config.refinement_iterations
            )
        else:
            refined_mask = hair_mask
            
        # Step 4: Advanced edge processing
        final_mask = self._advanced_edge_processing(process_rgb, refined_mask)
        
        # Step 5: Remove remaining background artifacts
        if self.config.background_removal_aggressive:
            final_mask = self._aggressive_background_removal(process_rgb, final_mask)
            
        # Step 6: Preserve hair details
        final_mask = self._preserve_hair_details(process_rgb, final_mask, alpha)
        
        # Step 7: Apply refined mask to image
        result = self._apply_refined_mask(rgb, final_mask, process_rgb)
        
        logger.info("✅ AI refinement complete")
        return Image.fromarray(result, 'RGBA')
    
    def _load_model(self):
        """Load the AI model based on backend selection"""
        logger.info(f"Loading {self.config.model_backend.value} model...")
        
        if self.config.model_backend == ModelBackend.BIREFNET:
            self._load_birefnet_model()
        elif self.config.model_backend == ModelBackend.RMBG_ENHANCED:
            self._load_rmbg_model()
        elif self.config.model_backend in [ModelBackend.SAM, ModelBackend.MOBILE_SAM]:
            self._load_sam_model()
        else:
            raise ValueError(f"Unsupported backend: {self.config.model_backend}")
            
        self.model_loaded = True
        logger.info("Model loaded successfully")
    
    def _load_birefnet_model(self):
        """Load BiRefNet model with ONNX support"""
        try:
            from rembg import new_session
            # Use birefnet for portraits - it's specifically trained for this
            self.model = new_session('birefnet-general')
            logger.info("Loaded BiRefNet model for portrait refinement")
        except ImportError:
            logger.warning("rembg not available, falling back to enhanced CV methods")
            self.model = None
    
    def _load_rmbg_model(self):
        """Load enhanced RemBG model"""
        try:
            from rembg import new_session
            params = self.model_params[ModelBackend.RMBG_ENHANCED]
            self.model = new_session(
                params["model_name"],
                providers=['CPUExecutionProvider']
            )
            logger.info("Loaded enhanced RemBG model")
        except ImportError:
            logger.warning("rembg not available")
            self.model = None
    
    def _load_sam_model(self):
        """Load SAM or Mobile SAM model"""
        # Note: SAM integration would require additional setup
        # For now, we'll use rembg's models which are readily available
        logger.info("SAM models require additional setup, using BiRefNet instead")
        self.config.model_backend = ModelBackend.BIREFNET
        self._load_birefnet_model()
    
    def _run_ai_segmentation(self, rgb: np.ndarray, initial_alpha: np.ndarray) -> np.ndarray:
        """Run AI model to get refined segmentation"""
        
        if self.model is None:
            logger.warning("No AI model available, using initial mask")
            return initial_alpha
            
        try:
            from rembg import remove
            
            # Convert to PIL Image
            pil_image = Image.fromarray(rgb)
            
            # Run model
            if self.config.model_backend == ModelBackend.RMBG_ENHANCED:
                # Use alpha matting for better edges
                output = remove(
                    pil_image,
                    session=self.model,
                    alpha_matting=True,
                    alpha_matting_foreground_threshold=270,
                    alpha_matting_background_threshold=0,
                    alpha_matting_erode_size=0,
                    only_mask=True
                )
            else:
                # Standard removal
                output = remove(pil_image, session=self.model, only_mask=True)
            
            # Convert to numpy array
            if isinstance(output, Image.Image):
                mask = np.array(output)
                if len(mask.shape) == 3:
                    mask = mask[:, :, 3] if mask.shape[2] == 4 else mask[:, :, 0]
            else:
                mask = output
                
            return mask.astype(np.uint8)
            
        except Exception as e:
            logger.error(f"AI segmentation failed: {e}")
            return initial_alpha
    
    def _detect_and_refine_hair_region(self, rgb: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Specifically detect and refine hair regions"""
        
        h, w = mask.shape
        refined_mask = mask.copy()
        
        # Hair is typically in upper portion of image
        hair_region_y = int(h * 0.6)
        
        # Focus refinement on upper region
        upper_region = refined_mask[:hair_region_y, :]
        
        # Detect hair texture using multiple methods
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # 1. Texture analysis
        texture_score = self._compute_hair_texture(gray[:hair_region_y, :])
        
        # 2. Edge density (hair has high edge density)
        edges = cv2.Canny(gray[:hair_region_y, :], 30, 90)
        edge_density = cv2.GaussianBlur(edges.astype(float), (15, 15), 5)
        
        # 3. Color variance (hair regions have specific color patterns)
        color_var = self._compute_color_variance(rgb[:hair_region_y, :])
        
        # Combine cues
        hair_likelihood = (texture_score * 0.4 + edge_density / 255.0 * 0.3 + color_var * 0.3)
        hair_likelihood = np.clip(hair_likelihood, 0, 1)
        
        # Refine mask in hair region based on likelihood
        hair_threshold = 0.3
        potential_hair = (hair_likelihood > hair_threshold) & (upper_region > 100)
        
        # Expand slightly to capture fine strands
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        potential_hair = cv2.dilate(potential_hair.astype(np.uint8), kernel, iterations=2)
        
        # Update mask
        refined_mask[:hair_region_y, :] = np.where(
            potential_hair > 0,
            255,  # Full opacity for hair
            upper_region * 0.5  # Reduce opacity for non-hair
        ).astype(np.uint8)
        
        return refined_mask
    
    def _compute_hair_texture(self, gray: np.ndarray) -> np.ndarray:
        """Compute hair texture score using Gabor filters"""
        
        # Gabor parameters for hair
        ksize = 31
        sigma = 4.0
        lambd = 10.0
        gamma = 0.5
        
        # Multiple orientations
        responses = []
        for theta in np.linspace(0, np.pi, 8, endpoint=False):
            kernel = cv2.getGaborKernel(
                (ksize, ksize), sigma, theta, lambd, gamma, 0, cv2.CV_32F
            )
            filtered = cv2.filter2D(gray, cv2.CV_32F, kernel)
            responses.append(np.abs(filtered))
        
        # Maximum response across orientations
        texture = np.max(responses, axis=0)
        
        # Normalize
        texture = (texture - texture.min()) / (texture.max() - texture.min() + 1e-6)
        
        return texture
    
    def _compute_color_variance(self, rgb: np.ndarray) -> np.ndarray:
        """Compute local color variance (hair has specific patterns)"""
        
        # Convert to LAB for better color analysis
        lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
        
        # Compute local variance
        kernel_size = 15
        
        variance_maps = []
        for i in range(3):
            channel = lab[:, :, i].astype(float)
            
            # Local mean
            local_mean = cv2.boxFilter(channel, -1, (kernel_size, kernel_size))
            
            # Local variance
            local_var = cv2.boxFilter(channel**2, -1, (kernel_size, kernel_size)) - local_mean**2
            variance_maps.append(local_var)
        
        # Combine variance across channels
        total_variance = np.sqrt(sum(variance_maps))
        
        # Normalize
        total_variance = (total_variance - total_variance.min()) / (
            total_variance.max() - total_variance.min() + 1e-6
        )
        
        return total_variance
    
    def _iterative_refinement(self, rgb: np.ndarray, mask: np.ndarray, 
                             iterations: int) -> np.ndarray:
        """Apply iterative refinement to improve mask quality"""
        
        refined_mask = mask.copy()
        
        for i in range(iterations):
            logger.info(f"Refinement iteration {i+1}/{iterations}")
            
            # 1. Edge-aware smoothing
            refined_mask = self._edge_aware_smoothing(rgb, refined_mask)
            
            # 2. Morphological refinement
            refined_mask = self._morphological_refinement(refined_mask)
            
            # 3. Confidence-based adjustment
            confidence = self._calculate_segmentation_confidence(rgb, refined_mask)
            refined_mask = self._adjust_by_confidence(refined_mask, confidence)
        
        return refined_mask
    
    def _edge_aware_smoothing(self, rgb: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Apply edge-aware smoothing using guided filter"""
        
        # Convert to grayscale guide
        guide = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(float) / 255.0
        mask_float = mask.astype(float) / 255.0
        
        # Guided filter
        radius = 20
        eps = 1e-6
        
        # Implementation of guided filter
        mean_I = cv2.boxFilter(guide, -1, (radius, radius))
        mean_p = cv2.boxFilter(mask_float, -1, (radius, radius))
        mean_Ip = cv2.boxFilter(guide * mask_float, -1, (radius, radius))
        
        cov_Ip = mean_Ip - mean_I * mean_p
        mean_II = cv2.boxFilter(guide * guide, -1, (radius, radius))
        var_I = mean_II - mean_I * mean_I
        
        a = cov_Ip / (var_I + eps)
        b = mean_p - a * mean_I
        
        mean_a = cv2.boxFilter(a, -1, (radius, radius))
        mean_b = cv2.boxFilter(b, -1, (radius, radius))
        
        refined = mean_a * guide + mean_b
        
        return (np.clip(refined, 0, 1) * 255).astype(np.uint8)
    
    def _morphological_refinement(self, mask: np.ndarray) -> np.ndarray:
        """Apply morphological operations to clean up mask"""
        
        # Remove small holes
        kernel_small = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        mask_cleaned = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel_small)
        
        # Remove small isolated regions
        mask_cleaned = cv2.morphologyEx(mask_cleaned, cv2.MORPH_OPEN, kernel_small)
        
        # Smooth boundaries
        kernel_medium = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask_cleaned = cv2.morphologyEx(mask_cleaned, cv2.MORPH_GRADIENT, kernel_medium)
        
        # Recover by dilating slightly
        mask_final = cv2.dilate(mask, kernel_small, iterations=1)
        
        return mask_final
    
    def _calculate_segmentation_confidence(self, rgb: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Calculate confidence map for segmentation"""
        
        # Edge strength as confidence indicator
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # Distance from edges
        dist_transform = cv2.distanceTransform(255 - edges, cv2.DIST_L2, 5)
        
        # Normalize to confidence
        confidence = 1.0 - np.exp(-dist_transform / 10.0)
        
        # Higher confidence in definite foreground/background
        mask_norm = mask.astype(float) / 255.0
        confidence = np.where(mask_norm > 0.9, 1.0, confidence)
        confidence = np.where(mask_norm < 0.1, 1.0, confidence)
        
        return confidence
    
    def _adjust_by_confidence(self, mask: np.ndarray, confidence: np.ndarray) -> np.ndarray:
        """Adjust mask based on confidence scores"""
        
        mask_float = mask.astype(float) / 255.0
        
        # In low confidence areas, be more conservative
        adjusted = np.where(
            confidence < self.config.confidence_threshold,
            mask_float * confidence,  # Reduce opacity in uncertain areas
            mask_float
        )
        
        return (adjusted * 255).astype(np.uint8)
    
    def _advanced_edge_processing(self, rgb: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Apply advanced edge processing for crisp boundaries"""
        
        # Multi-scale edge detection
        edges_fine = cv2.Canny(mask, 30, 90)
        edges_medium = cv2.Canny(cv2.GaussianBlur(mask, (3, 3), 1), 50, 150)
        
        # Combine edges
        combined_edges = edges_fine | edges_medium
        
        # Edge-based refinement zone
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        edge_zone = cv2.dilate(combined_edges, kernel, iterations=2)
        
        # Apply bilateral filter in edge zones for smooth transitions
        mask_smoothed = cv2.bilateralFilter(mask, 9, 75, 75)
        
        # Blend based on edge zone
        result = mask.copy()
        result[edge_zone > 0] = mask_smoothed[edge_zone > 0]
        
        return result
    
    def _aggressive_background_removal(self, rgb: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Aggressively remove any remaining background"""
        
        # Detect likely background colors
        # Sample from areas with low alpha
        low_alpha_mask = mask < 50
        
        if np.any(low_alpha_mask):
            bg_colors = rgb[low_alpha_mask]
            
            # Cluster background colors
            if len(bg_colors) > 100:
                # Simple k-means clustering
                from sklearn.cluster import KMeans
                kmeans = KMeans(n_clusters=3, n_init=10)
                kmeans.fit(bg_colors)
                bg_centers = kmeans.cluster_centers_
            else:
                bg_centers = [np.mean(bg_colors, axis=0)]
            
            # Remove pixels similar to background
            for bg_color in bg_centers:
                color_dist = np.sqrt(np.sum((rgb - bg_color)**2, axis=2))
                similar_to_bg = color_dist < 30  # Threshold for similarity
                
                # Reduce alpha for background-similar pixels
                mask[similar_to_bg] = np.minimum(mask[similar_to_bg] * 0.3, 50).astype(np.uint8)
        
        # Additional cleanup for semi-transparent pixels in edges
        semi_transparent = (mask > 50) & (mask < 200)
        
        # Check if these pixels are likely background
        if np.any(semi_transparent):
            # Use local color analysis
            gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
            
            # Local contrast
            kernel_size = 15
            local_mean = cv2.boxFilter(gray, -1, (kernel_size, kernel_size))
            local_diff = np.abs(gray.astype(float) - local_mean.astype(float))
            
            # Low contrast areas in semi-transparent regions are likely background
            low_contrast = local_diff < 20
            remove_mask = semi_transparent & low_contrast
            
            mask[remove_mask] = 0
        
        return mask
    
    def _preserve_hair_details(self, rgb: np.ndarray, mask: np.ndarray, 
                               original_alpha: np.ndarray) -> np.ndarray:
        """Preserve fine hair details that might have been lost"""
        
        # Detect fine structures in original
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        
        # High-pass filter for fine details
        blurred = cv2.GaussianBlur(gray, (21, 21), 5)
        high_pass = gray.astype(float) - blurred.astype(float)
        high_pass = np.abs(high_pass)
        
        # Normalize
        high_pass = (high_pass - high_pass.min()) / (high_pass.max() - high_pass.min() + 1e-6)
        
        # Find areas with high detail that might be hair
        detail_mask = high_pass > 0.3
        
        # Check if these were present in original alpha
        original_present = original_alpha > 100
        
        # Recover details that were in original but lost in processing
        recover_mask = detail_mask & original_present & (mask < 100)
        
        # Selectively enhance these areas
        enhancement_factor = 1.0 + high_pass * self.config.hair_detail_preservation
        
        mask_enhanced = mask.copy().astype(float)
        mask_enhanced[recover_mask] = np.minimum(
            original_alpha[recover_mask] * enhancement_factor[recover_mask],
            255
        )
        
        return mask_enhanced.astype(np.uint8)
    
    def _apply_refined_mask(self, rgb: np.ndarray, mask: np.ndarray, 
                           original_rgb: np.ndarray) -> np.ndarray:
        """Apply refined mask with color correction"""
        
        # Normalize mask
        alpha = mask.astype(float) / 255.0
        
        # Color decontamination for edges
        edge_mask = (alpha > 0.1) & (alpha < 0.9)
        
        if np.any(edge_mask):
            # Estimate foreground color from high-alpha regions
            fg_mask = alpha > 0.9
            if np.any(fg_mask):
                # Simple color correction
                for c in range(3):
                    channel = original_rgb[:, :, c].astype(float)
                    
                    # Estimate foreground color
                    if np.any(fg_mask):
                        fg_color = np.median(channel[fg_mask])
                    else:
                        fg_color = 128
                    
                    # Estimate background color
                    bg_mask = alpha < 0.1
                    if np.any(bg_mask):
                        bg_color = np.median(channel[bg_mask])
                    else:
                        bg_color = 240
                    
                    # Decontaminate edge pixels
                    decontaminated = (channel - (1 - alpha) * bg_color) / (alpha + 1e-10)
                    decontaminated = np.clip(decontaminated, 0, 255)
                    
                    rgb[:, :, c] = np.where(edge_mask, decontaminated, rgb[:, :, c])
        
        # Combine RGB with alpha
        result = np.dstack((rgb, mask))
        
        return result.astype(np.uint8)


def process_portrait_with_ai(
    image_path: str,
    output_path: Optional[str] = None,
    config: Optional[RefinementConfig] = None,
    show_comparison: bool = False
) -> Image.Image:
    """
    Process portrait with AI-powered refinement.
    
    Args:
        image_path: Path to input image
        output_path: Optional output path
        config: Refinement configuration
        show_comparison: Show before/after comparison
        
    Returns:
        Refined portrait image
    """
    # Load image
    image = Image.open(image_path)
    
    # Create processor
    processor = PortraitAIRefinement(config)
    
    # Process
    refined = processor.refine_portrait(image)
    
    # Save if requested
    if output_path:
        refined.save(output_path)
        logger.info(f"Saved refined portrait to: {output_path}")
    
    # Show comparison
    if show_comparison:
        import matplotlib.pyplot as plt
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
        
        ax1.imshow(image)
        ax1.set_title("Original")
        ax1.axis('off')
        
        ax2.imshow(refined)
        ax2.set_title("AI Refined")
        ax2.axis('off')
        
        plt.tight_layout()
        plt.show()
    
    return refined


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python portrait_ai_refinement.py <image_path> [output_path]")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Configure for aggressive background removal
    config = RefinementConfig(
        model_backend=ModelBackend.BIREFNET,
        background_removal_aggressive=True,
        edge_refinement_strength=0.95,
        refinement_iterations=3
    )
    
    try:
        result = process_portrait_with_ai(
            input_path,
            output_path,
            config,
            show_comparison=True
        )
        print("✅ AI refinement completed successfully!")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)