#!/usr/bin/env python3
"""
Enhanced Icon Extractor - Production Integration
Integrates new enhancements with existing extraction pipeline
"""

import cv2
import numpy as np
from pathlib import Path
import logging
import time
import json
from typing import Dict, List, Tuple, Optional, Any
import io
from PIL import Image

logger = logging.getLogger(__name__)

class EnhancedIconExtractor:
    """Enhanced icon extractor with AI model preloading and improved edge detection"""
    
    def __init__(self, 
                 use_enhanced_edges: bool = True,
                 use_adaptive_thresholds: bool = True,
                 grid_size: Optional[Tuple[int, int]] = None,
                 custom_grid_lines: Optional[Dict] = None):
        
        self.use_enhanced_edges = use_enhanced_edges
        self.use_adaptive_thresholds = use_adaptive_thresholds
        self.grid_size = grid_size
        self.custom_grid_lines = custom_grid_lines
        
        # Initialize enhancement processors if available
        self.edge_detector = None
        self.threshold_calculator = None
        
        if use_enhanced_edges:
            try:
                from icon_extractor_black_bg_improved import ImprovedBlackBgEdgeDetector
                self.edge_detector = ImprovedBlackBgEdgeDetector()
                logger.info("✅ Enhanced edge detection enabled")
            except ImportError:
                logger.warning("⚠️ Enhanced edge detection not available")
                self.use_enhanced_edges = False
        
        if use_adaptive_thresholds:
            try:
                from adaptive_threshold_calculator import AdaptiveThresholdCalculator
                self.threshold_calculator = AdaptiveThresholdCalculator()
                logger.info("✅ Adaptive thresholds enabled")
            except ImportError:
                logger.warning("⚠️ Adaptive thresholds not available")
                self.use_adaptive_thresholds = False
    
    def extract_icons(self, image_path: Path, output_dir: Path) -> Dict[str, Any]:
        """Extract icons with enhanced processing"""
        
        start_time = time.time()
        
        # Load image
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        img_array = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        h, w = img_array.shape[:2]
        
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        icons_dir = output_path / "icons"
        icons_dir.mkdir(exist_ok=True)
        
        # Analyze image characteristics
        is_black_background = self._detect_black_background(img_array)
        complexity_score = self._calculate_complexity_score(img_array)
        
        # Calculate adaptive thresholds if enabled
        thresholds = {}
        if self.use_adaptive_thresholds and self.threshold_calculator:
            thresholds = self.threshold_calculator.calculate_optimal_thresholds(
                img_array, is_black_background, complexity_score
            )
            logger.info(f"📊 Calculated adaptive thresholds for {'black' if is_black_background else 'normal'} background")
        
        # Determine grid
        if self.custom_grid_lines:
            rows, cols, cell_boundaries = self._calculate_custom_grid(h, w)
        elif self.grid_size:
            rows, cols = self.grid_size
            cell_boundaries = self._calculate_uniform_grid(h, w, rows, cols)
        else:
            rows, cols = self._detect_grid(img_array, is_black_background)
            cell_boundaries = self._calculate_uniform_grid(h, w, rows, cols)
        
        logger.info(f"🔍 Detected {rows}x{cols} grid, {'black' if is_black_background else 'normal'} background")
        
        # Extract icons
        extraction_results = []
        total_icons = rows * cols
        
        for row in range(rows):
            for col in range(cols):
                icon_result = self._extract_single_icon(
                    img_array, row, col, cell_boundaries, icons_dir,
                    is_black_background, complexity_score, thresholds
                )
                if icon_result:
                    extraction_results.append(icon_result)
        
        # Generate metadata
        metadata = self._create_metadata(
            image_path, rows, cols, extraction_results, 
            start_time, is_black_background, complexity_score, thresholds
        )
        
        # Save metadata
        metadata_path = output_path / "extraction_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        total_time = time.time() - start_time
        
        logger.info(f"✨ Enhanced extraction complete!")
        logger.info(f"📊 Results: {len(extraction_results)} icons in {total_time:.2f}s")
        
        return metadata
    
    def _extract_single_icon(self, 
                           img_array: np.ndarray,
                           row: int, col: int,
                           boundaries: Dict,
                           icons_dir: Path,
                           is_black_background: bool,
                           complexity_score: float,
                           thresholds: Dict) -> Optional[Dict]:
        """Extract single icon with enhanced processing"""
        
        # Get cell boundaries
        y1 = boundaries['horizontal'][row]
        y2 = boundaries['horizontal'][row + 1]
        x1 = boundaries['vertical'][col]
        x2 = boundaries['vertical'][col + 1]
        
        # Extract cell
        cell_img = img_array[y1:y2, x1:x2]
        cell_h, cell_w = cell_img.shape[:2]
        
        # Skip if too small
        if cell_h < 10 or cell_w < 10:
            return None
        
        icon_name = f"icon_r{row+1:02d}_c{col+1:02d}"
        
        try:
            # Apply background removal
            icon_rgba = self._remove_background(
                cell_img, is_black_background, complexity_score, thresholds
            )
            
            # Apply enhanced edge detection if available
            if self.use_enhanced_edges and self.edge_detector:
                enhanced_alpha = self.edge_detector.create_edge_enhanced_alpha(
                    icon_rgba[:,:,:3], icon_rgba[:,:,3], is_black_background
                )
                icon_rgba[:,:,3] = enhanced_alpha
            
            # Calculate quality metrics
            quality_score = self._calculate_quality_score(icon_rgba)
            
            # Save icon
            icon_path = icons_dir / f"{icon_name}.png"
            icon_pil = Image.fromarray(icon_rgba, 'RGBA')
            icon_pil.save(icon_path, optimize=True)
            
            return {
                'name': icon_name,
                'position': {'row': int(row + 1), 'col': int(col + 1)},
                'size': {'width': int(cell_w), 'height': int(cell_h)},
                'file': str(icon_path.relative_to(icon_path.parent.parent)),
                'quality_score': float(quality_score),
                'enhanced_processing': bool(self.use_enhanced_edges),
                'adaptive_thresholds': bool(self.use_adaptive_thresholds),
                'black_background_processed': bool(is_black_background),
                'cell_bounds': {'x1': int(x1), 'y1': int(y1), 'x2': int(x2), 'y2': int(y2)}
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to extract {icon_name}: {e}")
            return None
    
    def _remove_background(self, 
                         cell_img: np.ndarray,
                         is_black_background: bool,
                         complexity_score: float,
                         thresholds: Dict) -> np.ndarray:
        """Remove background using AI models or fallback methods"""
        
        # Try AI background removal first
        try:
            from app.core.ai_models import ai_model_manager
            
            # Choose model based on content
            model_name = 'u2net_human_seg' if self._is_portrait_content(cell_img) else 'u2net'
            
            session = ai_model_manager.get_session(model_name)
            if session is not None:
                # Convert to PIL for rembg
                cell_pil = Image.fromarray(cell_img)
                
                # Apply rembg
                from rembg import remove
                result_pil = remove(cell_pil, session=session)
                
                # Convert back to numpy
                icon_rgba = np.array(result_pil)
                
                # Apply post-processing
                icon_rgba = self._apply_post_processing(
                    icon_rgba, is_black_background, thresholds
                )
                
                return icon_rgba
                
        except Exception as e:
            logger.warning(f"AI background removal failed: {e}")
        
        # Fallback to traditional methods
        return self._fallback_background_removal(cell_img, is_black_background, thresholds)
    
    def _fallback_background_removal(self, 
                                   cell_img: np.ndarray,
                                   is_black_background: bool,
                                   thresholds: Dict) -> np.ndarray:
        """Fallback background removal using traditional methods"""
        
        # Create RGBA image
        icon_rgba = np.zeros((cell_img.shape[0], cell_img.shape[1], 4), dtype=np.uint8)
        icon_rgba[:,:,:3] = cell_img
        
        # Simple threshold-based approach
        if is_black_background:
            # For black backgrounds, keep brighter pixels
            gray = cv2.cvtColor(cell_img, cv2.COLOR_RGB2GRAY)
            threshold = thresholds.get('background_removal', {}).get('background_removal', 30)
            mask = gray > threshold
        else:
            # For other backgrounds, use edge-based approach
            gray = cv2.cvtColor(cell_img, cv2.COLOR_RGB2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            
            # Dilate edges to create object mask
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5,5))
            mask = cv2.dilate(edges, kernel, iterations=2)
            
            # Fill holes
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        # Apply mask to alpha channel
        icon_rgba[:,:,3] = mask.astype(np.uint8) * 255
        
        return icon_rgba
    
    def _apply_post_processing(self, 
                             icon_rgba: np.ndarray,
                             is_black_background: bool,
                             thresholds: Dict) -> np.ndarray:
        """Apply post-processing to improve alpha channel"""
        
        alpha = icon_rgba[:,:,3]
        
        # Smooth alpha channel
        alpha = cv2.bilateralFilter(alpha, d=5, sigmaColor=50, sigmaSpace=50)
        
        # Remove small components
        alpha_binary = (alpha > 127).astype(np.uint8)
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(
            alpha_binary, connectivity=8
        )
        
        # Keep only significant components
        min_area = alpha.shape[0] * alpha.shape[1] * 0.01
        cleaned_mask = np.zeros_like(alpha_binary)
        
        for label in range(1, num_labels):
            if stats[label, cv2.CC_STAT_AREA] > min_area:
                cleaned_mask[labels == label] = 1
        
        # Apply cleaned mask
        alpha = alpha * cleaned_mask
        
        # Update alpha channel
        icon_rgba[:,:,3] = alpha
        
        return icon_rgba
    
    def _detect_black_background(self, img_array: np.ndarray) -> bool:
        """Detect if image has black background"""
        
        h, w = img_array.shape[:2]
        
        # Sample corners and edges
        regions = [
            img_array[:h//10, :w//10],      # Top-left
            img_array[:h//10, -w//10:],     # Top-right
            img_array[-h//10:, :w//10],     # Bottom-left
            img_array[-h//10:, -w//10:],    # Bottom-right
        ]
        
        # Calculate average brightness
        avg_brightness = np.mean([np.mean(region) for region in regions])
        
        return avg_brightness < 50
    
    def _calculate_complexity_score(self, img_array: np.ndarray) -> float:
        """Calculate image complexity score"""
        
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Calculate gradient magnitude
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        grad_magnitude = np.sqrt(grad_x**2 + grad_y**2)
        
        # Normalize to 0-1 range
        complexity = np.mean(grad_magnitude) / 255.0
        
        return min(1.0, complexity)
    
    def _is_portrait_content(self, cell_img: np.ndarray) -> bool:
        """Check if cell contains portrait-like content"""
        
        # Simple heuristic: check for skin-like colors
        hsv = cv2.cvtColor(cell_img, cv2.COLOR_RGB2HSV)
        
        # Skin color range in HSV
        lower_skin = np.array([0, 20, 70])
        upper_skin = np.array([20, 255, 255])
        
        skin_mask = cv2.inRange(hsv, lower_skin, upper_skin)
        skin_ratio = np.sum(skin_mask > 0) / skin_mask.size
        
        return skin_ratio > 0.05  # 5% skin-like pixels
    
    def _detect_grid(self, img_array: np.ndarray, is_black_background: bool) -> Tuple[int, int]:
        """Detect grid size from image"""
        
        # Simple grid detection based on image size
        h, w = img_array.shape[:2]
        
        # Common grid sizes
        possible_grids = [(2,2), (3,3), (4,4), (2,3), (3,2), (4,3), (3,4), (5,5), (6,6)]
        
        # Choose based on aspect ratio
        aspect_ratio = w / h
        
        if aspect_ratio > 1.5:  # Wide image
            return (2, 4) if w > 800 else (2, 3)
        elif aspect_ratio < 0.7:  # Tall image
            return (4, 2) if h > 800 else (3, 2)
        else:  # Square-ish
            if w > 1000:
                return (6, 6)
            elif w > 600:
                return (4, 4)
            else:
                return (3, 3)
    
    def _calculate_uniform_grid(self, h: int, w: int, rows: int, cols: int) -> Dict:
        """Calculate uniform grid boundaries"""
        
        horizontal = [int(i * h / rows) for i in range(rows + 1)]
        vertical = [int(i * w / cols) for i in range(cols + 1)]
        
        return {
            'horizontal': horizontal,
            'vertical': vertical
        }
    
    def _calculate_custom_grid(self, h: int, w: int) -> Tuple[int, int, Dict]:
        """Calculate custom grid from grid lines"""
        
        lines = self.custom_grid_lines
        
        # Extract positions from line objects or use raw values
        horizontal_lines = lines.get('horizontal', [])
        vertical_lines = lines.get('vertical', [])
        
        # Handle both formats: array of numbers or array of objects with position property
        if horizontal_lines and isinstance(horizontal_lines[0], dict):
            horizontal = [int(line['position'] * h / 100) for line in horizontal_lines]
        else:
            horizontal = [int(y * h) for y in horizontal_lines] if horizontal_lines else []
            
        if vertical_lines and isinstance(vertical_lines[0], dict):
            vertical = [int(line['position'] * w / 100) for line in vertical_lines]
        else:
            vertical = [int(x * w) for x in vertical_lines] if vertical_lines else []
        
        # Ensure sorted and include boundaries
        horizontal = sorted(set([0] + horizontal + [h]))
        vertical = sorted(set([0] + vertical + [w]))
        
        rows = len(horizontal) - 1
        cols = len(vertical) - 1
        
        return rows, cols, {'horizontal': horizontal, 'vertical': vertical}
    
    def _calculate_quality_score(self, icon_rgba: np.ndarray) -> float:
        """Calculate quality score for extracted icon"""
        
        alpha = icon_rgba[:,:,3]
        
        # Coverage
        coverage = np.sum(alpha > 127) / alpha.size
        
        # Edge quality
        edges = cv2.Canny(alpha, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        
        # Smoothness
        laplacian = cv2.Laplacian(alpha, cv2.CV_64F)
        smoothness = 1.0 / (1.0 + np.std(laplacian) / 100)
        
        # Combined score
        quality = 0.4 * coverage + 0.3 * edge_density + 0.3 * smoothness
        
        return float(np.clip(quality, 0, 1))
    
    def _create_metadata(self, 
                       image_path: Path,
                       rows: int, cols: int,
                       results: List[Dict],
                       start_time: float,
                       is_black_background: bool,
                       complexity_score: float,
                       thresholds: Dict) -> Dict:
        """Create extraction metadata"""
        
        total_time = time.time() - start_time
        
        # Convert numpy types to Python types for JSON serialization
        def convert_to_json_serializable(obj):
            if isinstance(obj, np.bool_):
                return bool(obj)
            elif isinstance(obj, (np.int_, np.intc, np.intp, np.int8, np.int16, np.int32, np.int64)):
                return int(obj)
            elif isinstance(obj, (np.float_, np.float16, np.float32, np.float64)):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {key: convert_to_json_serializable(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_json_serializable(item) for item in obj]
            return obj
        
        metadata = {
            'source': str(image_path.name),
            'processing_mode': 'ENHANCED_INTEGRATED',
            'version': '5.0.0',
            'extraction_info': {
                'grid': {'rows': int(rows), 'cols': int(cols)},
                'total_icons': int(len(results)),
                'processing_time': float(total_time),
                'extraction_method': 'enhanced_integrated'
            },
            'enhancement_features': {
                'enhanced_edges': bool(self.use_enhanced_edges),
                'adaptive_thresholds': bool(self.use_adaptive_thresholds),
                'black_background_detected': bool(is_black_background),
                'complexity_score': float(complexity_score),
                'ai_models_available': bool(self._check_ai_availability())
            },
            'quality_metrics': {
                'avg_quality': float(np.mean([r['quality_score'] for r in results])) if results else 0.0,
                'successful_extractions': int(len(results)),
                'extraction_rate': float(len(results) / (rows * cols)) if rows * cols > 0 else 0.0
            },
            'icons': results
        }
        
        if thresholds:
            metadata['adaptive_thresholds'] = convert_to_json_serializable(thresholds)
        
        return metadata
    
    def _check_ai_availability(self) -> bool:
        """Check if AI models are available"""
        try:
            from app.core.ai_models import ai_model_manager
            return ai_model_manager.is_available()
        except ImportError:
            return False


def test_enhanced_extractor():
    """Test the enhanced extractor"""
    
    print("🚀 Testing Enhanced Icon Extractor (Integrated)\n")
    
    # Test with different configurations
    configs = [
        {'use_enhanced_edges': False, 'use_adaptive_thresholds': False},
        {'use_enhanced_edges': True, 'use_adaptive_thresholds': False},
        {'use_enhanced_edges': False, 'use_adaptive_thresholds': True},
        {'use_enhanced_edges': True, 'use_adaptive_thresholds': True}
    ]
    
    config_names = ['Basic', 'Enhanced Edges', 'Adaptive Thresholds', 'Full Enhancement']
    
    # Create test image
    test_image = np.zeros((256, 256, 3), dtype=np.uint8)
    # Add test content
    cv2.circle(test_image, (64, 64), 30, (255, 255, 255), -1)
    cv2.rectangle(test_image, (160, 160), (220, 220), (200, 200, 200), -1)
    
    test_path = Path("test_enhanced_extractor.png")
    cv2.imwrite(str(test_path), cv2.cvtColor(test_image, cv2.COLOR_RGB2BGR))
    
    for config, name in zip(configs, config_names):
        print(f"📊 Testing configuration: {name}")
        
        extractor = EnhancedIconExtractor(**config)
        
        start_time = time.time()
        try:
            metadata = extractor.extract_icons(test_path, Path(f"test_output_{name.lower().replace(' ', '_')}"))
            processing_time = time.time() - start_time
            
            print(f"  ✅ Success: {metadata['extraction_info']['total_icons']} icons in {processing_time:.3f}s")
            print(f"  📈 Quality: {metadata['quality_metrics']['avg_quality']:.3f}")
            
        except Exception as e:
            print(f"  ❌ Failed: {e}")
        
        print()
    
    # Cleanup
    test_path.unlink(missing_ok=True)
    
    print("✅ Enhanced extractor testing complete!")


if __name__ == "__main__":
    test_enhanced_extractor()