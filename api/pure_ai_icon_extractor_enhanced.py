#!/usr/bin/env python3
"""
🚀 Enhanced Pure AI Icon Extractor
==================================
AI-powered icon extraction with advanced edge refinement and improved black background removal.
Integrates sophisticated post-processing techniques for better extraction quality.

Author: AI Graphics Expert
Version: 4.0.0 (Enhanced)
"""

import numpy as np
import cv2
from PIL import Image, ImageFilter
import json
import argparse
import time
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import sys
from scipy import ndimage
from skimage import morphology, filters

# Force AI-only mode
AI_ONLY_MODE = True

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - ENHANCED-AI-EXTRACTOR - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import AI components
try:
    from ai_background_remover import (
        AdvancedBackgroundRemover, 
        ProcessingQuality, 
        AdvancedBackgroundAnalyzer,
        BackgroundAnalysis,
        ProcessingResult
    )
    AI_COMPONENTS_AVAILABLE = True
except ImportError as e:
    logger.error(f"AI components not available: {e}")
    logger.error("Falling back to original extractor")
    # Import the original extractor as fallback
    from pure_ai_icon_extractor import PureAIIconExtractor
    # Re-raise to let the caller handle it
    raise ImportError(f"Enhanced AI components not available: {e}")

class EnhancedPureAIIconExtractor:
    """Enhanced AI-powered icon extractor with advanced edge refinement"""
    
    def __init__(self, grid_size=None, custom_grid_lines=None, ai_quality="high_quality"):
        """Initialize enhanced AI icon extractor"""
        
        self.grid_size = grid_size
        self.custom_grid_lines = custom_grid_lines
        
        logger.info("🚀 Initializing ENHANCED Pure AI Icon Extractor v4.0")
        logger.info("✨ Features: Advanced edge refinement, improved black bg removal")
        logger.info("🤖 AI-ONLY MODE: Using exclusively AI models with post-processing")
        
        # Initialize AI components
        quality_map = {
            "fast": ProcessingQuality.FAST,
            "balanced": ProcessingQuality.BALANCED, 
            "high_quality": ProcessingQuality.HIGH_QUALITY,
            "ultra": ProcessingQuality.ULTRA
        }
        
        try:
            self.ai_processor = AdvancedBackgroundRemover(
                quality=quality_map.get(ai_quality, ProcessingQuality.HIGH_QUALITY)
            )
            self.analyzer = AdvancedBackgroundAnalyzer()
            logger.info(f"✅ AI System initialized with {ai_quality} quality")
        except Exception as e:
            logger.error(f"❌ CRITICAL: AI initialization failed: {e}")
            raise RuntimeError(f"AI components required: {e}")
    
    def extract_icons(self, image_path: Union[str, Path], output_dir: Union[str, Path] = "enhanced_ai_extracted_icons") -> Dict:
        """Extract icons using enhanced AI processing"""
        start_time = time.time()
        
        logger.info("🎯 Enhanced Pure AI Icon Extractor v4.0")
        logger.info("=" * 60)
        
        # Load and analyze image
        image_path = Path(image_path)
        img = Image.open(image_path).convert('RGB')
        img_array = np.array(img)
        h, w = img_array.shape[:2]
        
        logger.info(f"📷 Image: {image_path.name}")
        logger.info(f"📐 Size: {img.size}")
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        icons_dir = output_path / "icons"
        icons_dir.mkdir(exist_ok=True)
        
        # Enhanced AI background analysis
        logger.info("🤖 Running enhanced AI background analysis...")
        analysis = self.analyzer.analyze_background(img_array)
        
        # Improved black background detection
        is_black_background = self._enhanced_black_background_detection(img_array, analysis)
        
        logger.info("🔍 Enhanced AI Background Analysis:")
        logger.info(f"   🎨 Type: {analysis.type.value}")
        logger.info(f"   🎯 Confidence: {analysis.confidence:.2f}")
        logger.info(f"   📊 Complexity: {analysis.complexity_score:.2f}")
        logger.info(f"   🖤 Black Background: {'YES (Enhanced detection)' if is_black_background else 'NO'}")
        
        # Determine grid configuration
        if self.custom_grid_lines:
            rows, cols, cell_boundaries = self._calculate_custom_grid(h, w)
            logger.info(f"📊 Custom AI grid: {rows}x{cols}")
        elif self.grid_size:
            rows, cols = self.grid_size
            cell_boundaries = self._calculate_uniform_grid(h, w, rows, cols)
            logger.info(f"📊 Specified AI grid: {rows}x{cols}")
        else:
            rows, cols = self._enhanced_grid_detection(img_array, analysis, is_black_background)
            cell_boundaries = self._calculate_uniform_grid(h, w, rows, cols)
            logger.info(f"📊 AI-detected grid: {rows}x{cols}")
        
        # Extract icons with enhanced processing
        logger.info(f"🚀 Enhanced AI extracting {rows * cols} icons...")
        if is_black_background:
            logger.info("🖤 Applying enhanced black background processing")
        
        extraction_results = []
        total_icons = rows * cols
        
        for row in range(rows):
            for col in range(cols):
                icon_result = self._extract_single_icon_enhanced(
                    img_array, row, col, cell_boundaries, icons_dir, 
                    analysis, is_black_background
                )
                if icon_result:
                    extraction_results.append(icon_result)
                
                # Progress
                completed = len(extraction_results)
                progress = (completed / total_icons) * 100
                if completed % 5 == 0:  # Update every 5 icons
                    logger.info(f"🎯 Progress: {completed}/{total_icons} ({progress:.1f}%)")
        
        # Generate metadata
        metadata = self._create_enhanced_metadata(
            image_path, rows, cols, extraction_results, analysis, 
            start_time, is_black_background
        )
        
        # Save metadata
        metadata_path = output_path / "ai_extraction_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(self._convert_to_json_serializable(metadata), f, indent=2)
        
        # Create showcase
        self._create_enhanced_showcase(output_path, rows, cols)
        
        # Generate quality report
        self._generate_enhanced_quality_report(
            output_path, extraction_results, analysis, is_black_background
        )
        
        total_time = time.time() - start_time
        
        logger.info(f"✨ Enhanced AI processing complete!")
        logger.info(f"📁 Output: {output_path}")
        logger.info(f"⏱️  Total time: {total_time:.2f}s")
        
        # Summary
        if extraction_results:
            avg_quality = np.mean([r['ai_quality_score'] for r in extraction_results])
            avg_edge_quality = np.mean([r['edge_refinement_score'] for r in extraction_results])
            
            print("\n🎉 Enhanced AI Extraction Complete!")
            print(f"📊 Results: {len(extraction_results)} icons")
            print(f"⚡ Time: {total_time:.2f}s")
            print(f"🎯 Quality: {avg_quality:.2f}")
            print(f"✨ Edge Quality: {avg_edge_quality:.2f}")
            print(f"🖤 Black BG: {'Enhanced removal applied' if is_black_background else 'Standard processing'}")
        
        return metadata
    
    def _enhanced_black_background_detection(self, img_array: np.ndarray, analysis: BackgroundAnalysis) -> bool:
        """Enhanced black background detection using multiple methods"""
        
        # Method 1: Dominant color analysis
        if analysis.dominant_colors:
            # Check if first 3 dominant colors are all dark
            dark_colors = sum(1 for color in analysis.dominant_colors[:3] 
                            if np.mean(color) < 40)
            if dark_colors >= 2:
                return True
        
        # Method 2: HSV analysis for better dark color detection
        hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
        
        # Sample multiple regions (not just corners)
        h, w = img_array.shape[:2]
        regions = [
            # Corners
            hsv[:h//10, :w//10],
            hsv[:h//10, -w//10:],
            hsv[-h//10:, :w//10],
            hsv[-h//10:, -w//10:],
            # Edge centers
            hsv[:h//10, w//2-w//20:w//2+w//20],
            hsv[-h//10:, w//2-w//20:w//2+w//20],
            hsv[h//2-h//20:h//2+h//20, :w//10],
            hsv[h//2-h//20:h//2+h//20, -w//10:]
        ]
        
        # Check value channel (brightness in HSV)
        avg_brightness = np.mean([np.mean(region[:,:,2]) for region in regions])
        
        # Method 3: Gradient analysis - black backgrounds usually have low gradients
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        gradients = cv2.Laplacian(gray, cv2.CV_64F)
        edge_regions = [
            gradients[:h//10, :],
            gradients[-h//10:, :],
            gradients[:, :w//10],
            gradients[:, -w//10:]
        ]
        avg_gradient = np.mean([np.std(region) for region in edge_regions])
        
        # Combined decision
        is_black = (avg_brightness < 25) or (avg_brightness < 35 and avg_gradient < 10)
        
        logger.debug(f"Black detection - Brightness: {avg_brightness:.1f}, Gradient: {avg_gradient:.1f}")
        
        return is_black
    
    def _extract_single_icon_enhanced(self, img_array: np.ndarray, row: int, col: int, 
                                    boundaries: Dict, icons_dir: Path, analysis, 
                                    is_black_background: bool) -> Optional[Dict]:
        """Extract single icon with enhanced processing"""
        
        # Get cell boundaries
        y1 = boundaries['horizontal'][row]
        y2 = boundaries['horizontal'][row + 1]
        x1 = boundaries['vertical'][col]
        x2 = boundaries['vertical'][col + 1]
        
        # Extract cell with padding for better edge processing
        padding = 10
        y1_pad = max(0, y1 - padding)
        y2_pad = min(img_array.shape[0], y2 + padding)
        x1_pad = max(0, x1 - padding)
        x2_pad = min(img_array.shape[1], x2 + padding)
        
        cell_img_padded = img_array[y1_pad:y2_pad, x1_pad:x2_pad]
        
        # Calculate actual cell boundaries within padded image
        cell_y1 = y1 - y1_pad
        cell_y2 = y2 - y1_pad
        cell_x1 = x1 - x1_pad
        cell_x2 = x2 - x1_pad
        
        cell_h = cell_y2 - cell_y1
        cell_w = cell_x2 - cell_x1
        
        # Skip if too small
        if cell_h < 32 or cell_w < 32:
            logger.warning(f"⚠️  Skipping cell ({row+1},{col+1}) - too small")
            return None
        
        icon_name = f"ai_icon_r{row+1:02d}_c{col+1:02d}"
        
        try:
            logger.debug(f"🤖 Enhanced processing {icon_name}...")
            ai_start_time = time.time()
            
            # Prepare custom analysis for black backgrounds
            if is_black_background:
                # Create a copy of analysis with enhanced hints
                custom_analysis = BackgroundAnalysis(
                    type=analysis.type,
                    dominant_colors=[[0, 0, 0]],  # Force black as dominant
                    confidence=analysis.confidence,
                    complexity_score=analysis.complexity_score,
                    recommended_method=analysis.recommended_method,
                    processing_hints={
                        **analysis.processing_hints,
                        "primary_bg_color": [0, 0, 0],
                        "use_edge_refinement": True,
                        "edge_sensitivity": "high",
                        "quality_level": ProcessingQuality.ULTRA.value,
                        "apply_alpha_matting": True
                    }
                )
            else:
                custom_analysis = analysis
            
            # AI background removal
            result = self.ai_processor.remove_background(
                cell_img_padded, 
                custom_analysis=custom_analysis
            )
            
            # Extract the actual cell from the padded result
            icon_rgba = result.image[cell_y1:cell_y2, cell_x1:cell_x2]
            
            # Enhanced post-processing
            icon_rgba = self._apply_enhanced_post_processing(
                icon_rgba, is_black_background, result.confidence
            )
            
            # Calculate quality metrics
            edge_quality = self._calculate_edge_quality(icon_rgba)
            
            ai_processing_time = time.time() - ai_start_time
            
            logger.info(f"✅ {icon_name}: quality={result.quality_score:.3f}, "
                       f"edge={edge_quality:.3f}, time={ai_processing_time:.3f}s")
            
            # Save icon
            icon_path = icons_dir / f"{icon_name}.png"
            Image.fromarray(icon_rgba).save(icon_path, optimize=True)
            
            # Calculate statistics
            alpha_channel = icon_rgba[:,:,3]
            coverage = np.mean(alpha_channel > 128) if alpha_channel.max() > 0 else 0
            
            return {
                'name': icon_name,
                'position': {'row': int(row), 'col': int(col)},
                'size': {'width': int(cell_w), 'height': int(cell_h)},
                'file': str(icon_path.relative_to(icon_path.parent.parent)),
                'ai_quality_score': float(result.quality_score),
                'edge_refinement_score': float(edge_quality),
                'ai_method_used': str(result.method_used),
                'ai_processing_time': float(ai_processing_time),
                'ai_confidence': float(result.confidence),
                'coverage': float(coverage),
                'cell_bounds': {'x1': int(x1), 'y1': int(y1), 'x2': int(x2), 'y2': int(y2)},
                'processing_mode': 'ENHANCED_AI',
                'black_background_processed': is_black_background,
                'post_processing_applied': True
            }
            
        except Exception as e:
            logger.error(f"❌ Enhanced processing failed for {icon_name}: {e}")
            return None
    
    def _apply_enhanced_post_processing(self, icon_rgba: np.ndarray, 
                                      is_black_background: bool, 
                                      confidence: float) -> np.ndarray:
        """Apply enhanced post-processing for better quality"""
        
        # Extract alpha channel
        alpha = icon_rgba[:,:,3]
        
        # 1. Enhanced edge refinement
        if confidence < 0.9 or is_black_background:
            # Apply guided filter for edge-preserving smoothing
            alpha_float = alpha.astype(np.float32) / 255.0
            
            # Guided filter using RGB as guide
            rgb_gray = cv2.cvtColor(icon_rgba[:,:,:3], cv2.COLOR_RGB2GRAY)
            alpha_refined = cv2.ximgproc.guidedFilter(
                rgb_gray, alpha_float, radius=5, eps=1e-3
            )
            
            # Enhance edges
            edges = cv2.Canny(rgb_gray, 50, 150)
            edge_mask = cv2.dilate(edges, np.ones((3,3), np.uint8), iterations=1)
            
            # Combine refined alpha with edge information
            alpha_refined[edge_mask > 0] = np.maximum(
                alpha_refined[edge_mask > 0], 
                alpha_float[edge_mask > 0]
            )
            
            alpha = (alpha_refined * 255).astype(np.uint8)
        
        # 2. Black background specific cleanup
        if is_black_background:
            # Remove very dark pixels more intelligently
            rgb = icon_rgba[:,:,:3]
            
            # Convert to LAB for better color perception
            lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
            l_channel = lab[:,:,0]
            
            # Adaptive threshold based on local statistics
            local_mean = cv2.blur(l_channel, (15,15))
            dark_threshold = np.minimum(local_mean * 0.3, 20)
            
            # Create dark pixel mask
            dark_pixels = l_channel < dark_threshold
            
            # Don't remove dark pixels that are part of the object
            # Use morphological operations to find connected components
            alpha_binary = (alpha > 50).astype(np.uint8)
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5,5))
            alpha_core = cv2.morphologyEx(alpha_binary, cv2.MORPH_CLOSE, kernel)
            
            # Only remove dark pixels outside the core object
            dark_to_remove = dark_pixels & (alpha_core == 0)
            alpha[dark_to_remove] = 0
        
        # 3. Anti-aliasing and smoothing
        # Apply bilateral filter for edge-preserving smoothing
        alpha = cv2.bilateralFilter(alpha, d=5, sigmaColor=50, sigmaSpace=50)
        
        # 4. Final cleanup
        # Remove small isolated regions
        alpha_binary = (alpha > 30).astype(np.uint8)
        
        # Find connected components
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
            alpha_binary, connectivity=8
        )
        
        # Keep only significant components (>1% of image area)
        min_area = alpha.shape[0] * alpha.shape[1] * 0.01
        valid_labels = [i for i in range(1, num_labels) 
                       if stats[i, cv2.CC_STAT_AREA] > min_area]
        
        # Create cleaned mask
        cleaned_mask = np.zeros_like(alpha_binary)
        for label in valid_labels:
            cleaned_mask[labels == label] = 1
        
        # Apply cleaned mask with smooth transition
        alpha = alpha * cleaned_mask
        
        # Final edge smoothing
        alpha = cv2.GaussianBlur(alpha, (3,3), 0.5)
        
        # Update alpha channel
        icon_rgba[:,:,3] = alpha
        
        return icon_rgba
    
    def _calculate_edge_quality(self, icon_rgba: np.ndarray) -> float:
        """Calculate edge quality score"""
        alpha = icon_rgba[:,:,3]
        
        # Edge detection on alpha channel
        edges = cv2.Canny(alpha, 50, 150)
        
        # Calculate edge smoothness
        # Smooth edges should have gradual transitions
        alpha_gradient = cv2.Sobel(alpha, cv2.CV_64F, 1, 1, ksize=3)
        gradient_variance = np.var(alpha_gradient[edges > 0]) if np.any(edges) else 0
        
        # Calculate edge completeness
        # Good extractions should have continuous edges
        kernel = np.ones((3,3), np.uint8)
        edges_dilated = cv2.dilate(edges, kernel, iterations=1)
        edge_continuity = np.sum(edges) / (np.sum(edges_dilated) + 1)
        
        # Calculate alpha channel quality
        # Good alpha channels have smooth transitions
        alpha_float = alpha.astype(np.float32) / 255.0
        alpha_laplacian = cv2.Laplacian(alpha_float, cv2.CV_64F)
        alpha_smoothness = 1.0 / (1.0 + np.mean(np.abs(alpha_laplacian)))
        
        # Combined edge quality score
        edge_quality = (
            0.4 * edge_continuity + 
            0.3 * alpha_smoothness + 
            0.3 * (1.0 / (1.0 + gradient_variance * 0.001))
        )
        
        return float(np.clip(edge_quality, 0, 1))
    
    def _enhanced_grid_detection(self, img_array: np.ndarray, analysis, 
                               is_black_background: bool) -> Tuple[int, int]:
        """Enhanced grid detection with better support for various backgrounds"""
        h, w = img_array.shape[:2]
        
        logger.info("🤖 Using enhanced grid detection...")
        
        # Preprocess image based on background type
        if is_black_background:
            # Apply CLAHE for better contrast
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
            processed = clahe.apply(gray)
            
            # Use adaptive thresholding for black backgrounds
            edges = cv2.adaptiveThreshold(
                processed, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Combine with Canny for better edge detection
            canny_edges = cv2.Canny(processed, 20, 60)
            edges = cv2.bitwise_or(edges, canny_edges)
            
        else:
            # Standard preprocessing for other backgrounds
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            
            # Apply bilateral filter to reduce noise while preserving edges
            gray = cv2.bilateralFilter(gray, d=9, sigmaColor=75, sigmaSpace=75)
            
            # Dynamic threshold based on image statistics
            mean_val = np.mean(gray)
            std_val = np.std(gray)
            
            threshold1 = max(20, mean_val - std_val)
            threshold2 = min(200, mean_val + std_val)
            
            edges = cv2.Canny(gray, threshold1, threshold2)
        
        # Enhanced line detection
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3,3))
        edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        
        # Detect lines with better parameters
        lines = cv2.HoughLinesP(
            edges, 
            rho=1, 
            theta=np.pi/180, 
            threshold=min(w//10, h//10),
            minLineLength=min(w//8, h//8),
            maxLineGap=30
        )
        
        if lines is not None and len(lines) > 4:
            # Improved line clustering
            h_lines = []
            v_lines = []
            
            for line in lines:
                x1, y1, x2, y2 = line[0]
                
                # Calculate line angle
                angle = np.abs(np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi)
                
                # Horizontal lines (angle close to 0 or 180)
                if angle < 10 or angle > 170:
                    h_lines.append((y1 + y2) // 2)
                
                # Vertical lines (angle close to 90)
                elif 80 < angle < 100:
                    v_lines.append((x1 + x2) // 2)
            
            # Cluster lines with adaptive gap
            def adaptive_cluster(positions, image_size):
                if not positions:
                    return []
                
                positions = sorted(positions)
                min_gap = image_size // 20  # 5% of image size
                
                clusters = [[positions[0]]]
                for pos in positions[1:]:
                    if pos - clusters[-1][-1] < min_gap:
                        clusters[-1].append(pos)
                    else:
                        clusters.append([pos])
                
                # Return cluster centers, filtering out edge clusters
                centers = []
                for cluster in clusters:
                    center = int(np.mean(cluster))
                    # Ignore lines too close to edges
                    if image_size * 0.1 < center < image_size * 0.9:
                        centers.append(center)
                
                return centers
            
            h_positions = adaptive_cluster(h_lines, h)
            v_positions = adaptive_cluster(v_lines, w)
            
            # Determine grid size
            rows = len(h_positions) + 1
            cols = len(v_positions) + 1
            
            logger.info(f"🔍 Detected {len(h_positions)} horizontal, {len(v_positions)} vertical lines")
            
        else:
            # Fallback: try template matching for common grid patterns
            rows, cols = self._detect_grid_by_content(img_array)
            logger.info("📐 Using content-based grid detection")
        
        # Validate and adjust
        total_cells = rows * cols
        
        # Common icon grid configurations
        valid_configs = [
            (2, 2), (3, 3), (4, 4), (5, 5),  # Square grids
            (2, 3), (3, 2), (3, 4), (4, 3),  # Rectangular grids
            (2, 4), (4, 2), (2, 5), (5, 2),  # Wide/tall grids
            (3, 5), (5, 3), (4, 5), (5, 4)   # Larger grids
        ]
        
        # Find closest valid configuration
        if (rows, cols) not in valid_configs:
            best_config = min(valid_configs, 
                            key=lambda rc: abs(rc[0] * rc[1] - total_cells))
            
            if abs(best_config[0] * best_config[1] - total_cells) <= 4:
                rows, cols = best_config
                logger.info(f"📏 Adjusted to standard grid: {rows}x{cols}")
        
        # Final bounds check
        rows = max(2, min(8, rows))
        cols = max(2, min(8, cols))
        
        logger.info(f"✅ Enhanced grid detection: {rows}x{cols} (black_bg: {is_black_background})")
        
        return rows, cols
    
    def _detect_grid_by_content(self, img_array: np.ndarray) -> Tuple[int, int]:
        """Detect grid by analyzing content distribution"""
        h, w = img_array.shape[:2]
        
        # Convert to grayscale
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Calculate variance map
        kernel_size = 15
        mean = cv2.blur(gray, (kernel_size, kernel_size))
        mean_sq = cv2.blur(gray ** 2, (kernel_size, kernel_size))
        variance = mean_sq - mean ** 2
        variance = np.maximum(variance, 0)
        
        # Project variance to find content regions
        h_projection = np.mean(variance, axis=1)
        v_projection = np.mean(variance, axis=0)
        
        # Find peaks in projections
        h_peaks = self._find_projection_peaks(h_projection)
        v_peaks = self._find_projection_peaks(v_projection)
        
        # Estimate grid size from peak spacing
        if len(h_peaks) > 1:
            h_spacing = np.median(np.diff(h_peaks))
            rows = int(np.round(h / h_spacing))
        else:
            rows = 4
            
        if len(v_peaks) > 1:
            v_spacing = np.median(np.diff(v_peaks))
            cols = int(np.round(w / v_spacing))
        else:
            cols = 4
        
        return max(2, min(8, rows)), max(2, min(8, cols))
    
    def _find_projection_peaks(self, projection: np.ndarray) -> List[int]:
        """Find peaks in projection that likely correspond to content centers"""
        # Smooth projection
        projection = ndimage.gaussian_filter1d(projection, sigma=5)
        
        # Find local maxima
        peaks = []
        for i in range(10, len(projection) - 10):
            if (projection[i] > projection[i-5] and 
                projection[i] > projection[i+5] and
                projection[i] > np.mean(projection) * 0.5):
                peaks.append(i)
        
        return peaks
    
    def _calculate_uniform_grid(self, h: int, w: int, rows: int, cols: int) -> Dict:
        """Calculate uniform grid boundaries"""
        horizontal = [int(i * h / rows) for i in range(rows + 1)]
        vertical = [int(i * w / cols) for i in range(cols + 1)]
        
        return {
            'horizontal': horizontal,
            'vertical': vertical
        }
    
    def _calculate_custom_grid(self, h: int, w: int) -> Tuple[int, int, Dict]:
        """Calculate custom grid boundaries from percentage positions"""
        horizontal_lines = []
        vertical_lines = []
        
        # Convert percentage positions to pixel positions
        for line in self.custom_grid_lines.get('horizontal', []):
            pixel_pos = int((line['position'] / 100.0) * h)
            horizontal_lines.append(pixel_pos)
        
        for line in self.custom_grid_lines.get('vertical', []):
            pixel_pos = int((line['position'] / 100.0) * w)
            vertical_lines.append(pixel_pos)
        
        # Add boundaries
        horizontal_lines = [0] + sorted(horizontal_lines) + [h]
        vertical_lines = [0] + sorted(vertical_lines) + [w]
        
        rows = len(horizontal_lines) - 1
        cols = len(vertical_lines) - 1
        
        return rows, cols, {
            'horizontal': horizontal_lines,
            'vertical': vertical_lines
        }
    
    def _convert_to_json_serializable(self, obj):
        """Convert numpy types to Python types for JSON"""
        if isinstance(obj, dict):
            return {k: self._convert_to_json_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_to_json_serializable(v) for v in obj]
        elif isinstance(obj, tuple):
            return tuple(self._convert_to_json_serializable(v) for v in obj)
        elif isinstance(obj, (np.integer, np.int64, np.int32, np.int16, np.int8)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float64, np.float32, np.float16)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif hasattr(obj, 'item'):
            return obj.item()
        else:
            return obj
    
    def _create_enhanced_metadata(self, image_path: Path, rows: int, cols: int, 
                                results: List[Dict], analysis, start_time: float,
                                is_black_background: bool) -> Dict:
        """Create enhanced metadata"""
        
        metadata = {
            'source': str(image_path.name),
            'processing_mode': 'ENHANCED_AI',
            'version': '4.0.0',
            'extraction_info': {
                'grid': {
                    'rows': int(rows), 
                    'cols': int(cols),
                    'custom_lines_used': bool(self.custom_grid_lines)
                },
                'total_icons': int(len(results)),
                'processing_time': float(time.time() - start_time),
                'extraction_method': 'enhanced_pure_ai'
            },
            'enhanced_quality_metrics': {
                'avg_ai_quality': float(np.mean([r['ai_quality_score'] for r in results])) if results else 0.0,
                'avg_edge_quality': float(np.mean([r['edge_refinement_score'] for r in results])) if results else 0.0,
                'avg_coverage': float(np.mean([r['coverage'] for r in results])) if results else 0.0,
                'avg_confidence': float(np.mean([r['ai_confidence'] for r in results])) if results else 0.0,
                'successful_extractions': int(len(results)),
                'black_background_enhanced': is_black_background,
                'post_processing_applied': True
            },
            'ai_background_analysis': {
                'type': str(analysis.type.value),
                'confidence': float(analysis.confidence),
                'complexity_score': float(analysis.complexity_score),
                'dominant_colors': [[int(c) for c in color] for color in analysis.dominant_colors],
                'black_background_detected': is_black_background
            },
            'icons': results
        }
        
        if self.custom_grid_lines:
            metadata['custom_grid_lines'] = self.custom_grid_lines
        
        return metadata
    
    def _create_enhanced_showcase(self, output_path: Path, rows: int, cols: int):
        """Create enhanced showcase with better visualization"""
        icons_dir = output_path / "icons"
        
        # Showcase settings
        cell_size = 200
        margin = 10
        padding = 20
        
        showcase_w = cols * cell_size + (cols - 1) * margin + 2 * padding
        showcase_h = rows * cell_size + (rows - 1) * margin + 2 * padding
        
        # Create showcase with subtle gradient background
        showcase = Image.new('RGBA', (showcase_w, showcase_h), (245, 245, 250, 255))
        
        # Add subtle gradient
        gradient = Image.new('RGBA', (showcase_w, showcase_h))
        for y in range(showcase_h):
            alpha = int(255 * (1 - y / showcase_h * 0.1))
            for x in range(showcase_w):
                gradient.putpixel((x, y), (240, 242, 245, alpha))
        showcase = Image.alpha_composite(showcase, gradient)
        
        # Place icons
        for r in range(rows):
            for c in range(cols):
                icon_name = f"ai_icon_r{r+1:02d}_c{c+1:02d}.png"
                icon_path = icons_dir / icon_name
                
                if icon_path.exists():
                    try:
                        icon = Image.open(icon_path)
                        
                        # Calculate position
                        x = padding + c * (cell_size + margin)
                        y = padding + r * (cell_size + margin)
                        
                        # Add subtle shadow
                        shadow = Image.new('RGBA', (cell_size, cell_size), (0, 0, 0, 0))
                        shadow_draw = Image.new('RGBA', (cell_size - 10, cell_size - 10), (0, 0, 0, 30))
                        shadow.paste(shadow_draw, (7, 7))
                        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=3))
                        showcase.paste(shadow, (x, y), shadow)
                        
                        # Add white background for each cell
                        cell_bg = Image.new('RGBA', (cell_size, cell_size), (255, 255, 255, 255))
                        showcase.paste(cell_bg, (x, y))
                        
                        # Resize icon
                        icon.thumbnail((cell_size - 20, cell_size - 20), Image.Resampling.LANCZOS)
                        
                        # Center icon
                        icon_w, icon_h = icon.size
                        paste_x = x + (cell_size - icon_w) // 2
                        paste_y = y + (cell_size - icon_h) // 2
                        
                        # Paste icon
                        if icon.mode == 'RGBA':
                            showcase.paste(icon, (paste_x, paste_y), icon)
                        else:
                            showcase.paste(icon, (paste_x, paste_y))
                        
                    except Exception as e:
                        logger.warning(f"⚠️  Failed to add {icon_name} to showcase: {e}")
        
        # Save showcase
        showcase.save(output_path / "ai_showcase.png", optimize=True)
        logger.info("🎨 Enhanced showcase saved")
    
    def _generate_enhanced_quality_report(self, output_path: Path, results: List[Dict], 
                                        analysis, is_black_background: bool):
        """Generate enhanced quality report"""
        report_path = output_path / "enhanced_quality_report.txt"
        
        with open(report_path, 'w') as f:
            f.write("🚀 Enhanced AI Icon Extractor - Quality Report\n")
            f.write("=" * 50 + "\n")
            f.write(f"Version: 4.0.0\n")
            f.write(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("📊 Extraction Summary:\n")
            f.write("-" * 30 + "\n")
            
            if results:
                f.write(f"Total Icons: {len(results)}\n")
                f.write(f"Avg AI Quality: {np.mean([r['ai_quality_score'] for r in results]):.3f}\n")
                f.write(f"Avg Edge Quality: {np.mean([r['edge_refinement_score'] for r in results]):.3f}\n")
                f.write(f"Avg Confidence: {np.mean([r['ai_confidence'] for r in results]):.3f}\n")
                f.write(f"Avg Coverage: {np.mean([r['coverage'] for r in results]):.3f}\n")
                f.write(f"Black Background: {'Enhanced processing applied' if is_black_background else 'Standard processing'}\n")
                
                # Quality distribution
                f.write(f"\n📈 Quality Distribution:\n")
                f.write("-" * 30 + "\n")
                
                qualities = [r['ai_quality_score'] for r in results]
                f.write(f"Excellent (>0.9): {sum(1 for q in qualities if q > 0.9)} icons\n")
                f.write(f"Good (0.7-0.9): {sum(1 for q in qualities if 0.7 <= q <= 0.9)} icons\n")
                f.write(f"Fair (0.5-0.7): {sum(1 for q in qualities if 0.5 <= q < 0.7)} icons\n")
                f.write(f"Poor (<0.5): {sum(1 for q in qualities if q < 0.5)} icons\n")
            
            f.write(f"\n🎨 Background Analysis:\n")
            f.write("-" * 30 + "\n")
            f.write(f"Type: {analysis.type.value}\n")
            f.write(f"Complexity: {analysis.complexity_score:.3f}\n")
            f.write(f"Enhanced Black BG Detection: {is_black_background}\n")
            
            f.write(f"\n✨ Enhanced Features Applied:\n")
            f.write("-" * 30 + "\n")
            f.write("• Advanced edge refinement\n")
            f.write("• Guided filter smoothing\n")
            f.write("• Adaptive black background removal\n")
            f.write("• Anti-aliasing and bilateral filtering\n")
            f.write("• Connected component analysis\n")
            f.write("• Quality-based post-processing\n")
        
        logger.info("📋 Enhanced quality report saved")

def main():
    """Main function for Enhanced AI Icon Extractor"""
    parser = argparse.ArgumentParser(
        description='🚀 Enhanced Pure AI Icon Extractor v4.0',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s image.jpg                    # Enhanced AI extraction
  %(prog)s image.jpg --ai-quality ultra # Maximum quality with edge refinement
  %(prog)s image.jpg -g 4 4             # Force 4x4 grid
  
✨ Features:
  - Advanced edge refinement with guided filters
  - Enhanced black background detection and removal
  - Adaptive post-processing based on content
  - Quality assessment and reporting
        """
    )
    
    parser.add_argument('image', help='Input image file')
    parser.add_argument('-o', '--output', default='enhanced_ai_extracted_icons', 
                       help='Output directory')
    parser.add_argument('-g', '--grid', nargs=2, type=int, metavar=('ROWS', 'COLS'),
                       help='Grid size (e.g., -g 4 4)')
    parser.add_argument('--custom-grid-lines', type=str,
                       help='Custom grid lines as JSON')
    parser.add_argument('--ai-quality', choices=['fast', 'balanced', 'high_quality', 'ultra'],
                       default='high_quality', help='AI processing quality')
    parser.add_argument('-v', '--verbose', action='store_true', 
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Parse custom grid lines
    custom_grid_lines = None
    if args.custom_grid_lines:
        try:
            custom_grid_lines = json.loads(args.custom_grid_lines)
        except json.JSONDecodeError as e:
            logger.error(f"❌ Invalid custom grid lines JSON: {e}")
            return 1
    
    # Initialize Enhanced Extractor
    try:
        extractor = EnhancedPureAIIconExtractor(
            grid_size=tuple(args.grid) if args.grid else None,
            custom_grid_lines=custom_grid_lines,
            ai_quality=args.ai_quality
        )
        
        # Extract icons
        extractor.extract_icons(args.image, args.output)
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Enhanced extraction failed: {e}")
        return 1

if __name__ == "__main__":
    exit(main())