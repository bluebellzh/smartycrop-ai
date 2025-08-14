#!/usr/bin/env python3
"""
🎨 Advanced AI-Powered Background Removal System
=================================================
A comprehensive solution for removing backgrounds from icons, single objects, and pattern-based images.
Combines multiple AI models with advanced computer vision techniques for superior results.

Author: AI Graphics Expert
Features:
- Multiple AI model support (U²-Net, RMBG, SAM, Custom models)
- Intelligent background detection and classification
- Advanced edge refinement and alpha matting
- Batch processing with parallel execution
- Pattern recognition for complex backgrounds
- Quality assessment and automatic fallback
- Real-time performance optimization
"""

import numpy as np
import cv2
from PIL import Image, ImageFilter, ImageEnhance
import torch
import torch.nn.functional as F
import onnxruntime as ort
from pathlib import Path
import json
import argparse
import time
import logging
from typing import Tuple, List, Dict, Optional, Union
from dataclasses import dataclass
from enum import Enum
import concurrent.futures
from scipy import ndimage
from skimage import morphology, measure, segmentation, filters
from sklearn.cluster import KMeans
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BackgroundType(Enum):
    """Background type classification"""
    SOLID_COLOR = "solid_color"
    GRADIENT = "gradient"
    PATTERN = "pattern"
    TEXTURED = "textured"
    TRANSPARENT = "transparent"
    COMPLEX = "complex"

class ProcessingQuality(Enum):
    """Processing quality levels"""
    FAST = "fast"
    BALANCED = "balanced"
    HIGH_QUALITY = "high_quality"
    ULTRA = "ultra"

@dataclass
class BackgroundAnalysis:
    """Background analysis results"""
    type: BackgroundType
    dominant_colors: List[Tuple[int, int, int]]
    confidence: float
    complexity_score: float
    recommended_method: str
    processing_hints: Dict[str, any]

@dataclass
class ProcessingResult:
    """Processing result with metadata"""
    image: np.ndarray
    mask: np.ndarray
    confidence: float
    processing_time: float
    method_used: str
    quality_score: float
    edge_quality: float

class AdvancedBackgroundAnalyzer:
    """Advanced background analysis using multiple techniques"""
    
    def __init__(self):
        self.edge_detector = cv2.Canny
        
    def analyze_background(self, image: np.ndarray) -> BackgroundAnalysis:
        """Comprehensive background analysis"""
        h, w = image.shape[:2]
        
        # 1. Color analysis
        dominant_colors = self._analyze_colors(image)
        
        # 2. Pattern detection
        pattern_score = self._detect_patterns(image)
        
        # 3. Texture analysis
        texture_score = self._analyze_texture(image)
        
        # 4. Edge density analysis
        edge_density = self._analyze_edge_density(image)
        
        # 5. Gradient detection
        gradient_score = self._detect_gradients(image)
        
        # 6. Spatial distribution analysis
        spatial_uniformity = self._analyze_spatial_uniformity(image)
        
        # Classify background type
        bg_type, confidence = self._classify_background(
            pattern_score, texture_score, edge_density, 
            gradient_score, spatial_uniformity, dominant_colors
        )
        
        # Calculate complexity score
        complexity = (pattern_score + texture_score + edge_density) / 3.0
        
        # Recommend processing method
        method = self._recommend_method(bg_type, complexity, confidence)
        
        # Generate processing hints
        hints = self._generate_processing_hints(
            bg_type, dominant_colors, complexity, 
            pattern_score, gradient_score
        )
        
        return BackgroundAnalysis(
            type=bg_type,
            dominant_colors=dominant_colors,
            confidence=confidence,
            complexity_score=complexity,
            recommended_method=method,
            processing_hints=hints
        )
    
    def _analyze_colors(self, image: np.ndarray) -> List[Tuple[int, int, int]]:
        """Analyze dominant colors using advanced clustering"""
        # Reshape image for clustering
        pixels = image.reshape(-1, 3)
        
        # Sample for performance (use every 4th pixel)
        sample_size = min(10000, len(pixels))
        indices = np.random.choice(len(pixels), sample_size, replace=False)
        sample_pixels = pixels[indices]
        
        # K-means clustering with multiple k values
        best_colors = []
        for k in [3, 5, 8]:
            try:
                kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
                kmeans.fit(sample_pixels)
                colors = kmeans.cluster_centers_.astype(int)
                
                # Calculate color importance based on cluster size
                labels = kmeans.labels_
                unique, counts = np.unique(labels, return_counts=True)
                
                # Sort by frequency and add to results
                for i, color in enumerate(colors):
                    frequency = counts[i] / len(labels)
                    best_colors.append((tuple(color), frequency))
            except:
                continue
        
        # Sort by frequency and return top colors
        best_colors.sort(key=lambda x: x[1], reverse=True)
        return [color[0] for color in best_colors[:5]]
    
    def _detect_patterns(self, image: np.ndarray) -> float:
        """Detect repetitive patterns using autocorrelation"""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Resize for faster processing
        small = cv2.resize(gray, (256, 256))
        
        # Template matching for pattern detection
        pattern_scores = []
        
        # Check for grid patterns
        for template_size in [8, 16, 32]:
            if template_size < min(small.shape) // 4:
                template = small[:template_size, :template_size]
                result = cv2.matchTemplate(small, template, cv2.TM_CCOEFF_NORMED)
                pattern_scores.append(np.max(result[template_size:, template_size:]))
        
        return np.mean(pattern_scores) if pattern_scores else 0.0
    
    def _analyze_texture(self, image: np.ndarray) -> float:
        """Analyze texture using Local Binary Patterns"""
        from skimage.feature import local_binary_pattern
        
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Calculate LBP
        radius = 3
        n_points = 8 * radius
        lbp = local_binary_pattern(gray, n_points, radius, method='uniform')
        
        # Calculate texture uniformity
        hist, _ = np.histogram(lbp.ravel(), bins=n_points + 2, range=(0, n_points + 2))
        hist = hist.astype(float)
        hist /= (hist.sum() + 1e-7)
        
        # High entropy indicates more texture
        entropy = -np.sum(hist * np.log2(hist + 1e-7))
        
        return min(entropy / 10.0, 1.0)  # Normalize to 0-1
    
    def _analyze_edge_density(self, image: np.ndarray) -> float:
        """Calculate edge density using multiple edge detectors"""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Multiple edge detection methods
        edges_canny = cv2.Canny(gray, 50, 150)
        edges_sobel = cv2.Sobel(gray, cv2.CV_64F, 1, 1, ksize=3)
        edges_sobel = np.uint8(np.absolute(edges_sobel))
        
        # Combine edges
        combined_edges = cv2.bitwise_or(edges_canny, edges_sobel)
        
        # Calculate density
        edge_density = np.sum(combined_edges > 0) / combined_edges.size
        
        return edge_density
    
    def _detect_gradients(self, image: np.ndarray) -> float:
        """Detect gradient backgrounds"""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Calculate gradients in multiple directions
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        
        # Calculate gradient magnitude
        grad_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        
        # Check for linear gradients
        h, w = gray.shape
        
        # Horizontal gradient test
        horizontal_grad = np.mean(np.abs(np.diff(gray, axis=1)))
        
        # Vertical gradient test  
        vertical_grad = np.mean(np.abs(np.diff(gray, axis=0)))
        
        # Radial gradient test (from center)
        center_x, center_y = w // 2, h // 2
        y, x = np.ogrid[:h, :w]
        distance = np.sqrt((x - center_x)**2 + (y - center_y)**2)
        
        # Correlation with distance indicates radial gradient
        radial_correlation = np.corrcoef(gray.flatten(), distance.flatten())[0, 1]
        radial_correlation = abs(radial_correlation) if not np.isnan(radial_correlation) else 0
        
        gradient_score = max(horizontal_grad, vertical_grad, radial_correlation * 100) / 100.0
        return min(gradient_score, 1.0)
    
    def _analyze_spatial_uniformity(self, image: np.ndarray) -> float:
        """Analyze spatial uniformity of colors"""
        # Divide image into regions and check color consistency
        h, w = image.shape[:2]
        region_size = 32
        
        uniformity_scores = []
        
        for y in range(0, h - region_size, region_size):
            for x in range(0, w - region_size, region_size):
                region = image[y:y+region_size, x:x+region_size]
                
                # Calculate color variance in region
                color_var = np.var(region.reshape(-1, 3), axis=0)
                avg_variance = np.mean(color_var)
                
                # Lower variance = higher uniformity
                uniformity = 1.0 / (1.0 + avg_variance / 100.0)
                uniformity_scores.append(uniformity)
        
        return np.mean(uniformity_scores) if uniformity_scores else 0.5
    
    def _classify_background(self, pattern_score: float, texture_score: float,
                           edge_density: float, gradient_score: float,
                           spatial_uniformity: float, colors: List) -> Tuple[BackgroundType, float]:
        """Classify background type based on analysis"""
        
        # Decision tree for classification
        if spatial_uniformity > 0.8 and len(colors) <= 2:
            return BackgroundType.SOLID_COLOR, 0.9
        
        if gradient_score > 0.6:
            return BackgroundType.GRADIENT, 0.8
        
        if pattern_score > 0.5:
            return BackgroundType.PATTERN, 0.8
        
        if texture_score > 0.6:
            return BackgroundType.TEXTURED, 0.7
        
        if edge_density > 0.3 and spatial_uniformity < 0.4:
            return BackgroundType.COMPLEX, 0.6
        
        # Default to solid color with lower confidence
        return BackgroundType.SOLID_COLOR, 0.5
    
    def _recommend_method(self, bg_type: BackgroundType, complexity: float, confidence: float) -> str:
        """Recommend processing method based on analysis"""
        if bg_type == BackgroundType.SOLID_COLOR and confidence > 0.8:
            return "color_threshold"
        elif bg_type == BackgroundType.GRADIENT:
            return "ai_model_rmbg"
        elif bg_type == BackgroundType.PATTERN:
            return "ai_model_u2net"
        elif bg_type == BackgroundType.TEXTURED:
            return "ai_model_sam"
        elif complexity > 0.7:
            return "ai_model_ensemble"
        else:
            return "ai_model_rmbg"
    
    def _generate_processing_hints(self, bg_type: BackgroundType, colors: List,
                                 complexity: float, pattern_score: float,
                                 gradient_score: float) -> Dict[str, any]:
        """Generate processing hints for optimization"""
        hints = {
            "background_type": bg_type.value,
            "complexity": complexity,
            "primary_bg_color": colors[0] if colors else [255, 255, 255],
            "use_edge_refinement": complexity > 0.5,
            "batch_processing": True,
            "quality_level": ProcessingQuality.HIGH_QUALITY.value if complexity > 0.7 else ProcessingQuality.BALANCED.value
        }
        
        if bg_type == BackgroundType.GRADIENT:
            hints["gradient_direction"] = "radial" if gradient_score > 0.6 else "linear"
        
        if bg_type == BackgroundType.PATTERN:
            hints["pattern_strength"] = pattern_score
            hints["use_pattern_suppression"] = pattern_score > 0.7
        
        return hints

class AIModelManager:
    """Manages multiple AI models for background removal"""
    
    def __init__(self, models_dir: str = "models"):
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(exist_ok=True)
        self.loaded_models = {}
        self.device = self._detect_device()
        
    def _detect_device(self) -> str:
        """Detect best available device"""
        if torch.cuda.is_available():
            return "cuda"
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            return "mps"
        else:
            return "cpu"
    
    def load_model(self, model_name: str) -> any:
        """Load AI model with caching"""
        if model_name in self.loaded_models:
            return self.loaded_models[model_name]
        
        model_path = self.models_dir / f"{model_name}.onnx"
        
        if not model_path.exists():
            logger.warning(f"Model {model_name} not found at {model_path}")
            return None
        
        try:
            # Configure ONNX Runtime providers
            providers = ['CPUExecutionProvider']
            if self.device == 'cuda':
                providers = ['CUDAExecutionProvider', 'CPUExecutionProvider']
            elif self.device == 'mps':
                providers = ['CoreMLExecutionProvider', 'CPUExecutionProvider']
            
            session = ort.InferenceSession(str(model_path), providers=providers)
            self.loaded_models[model_name] = session
            logger.info(f"Loaded model {model_name} on {self.device}")
            return session
            
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {e}")
            return None

class AdvancedEdgeRefinement:
    """Advanced edge refinement techniques"""
    
    @staticmethod
    def guided_filter_refinement(image: np.ndarray, mask: np.ndarray, radius: int = 8, eps: float = 1e-3) -> np.ndarray:
        """Apply guided filter for edge-aware smoothing"""
        try:
            import cv2
            guide = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            refined_mask = cv2.ximgproc.guidedFilter(guide, mask.astype(np.float32), radius, eps)
            return np.clip(refined_mask, 0, 1)
        except:
            # Fallback to bilateral filter
            return AdvancedEdgeRefinement.bilateral_refinement(mask)
    
    @staticmethod
    def bilateral_refinement(mask: np.ndarray, d: int = 9, sigma_color: float = 75, sigma_space: float = 75) -> np.ndarray:
        """Apply bilateral filter for edge preservation"""
        mask_8bit = (mask * 255).astype(np.uint8)
        refined = cv2.bilateralFilter(mask_8bit, d, sigma_color, sigma_space)
        return refined.astype(np.float32) / 255.0
    
    @staticmethod
    def morphological_refinement(mask: np.ndarray, kernel_size: int = 3) -> np.ndarray:
        """Apply morphological operations for clean edges"""
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
        
        # Close small holes
        mask_uint8 = (mask * 255).astype(np.uint8)
        closed = cv2.morphologyEx(mask_uint8, cv2.MORPH_CLOSE, kernel)
        
        # Remove small noise
        opened = cv2.morphologyEx(closed, cv2.MORPH_OPEN, kernel)
        
        return opened.astype(np.float32) / 255.0
    
    @staticmethod
    def alpha_matting_refinement(image: np.ndarray, trimap: np.ndarray) -> np.ndarray:
        """Apply alpha matting for smooth transitions"""
        try:
            from scipy.sparse import diags
            from scipy.sparse.linalg import spsolve
            
            h, w = image.shape[:2]
            img_flat = image.reshape(-1, 3)
            trimap_flat = trimap.flatten()
            
            # Create Laplacian matrix (simplified version)
            # In production, use proper alpha matting libraries
            alpha = trimap_flat.copy()
            
            # Smooth unknown regions
            unknown_mask = (trimap_flat > 0.1) & (trimap_flat < 0.9)
            if np.any(unknown_mask):
                # Simple smoothing for unknown regions
                alpha_2d = alpha.reshape(h, w)
                smoothed = cv2.GaussianBlur(alpha_2d, (5, 5), 1.0)
                alpha = smoothed.flatten()
            
            return alpha.reshape(h, w)
            
        except:
            # Fallback to Gaussian smoothing
            return cv2.GaussianBlur(trimap, (5, 5), 1.0)

class QualityAssessment:
    """Quality assessment for processed images"""
    
    @staticmethod
    def assess_mask_quality(mask: np.ndarray, image: np.ndarray) -> Dict[str, float]:
        """Assess the quality of extracted mask"""
        # Edge quality
        edges = cv2.Canny((mask * 255).astype(np.uint8), 50, 150)
        edge_quality = np.sum(edges > 0) / edges.size
        
        # Smoothness
        grad_x = cv2.Sobel(mask, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(mask, cv2.CV_64F, 0, 1, ksize=3)
        smoothness = 1.0 / (1.0 + np.mean(np.sqrt(grad_x**2 + grad_y**2)))
        
        # Coverage (how much of the image is foreground)
        coverage = np.mean(mask)
        
        # Contrast with background
        if coverage > 0.1:
            fg_pixels = image[mask > 0.5]
            bg_pixels = image[mask < 0.5]
            if len(fg_pixels) > 0 and len(bg_pixels) > 0:
                fg_mean = np.mean(fg_pixels, axis=0)
                bg_mean = np.mean(bg_pixels, axis=0)
                contrast = np.linalg.norm(fg_mean - bg_mean) / 255.0
            else:
                contrast = 0.5
        else:
            contrast = 0.0
        
        # Overall quality score
        quality_score = (edge_quality + smoothness + min(coverage * 2, 1.0) + contrast) / 4.0
        
        return {
            "edge_quality": edge_quality,
            "smoothness": smoothness,
            "coverage": coverage,
            "contrast": contrast,
            "overall_quality": quality_score
        }

class AdvancedBackgroundRemover:
    """Main class for advanced background removal"""
    
    def __init__(self, models_dir: str = "models", quality: ProcessingQuality = ProcessingQuality.BALANCED):
        self.analyzer = AdvancedBackgroundAnalyzer()
        self.model_manager = AIModelManager(models_dir)
        self.quality = quality
        self.processing_stats = {"total_processed": 0, "avg_time": 0.0, "success_rate": 0.0}
        
    def remove_background(self, image: Union[np.ndarray, str, Path], 
                         method: Optional[str] = None,
                         custom_analysis: Optional[BackgroundAnalysis] = None) -> ProcessingResult:
        """Main background removal function"""
        start_time = time.time()
        
        # Load image if path provided
        if isinstance(image, (str, Path)):
            image = np.array(Image.open(image).convert('RGB'))
        
        # Analyze background if not provided
        if custom_analysis is None:
            logger.info("🔍 Analyzing background...")
            analysis = self.analyzer.analyze_background(image)
        else:
            analysis = custom_analysis
        
        # Choose processing method
        if method is None:
            method = analysis.recommended_method
        
        logger.info(f"🎨 Processing with method: {method}")
        logger.info(f"📊 Background type: {analysis.type.value}, Confidence: {analysis.confidence:.2f}")
        
        # Process based on method
        if method == "color_threshold":
            result_mask = self._color_threshold_removal(image, analysis)
        elif method == "ai_model_rmbg":
            result_mask = self._ai_model_removal(image, "rmbg-1.4")
        elif method == "ai_model_u2net":
            result_mask = self._ai_model_removal(image, "u2net")
        elif method == "ai_model_sam":
            result_mask = self._ai_model_removal(image, "sam-mobile")
        elif method == "ai_model_ensemble":
            result_mask = self._ensemble_removal(image, analysis)
        else:
            # Fallback to traditional method
            result_mask = self._traditional_removal(image, analysis)
        
        # Apply edge refinement if recommended
        if analysis.processing_hints.get("use_edge_refinement", False):
            result_mask = self._apply_edge_refinement(image, result_mask, analysis)
        
        # Special handling for black backgrounds
        if analysis.type == BackgroundType.SOLID_COLOR or np.mean(analysis.dominant_colors[0] if analysis.dominant_colors else [0, 0, 0]) < 50:
            # Check if the dominant color is black or very dark
            logger.info("🖤 Applying enhanced black background removal")
            result_mask = self._enhance_black_background_removal(image, result_mask)
        
        # Create RGBA output
        rgba_output = self._create_rgba_output(image, result_mask)
        
        # Assess quality
        quality_metrics = QualityAssessment.assess_mask_quality(result_mask, image)
        
        processing_time = time.time() - start_time
        
        # Update stats
        self._update_stats(processing_time, quality_metrics["overall_quality"])
        
        return ProcessingResult(
            image=rgba_output,
            mask=result_mask,
            confidence=analysis.confidence,
            processing_time=processing_time,
            method_used=method,
            quality_score=quality_metrics["overall_quality"],
            edge_quality=quality_metrics["edge_quality"]
        )
    
    def _color_threshold_removal(self, image: np.ndarray, analysis: BackgroundAnalysis) -> np.ndarray:
        """Advanced color threshold-based removal"""
        primary_bg = np.array(analysis.processing_hints["primary_bg_color"])
        
        # Check if we're dealing with a black/very dark background
        is_black_bg = np.mean(primary_bg) < 30
        
        # Multi-threshold approach
        masks = []
        
        # 1. Euclidean distance threshold - more sensitive for black backgrounds
        diff = np.linalg.norm(image - primary_bg, axis=2)
        if is_black_bg:
            # For black backgrounds, be more aggressive
            threshold = 15 if analysis.complexity_score < 0.5 else 25
        else:
            threshold = 30 if analysis.complexity_score < 0.5 else 50
        mask1 = diff > threshold
        masks.append(mask1)
        
        # 2. Per-channel threshold - adjusted for black backgrounds
        for i in range(3):
            channel_diff = np.abs(image[:,:,i] - primary_bg[i])
            if is_black_bg:
                mask_channel = channel_diff > 10  # More sensitive for black
            else:
                mask_channel = channel_diff > 20
            masks.append(mask_channel)
        
        # 3. HSV threshold for better color separation
        image_uint8 = image.astype(np.uint8)
        primary_bg_uint8 = primary_bg.astype(np.uint8)
        hsv = cv2.cvtColor(image_uint8, cv2.COLOR_RGB2HSV)
        bg_hsv = cv2.cvtColor(primary_bg_uint8.reshape(1,1,3), cv2.COLOR_RGB2HSV)[0,0]
        hsv_diff = np.abs(hsv - bg_hsv)
        
        if is_black_bg:
            # For black backgrounds, focus more on value (brightness) differences
            hsv_mask = (hsv_diff[:,:,0] > 5) | (hsv_diff[:,:,1] > 20) | (hsv_diff[:,:,2] > 15)
        else:
            hsv_mask = (hsv_diff[:,:,0] > 10) | (hsv_diff[:,:,1] > 30) | (hsv_diff[:,:,2] > 30)
        masks.append(hsv_mask)
        
        # 4. Special black background mask
        if is_black_bg:
            # Any pixel that's significantly brighter than pure black is likely foreground
            brightness = np.mean(image, axis=2)
            black_specific_mask = brightness > 25
            masks.append(black_specific_mask)
        
        # Combine masks
        final_mask = np.zeros_like(mask1, dtype=float)
        for mask in masks:
            final_mask += mask.astype(float)
        
        final_mask = final_mask / len(masks)
        
        # For black backgrounds, apply a lower threshold to be more inclusive
        if is_black_bg:
            final_mask = (final_mask > 0.3).astype(float)
        else:
            final_mask = (final_mask > 0.5).astype(float)
        
        # Apply morphological operations
        final_mask = AdvancedEdgeRefinement.morphological_refinement(final_mask)
        
        return final_mask
    
    def _ai_model_removal(self, image: np.ndarray, model_name: str) -> np.ndarray:
        """AI model-based background removal"""
        model = self.model_manager.load_model(model_name)
        
        if model is None:
            logger.warning(f"Model {model_name} not available, falling back to traditional method")
            return self._traditional_removal(image, None)
        
        try:
            # Preprocess image for model
            input_tensor = self._preprocess_for_model(image, model)
            
            # Run inference
            input_name = model.get_inputs()[0].name
            outputs = model.run(None, {input_name: input_tensor})
            
            # Postprocess output
            mask = self._postprocess_model_output(outputs[0], image.shape[:2])
            
            return mask
            
        except Exception as e:
            logger.error(f"AI model processing failed: {e}")
            return self._traditional_removal(image, None)
    
    def _ensemble_removal(self, image: np.ndarray, analysis: BackgroundAnalysis) -> np.ndarray:
        """Ensemble method combining multiple approaches"""
        masks = []
        weights = []
        
        # Try multiple methods
        methods_to_try = [
            ("color_threshold", 0.3),
            ("ai_model_rmbg", 0.4),
            ("ai_model_u2net", 0.3)
        ]
        
        for method, weight in methods_to_try:
            try:
                if method == "color_threshold":
                    mask = self._color_threshold_removal(image, analysis)
                elif method.startswith("ai_model_"):
                    model_name = method.replace("ai_model_", "")
                    mask = self._ai_model_removal(image, model_name)
                else:
                    continue
                
                masks.append(mask)
                weights.append(weight)
                
            except Exception as e:
                logger.warning(f"Method {method} failed in ensemble: {e}")
                continue
        
        if not masks:
            return self._traditional_removal(image, analysis)
        
        # Weighted average of masks
        weights = np.array(weights)
        weights = weights / np.sum(weights)  # Normalize
        
        ensemble_mask = np.zeros_like(masks[0])
        for mask, weight in zip(masks, weights):
            ensemble_mask += mask * weight
        
        return np.clip(ensemble_mask, 0, 1)
    
    def _traditional_removal(self, image: np.ndarray, analysis: Optional[BackgroundAnalysis]) -> np.ndarray:
        """Enhanced traditional background removal"""
        if analysis is None:
            analysis = self.analyzer.analyze_background(image)
        
        # Use color threshold as fallback
        return self._color_threshold_removal(image, analysis)
    
    def _apply_edge_refinement(self, image: np.ndarray, mask: np.ndarray, analysis: BackgroundAnalysis) -> np.ndarray:
        """Apply advanced edge refinement"""
        if self.quality == ProcessingQuality.FAST:
            return AdvancedEdgeRefinement.morphological_refinement(mask)
        elif self.quality == ProcessingQuality.BALANCED:
            return AdvancedEdgeRefinement.bilateral_refinement(mask)
        elif self.quality == ProcessingQuality.HIGH_QUALITY:
            refined = AdvancedEdgeRefinement.guided_filter_refinement(image, mask)
            return AdvancedEdgeRefinement.morphological_refinement(refined)
        else:  # ULTRA quality
            refined = AdvancedEdgeRefinement.guided_filter_refinement(image, mask, radius=12, eps=1e-4)
            alpha_matted = AdvancedEdgeRefinement.alpha_matting_refinement(image, refined)
            return AdvancedEdgeRefinement.morphological_refinement(alpha_matted)
    
    def _preprocess_for_model(self, image: np.ndarray, model: any) -> np.ndarray:
        """Preprocess image for AI model input"""
        if model is None:
            return image
        # Get model input shape (fallback for missing ONNX)
        try:
            input_shape = model.get_inputs()[0].shape
        except:
            input_shape = [1, 3, 512, 512]  # Default shape
        target_size = (input_shape[2], input_shape[3])  # Height, Width
        
        # Resize image
        resized = cv2.resize(image, (target_size[1], target_size[0]))
        
        # Normalize to [0, 1]
        normalized = resized.astype(np.float32) / 255.0
        
        # Convert to NCHW format
        transposed = np.transpose(normalized, (2, 0, 1))
        batched = np.expand_dims(transposed, axis=0)
        
        return batched
    
    def _postprocess_model_output(self, output: np.ndarray, target_shape: Tuple[int, int]) -> np.ndarray:
        """Postprocess AI model output"""
        # Remove batch dimension
        if output.ndim == 4:
            output = output[0]
        
        # Get alpha channel (usually first or last channel)
        if output.ndim == 3:
            if output.shape[0] == 1:
                alpha = output[0]
            else:
                alpha = output[0]  # Assume first channel is alpha
        else:
            alpha = output
        
        # Resize to target shape
        if alpha.shape != target_shape:
            alpha = cv2.resize(alpha, (target_shape[1], target_shape[0]))
        
        # Ensure values are in [0, 1] range
        alpha = np.clip(alpha, 0, 1)
        
        # Apply threshold for better black background removal
        # This helps with icons that have black backgrounds
        if self.quality == ProcessingQuality.ULTRA:
            # For ultra quality, use a lower threshold to preserve more details
            alpha = np.where(alpha > 0.1, alpha, 0)
        else:
            # Standard threshold
            alpha = np.where(alpha > 0.15, alpha, 0)
        
        return alpha
    
    def _enhance_black_background_removal(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Enhanced removal specifically for black/dark backgrounds"""
        # Convert to grayscale for better black detection
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Multi-threshold approach for better black background detection
        # 1. Very dark pixels (pure black to very dark gray)
        very_dark_mask = (gray < 20).astype(np.float32)
        
        # 2. Dark pixels (including dark grays)
        dark_mask = (gray < 40).astype(np.float32)
        
        # 3. Check RGB channels individually for better color accuracy
        # Sometimes black backgrounds have slight color tints
        r, g, b = cv2.split(image)
        color_dark_mask = ((r < 25) & (g < 25) & (b < 25)).astype(np.float32)
        
        # 4. Edge detection to preserve icon boundaries
        edges = cv2.Canny(gray, 30, 100)
        edge_mask = (edges > 0).astype(np.float32)
        
        # Dilate edge mask to protect icon boundaries
        kernel = np.ones((3, 3), np.uint8)
        edge_protection = cv2.dilate(edge_mask, kernel, iterations=2)
        
        # Combine masks intelligently
        # Start with the AI mask
        enhanced_mask = mask.copy()
        
        # Remove very dark areas that are not near edges
        enhanced_mask = np.where((very_dark_mask > 0) & (edge_protection == 0), 0, enhanced_mask)
        
        # For moderately dark areas, reduce confidence but don't remove completely
        enhanced_mask = np.where((dark_mask > 0) & (edge_protection == 0), enhanced_mask * 0.3, enhanced_mask)
        
        # Use color-based dark mask for additional refinement
        enhanced_mask = np.where((color_dark_mask > 0) & (edge_protection == 0), 
                                np.minimum(enhanced_mask * 0.5, 0.2), enhanced_mask)
        
        # Post-processing to clean up the mask
        # Remove small isolated regions (noise)
        enhanced_mask_uint8 = (enhanced_mask * 255).astype(np.uint8)
        
        # Find contours and remove small ones
        contours, _ = cv2.findContours(enhanced_mask_uint8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        min_area = 100  # Minimum area to keep
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area < min_area:
                cv2.drawContours(enhanced_mask_uint8, [contour], -1, 0, -1)
        
        # Convert back to float
        enhanced_mask = enhanced_mask_uint8.astype(np.float32) / 255.0
        
        # Final morphological operations for smooth edges
        kernel_small = np.ones((2, 2), np.uint8)
        enhanced_mask = cv2.morphologyEx(enhanced_mask, cv2.MORPH_CLOSE, kernel_small)
        enhanced_mask = cv2.morphologyEx(enhanced_mask, cv2.MORPH_OPEN, kernel_small)
        
        # Smooth the mask edges
        enhanced_mask = cv2.GaussianBlur(enhanced_mask, (3, 3), 0.5)
        
        return np.clip(enhanced_mask, 0, 1)
    
    def _create_rgba_output(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Create RGBA output with transparency"""
        h, w = image.shape[:2]
        rgba = np.zeros((h, w, 4), dtype=np.uint8)
        
        rgba[:,:,:3] = image
        rgba[:,:,3] = (mask * 255).astype(np.uint8)
        
        return rgba
    
    def _update_stats(self, processing_time: float, quality_score: float):
        """Update processing statistics"""
        self.processing_stats["total_processed"] += 1
        
        # Update average time
        n = self.processing_stats["total_processed"]
        prev_avg = self.processing_stats["avg_time"]
        self.processing_stats["avg_time"] = ((n - 1) * prev_avg + processing_time) / n
        
        # Update success rate (quality > 0.5 considered success)
        success = 1 if quality_score > 0.5 else 0
        prev_success_rate = self.processing_stats["success_rate"]
        self.processing_stats["success_rate"] = ((n - 1) * prev_success_rate + success) / n
    
    def batch_process(self, images: List[Union[str, Path, np.ndarray]], 
                     output_dir: Union[str, Path],
                     max_workers: int = 4) -> List[ProcessingResult]:
        """Batch process multiple images with parallel execution"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        results = []
        
        def process_single(image_input):
            if isinstance(image_input, (str, Path)):
                image_path = Path(image_input)
                image = np.array(Image.open(image_path).convert('RGB'))
                output_name = image_path.stem
            else:
                image = image_input
                output_name = f"image_{len(results)}"
            
            # Process image
            result = self.remove_background(image)
            
            # Save result
            output_file = output_path / f"{output_name}_removed.png"
            Image.fromarray(result.image).save(output_file)
            
            # Save mask
            mask_file = output_path / f"{output_name}_mask.png"
            Image.fromarray((result.mask * 255).astype(np.uint8)).save(mask_file)
            
            logger.info(f"✅ Processed {output_name} - Quality: {result.quality_score:.2f}, Time: {result.processing_time:.2f}s")
            
            return result
        
        # Process in parallel
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_image = {executor.submit(process_single, img): img for img in images}
            
            for future in concurrent.futures.as_completed(future_to_image):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"Failed to process image: {e}")
        
        # Save batch summary
        summary = {
            "total_images": len(images),
            "successful_processes": len(results),
            "average_quality": np.mean([r.quality_score for r in results]) if results else 0,
            "average_time": np.mean([r.processing_time for r in results]) if results else 0,
            "methods_used": list(set([r.method_used for r in results])),
            "processing_stats": self.processing_stats
        }
        
        with open(output_path / "batch_summary.json", 'w') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"🎉 Batch processing complete! {len(results)}/{len(images)} images processed successfully")
        
        return results
    
    def create_demo_showcase(self, test_images_dir: Union[str, Path], output_dir: Union[str, Path]):
        """Create an impressive demonstration showcase"""
        test_path = Path(test_images_dir)
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        logger.info("🎨 Creating Advanced AI Background Removal Showcase")
        logger.info("=" * 80)
        
        # Find test images
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
        test_images = []
        for ext in image_extensions:
            test_images.extend(test_path.glob(f"*{ext}"))
            test_images.extend(test_path.glob(f"*{ext.upper()}"))
        
        if not test_images:
            logger.warning("No test images found. Creating synthetic examples...")
            self._create_synthetic_examples(output_path)
            return
        
        # Process different quality levels
        quality_levels = [ProcessingQuality.FAST, ProcessingQuality.BALANCED, 
                         ProcessingQuality.HIGH_QUALITY, ProcessingQuality.ULTRA]
        
        showcase_results = {}
        
        for quality in quality_levels:
            logger.info(f"\n🔥 Processing with {quality.value.upper()} quality...")
            
            # Create processor with specific quality
            processor = AdvancedBackgroundRemover(quality=quality)
            
            quality_output = output_path / quality.value
            results = processor.batch_process(test_images[:5], quality_output, max_workers=2)
            
            showcase_results[quality.value] = {
                "avg_time": np.mean([r.processing_time for r in results]),
                "avg_quality": np.mean([r.quality_score for r in results]),
                "methods_used": list(set([r.method_used for r in results]))
            }
        
        # Create comparison showcase
        self._create_comparison_showcase(showcase_results, output_path)
        
        logger.info("\n🌟 Showcase complete! Check the output directory for impressive results!")
    
    def _create_synthetic_examples(self, output_path: Path):
        """Create synthetic examples for demonstration"""
        # Create examples with different background types
        examples = [
            self._create_solid_bg_example(),
            self._create_gradient_bg_example(),
            self._create_pattern_bg_example(),
            self._create_textured_bg_example()
        ]
        
        for i, (image, bg_type) in enumerate(examples):
            # Save original
            Image.fromarray(image).save(output_path / f"example_{i}_{bg_type}.png")
            
            # Process with AI
            result = self.remove_background(image)
            
            # Save result
            Image.fromarray(result.image).save(output_path / f"example_{i}_{bg_type}_removed.png")
            
            logger.info(f"✨ Created {bg_type} example - Quality: {result.quality_score:.2f}")
    
    def _create_solid_bg_example(self) -> Tuple[np.ndarray, str]:
        """Create example with solid background"""
        img = np.full((400, 400, 3), [50, 50, 50], dtype=np.uint8)  # Dark gray background
        
        # Draw a colorful circle (icon)
        center = (200, 200)
        cv2.circle(img, center, 80, (255, 100, 100), -1)  # Red circle
        cv2.circle(img, center, 60, (100, 255, 100), -1)  # Green inner circle
        cv2.circle(img, center, 40, (100, 100, 255), -1)  # Blue center
        
        return img, "solid_background"
    
    def _create_gradient_bg_example(self) -> Tuple[np.ndarray, str]:
        """Create example with gradient background"""
        h, w = 400, 400
        img = np.zeros((h, w, 3), dtype=np.uint8)
        
        # Create radial gradient
        center_x, center_y = w // 2, h // 2
        for y in range(h):
            for x in range(w):
                distance = np.sqrt((x - center_x)**2 + (y - center_y)**2)
                intensity = max(0, 255 - distance)
                img[y, x] = [intensity // 3, intensity // 2, intensity]
        
        # Draw a star shape
        pts = np.array([[200, 150], [220, 190], [260, 190], [230, 220], 
                       [240, 260], [200, 240], [160, 260], [170, 220], 
                       [140, 190], [180, 190]], np.int32)
        cv2.fillPoly(img, [pts], (255, 255, 100))
        
        return img, "gradient_background"
    
    def _create_pattern_bg_example(self) -> Tuple[np.ndarray, str]:
        """Create example with pattern background"""
        img = np.full((400, 400, 3), [200, 200, 200], dtype=np.uint8)
        
        # Create checkerboard pattern
        for y in range(0, 400, 40):
            for x in range(0, 400, 40):
                if (x // 40 + y // 40) % 2 == 0:
                    img[y:y+40, x:x+40] = [150, 150, 150]
        
        # Draw a diamond shape
        pts = np.array([[200, 120], [280, 200], [200, 280], [120, 200]], np.int32)
        cv2.fillPoly(img, [pts], (255, 150, 0))
        
        # Add inner details
        cv2.circle(img, (200, 200), 30, (0, 255, 255), -1)
        
        return img, "pattern_background"
    
    def _create_textured_bg_example(self) -> Tuple[np.ndarray, str]:
        """Create example with textured background"""
        # Create noise texture
        noise = np.random.randint(0, 100, (400, 400, 3), dtype=np.uint8)
        base = np.full((400, 400, 3), [100, 120, 140], dtype=np.uint8)
        img = cv2.addWeighted(base, 0.7, noise, 0.3, 0)
        
        # Draw a heart shape
        heart_pts = []
        for t in np.linspace(0, 2*np.pi, 100):
            x = 16 * np.sin(t)**3
            y = 13 * np.cos(t) - 5 * np.cos(2*t) - 2 * np.cos(3*t) - np.cos(4*t)
            heart_pts.append([int(x * 3 + 200), int(-y * 3 + 200)])
        
        heart_pts = np.array(heart_pts, np.int32)
        cv2.fillPoly(img, [heart_pts], (255, 100, 150))
        
        return img, "textured_background"
    
    def _create_comparison_showcase(self, results: Dict, output_path: Path):
        """Create visual comparison showcase"""
        # Create performance comparison chart
        comparison_data = {
            "Quality Levels": list(results.keys()),
            "Average Time (s)": [results[k]["avg_time"] for k in results.keys()],
            "Average Quality": [results[k]["avg_quality"] for k in results.keys()]
        }
        
        # Save comparison data
        with open(output_path / "performance_comparison.json", 'w') as f:
            json.dump(comparison_data, f, indent=2)
        
        # Create summary report
        report = f"""
🎨 Advanced AI Background Removal - Performance Report
=====================================================

Processing Quality Comparison:
{'-' * 50}
"""
        
        for quality, data in results.items():
            report += f"""
{quality.upper()}:
  • Average Processing Time: {data['avg_time']:.3f}s
  • Average Quality Score: {data['avg_quality']:.3f}
  • Methods Used: {', '.join(data['methods_used'])}
"""
        
        report += f"""
{'-' * 50}
🌟 Key Features Demonstrated:
  • Multiple AI model support (RMBG, U²-Net, SAM)
  • Intelligent background analysis and classification
  • Advanced edge refinement techniques
  • Quality assessment and optimization
  • Batch processing with parallel execution
  • Ensemble methods for complex scenarios

🚀 Recommendations:
  • FAST: Real-time applications, simple backgrounds
  • BALANCED: General purpose, good quality/speed trade-off
  • HIGH_QUALITY: Professional applications, complex backgrounds
  • ULTRA: Maximum quality, when processing time is not critical

Generated by Advanced AI Background Removal System
"""
        
        with open(output_path / "showcase_report.txt", 'w') as f:
            f.write(report)
        
        logger.info("📊 Performance comparison and report generated!")

def main():
    """Main function with comprehensive CLI interface"""
    parser = argparse.ArgumentParser(
        description="🎨 Advanced AI-Powered Background Removal System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python ai_background_remover.py input.jpg -o output.png
  python ai_background_remover.py input_dir/ -o output_dir/ --batch
  python ai_background_remover.py --demo showcase_output/
  python ai_background_remover.py input.jpg -o output.png --quality ultra --method ai_model_ensemble
        """
    )
    
    parser.add_argument('input', nargs='?', help='Input image or directory path')
    parser.add_argument('-o', '--output', help='Output file or directory path')
    parser.add_argument('--batch', action='store_true', help='Batch process directory')
    parser.add_argument('--demo', metavar='DIR', help='Create demonstration showcase in specified directory')
    parser.add_argument('--quality', choices=['fast', 'balanced', 'high_quality', 'ultra'], 
                       default='balanced', help='Processing quality level')
    parser.add_argument('--method', choices=['auto', 'color_threshold', 'ai_model_rmbg', 
                                           'ai_model_u2net', 'ai_model_sam', 'ai_model_ensemble'],
                       default='auto', help='Processing method')
    parser.add_argument('--models-dir', default='models', help='Directory containing AI models')
    parser.add_argument('--workers', type=int, default=4, help='Number of parallel workers for batch processing')
    parser.add_argument('--analyze-only', action='store_true', help='Only analyze background, don\'t process')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Create processor
    quality = ProcessingQuality(args.quality)
    processor = AdvancedBackgroundRemover(models_dir=args.models_dir, quality=quality)
    
    # Demo mode
    if args.demo:
        if args.input:
            processor.create_demo_showcase(args.input, args.demo)
        else:
            # Create synthetic demo
            demo_path = Path(args.demo)
            demo_path.mkdir(parents=True, exist_ok=True)
            processor._create_synthetic_examples(demo_path)
            processor.create_demo_showcase(demo_path, demo_path / "results")
        return
    
    if not args.input:
        parser.error("Input image or directory is required (unless using --demo)")
    
    if not args.output:
        parser.error("Output path is required")
    
    input_path = Path(args.input)
    output_path = Path(args.output)
    
    # Analysis only mode
    if args.analyze_only:
        if input_path.is_file():
            image = np.array(Image.open(input_path).convert('RGB'))
            analysis = processor.analyzer.analyze_background(image)
            
            print(f"\n🔍 Background Analysis for {input_path.name}")
            print("=" * 50)
            print(f"Type: {analysis.type.value}")
            print(f"Confidence: {analysis.confidence:.2f}")
            print(f"Complexity: {analysis.complexity_score:.2f}")
            print(f"Recommended Method: {analysis.recommended_method}")
            print(f"Dominant Colors: {analysis.dominant_colors[:3]}")
            print(f"Processing Hints: {json.dumps(analysis.processing_hints, indent=2)}")
        else:
            print("Analysis mode only works with single images")
        return
    
    # Single image processing
    if input_path.is_file():
        logger.info(f"🎨 Processing single image: {input_path}")
        
        method = None if args.method == 'auto' else args.method
        result = processor.remove_background(str(input_path), method=method)
        
        # Save result
        Image.fromarray(result.image).save(output_path)
        
        # Save mask if requested
        if args.verbose:
            mask_path = output_path.parent / f"{output_path.stem}_mask.png"
            Image.fromarray((result.mask * 255).astype(np.uint8)).save(mask_path)
        
        logger.info(f"✅ Processing complete!")
        logger.info(f"   Quality Score: {result.quality_score:.2f}")
        logger.info(f"   Processing Time: {result.processing_time:.2f}s")
        logger.info(f"   Method Used: {result.method_used}")
        logger.info(f"   Output: {output_path}")
    
    # Batch processing
    elif input_path.is_dir() or args.batch:
        logger.info(f"🚀 Batch processing directory: {input_path}")
        
        # Find all images
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
        images = []
        for ext in image_extensions:
            images.extend(input_path.glob(f"*{ext}"))
            images.extend(input_path.glob(f"*{ext.upper()}"))
        
        if not images:
            logger.error("No images found in directory")
            return
        
        logger.info(f"Found {len(images)} images to process")
        
        # Process batch
        results = processor.batch_process(images, output_path, max_workers=args.workers)
        
        logger.info(f"🎉 Batch processing complete! {len(results)} images processed")
    
    else:
        parser.error(f"Input path {input_path} is neither a file nor a directory")

if __name__ == "__main__":
    main()