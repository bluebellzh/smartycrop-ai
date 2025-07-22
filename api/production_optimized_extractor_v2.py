#!/usr/bin/env python3
"""
Production-Optimized Icon Extractor V2 with Smart Model Loading
===============================================================
Enhanced version that checks for existing models before downloading.
"""
import os
import cv2
import numpy as np
from PIL import Image
import logging
import time
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
import onnxruntime as ort
from rembg import remove, new_session

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PRODUCTION-EXTRACTOR-V2")


class ProductionOptimizedExtractorV2:
    """
    Production-ready extractor with smart model loading.
    Checks for existing models before attempting downloads.
    """
    
    def __init__(self, grid_size=None, custom_grid_lines=None, ai_quality="balanced", mode="icon"):
        """Initialize extractor with smart model loading"""
        self.grid_rows = grid_size[0] if grid_size else 3
        self.grid_cols = grid_size[1] if grid_size else 3
        self.custom_grid_lines = custom_grid_lines
        self.ai_quality = ai_quality
        self.mode = mode  # Store processing mode: icon, portrait, or object
        
        # Initialize ONNX session
        self.session = None
        self._init_ai_models_smart()
        
        # Batch processing settings
        self.batch_size = 8 if ai_quality == "balanced" else 4
        self.max_workers = 4
        
        logger.info(f"✅ Production Extractor V2 initialized: {self.grid_rows}x{self.grid_cols}, quality={ai_quality}, mode={mode}")
    
    def _check_model_exists(self, model_name: str) -> bool:
        """Check if model already exists in cache"""
        model_path = os.path.expanduser(f"~/.u2net/{model_name}.onnx")
        exists = os.path.exists(model_path)
        if exists:
            size_mb = os.path.getsize(model_path) / (1024 * 1024)
            logger.info(f"✅ Found cached model: {model_name} ({size_mb:.1f} MB)")
        return exists
    
    def _init_ai_models_smart(self):
        """Initialize models with smart loading - check cache first"""
        try:
            # Determine which model to use based on mode
            if self.mode == "portrait":
                model_name = "u2net_human_seg"  # Specialized model for portraits
                fallback_model = "u2net"  # Fallback if human_seg not available
                logger.info("Portrait mode: attempting to use u2net_human_seg")
            elif self.mode == "object":
                model_name = "u2net"  # General model for objects
                fallback_model = None
                logger.info("Object mode: using u2net")
            else:  # icon mode
                model_name = "u2net" if self.ai_quality in ["balanced", "fast"] else "u2net_human_seg"
                fallback_model = "u2net" if model_name == "u2net_human_seg" else None
                logger.info(f"Icon mode: attempting to use {model_name}")
            
            # Try to load the preferred model
            model_loaded = False
            
            # Check if model already exists
            if self._check_model_exists(model_name):
                logger.info(f"🚀 Using cached model: {model_name}")
                # Create session without downloading
                try:
                    # Set environment variable to prevent download
                    os.environ['REMBG_NO_DOWNLOAD'] = '1'
                    self.session = new_session(model_name)
                    logger.info(f"✅ Session created from cached model: {model_name}")
                    model_loaded = True
                except Exception as e:
                    logger.warning(f"Failed to create session from cache: {e}")
                    if 'REMBG_NO_DOWNLOAD' in os.environ:
                        del os.environ['REMBG_NO_DOWNLOAD']
            
            # If not loaded from cache, try downloading
            if not model_loaded:
                try:
                    logger.info(f"📥 Attempting to download model: {model_name}")
                    self.session = new_session(model_name)
                    logger.info(f"✅ Model downloaded and loaded: {model_name}")
                    model_loaded = True
                except Exception as e:
                    logger.warning(f"Failed to load primary model {model_name}: {e}")
            
            # Try fallback model if primary failed and fallback is available
            if not model_loaded and fallback_model:
                logger.info(f"🔄 Attempting fallback model: {fallback_model}")
                try:
                    self.session = new_session(fallback_model)
                    logger.info(f"✅ Fallback model loaded: {fallback_model}")
                    model_loaded = True
                except Exception as e:
                    logger.warning(f"Failed to load fallback model {fallback_model}: {e}")
            
            if not model_loaded:
                logger.warning(f"⚠️ No AI models could be loaded for mode: {self.mode}")
                self.session = None
                
        except Exception as e:
            logger.error(f"❌ Critical error in model initialization: {e}")
            self.session = None
    
    def extract_icons(self, image_path: str, output_dir: str) -> Dict[str, Any]:
        """
        Extract icons with optimized processing
        
        Args:
            image_path: Path to input image
            output_dir: Directory to save output files
            
        Returns:
            Dictionary with extraction results
        """
        start_time = time.time()
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        icons_dir = os.path.join(output_dir, "icons")
        os.makedirs(icons_dir, exist_ok=True)
        
        # Load image
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"Failed to load image: {image_path}")
        
        height, width = image.shape[:2]
        logger.info(f"📏 Image loaded: {width}x{height}, mode: {self.mode}")
        
        # For portrait and object modes, process as single image
        if self.mode in ["portrait", "object"]:
            logger.info(f"🖼️ Processing as single image for {self.mode} mode")
            all_icons = self._process_single_image(image, icons_dir)
        else:
            # Icon mode: Calculate grid and extract multiple icons
            grid_info = self._calculate_grid(width, height)
            
            # Extract icons based on grid size
            if self.grid_rows * self.grid_cols <= 25:  # Use batch processing for smaller grids
                all_icons = self._extract_icons_batch(image, grid_info, icons_dir)
            else:  # Use parallel processing for larger grids
                all_icons = self._extract_icons_parallel(image, grid_info, icons_dir)
        
        # Calculate metrics
        extraction_time = time.time() - start_time
        successful_icons = [i for i in all_icons if i.get("success")]
        
        logger.info(f"✅ Extraction completed in {extraction_time:.2f}s - {len(successful_icons)} icons extracted")
        
        # Create showcase and report
        showcase_path = self._create_showcase(all_icons, width, height, output_dir)
        self._save_quality_report(all_icons, extraction_time, output_dir)
        
        return {
            "source": str(image_path),
            "extraction_info": {
                "total_icons": len(all_icons),
                "successful_icons": len(successful_icons),
                "failed_icons": len(all_icons) - len(successful_icons),
                "extraction_time": extraction_time,
                "grid_size": f"{self.grid_rows}x{self.grid_cols}",
                "ai_quality": self.ai_quality,
                "processing_mode": "batch" if self.grid_rows * self.grid_cols <= 25 else "parallel"
            },
            "ai_background_analysis": {
                "model_used": "ONNX/rembg" if self.session else "basic_extraction",
                "confidence_scores": [i.get("quality_score", 0) for i in successful_icons],
                "processing_times": [i.get("processing_time", 0) for i in successful_icons]
            },
            "icons": all_icons
        }
    
    def _calculate_grid(self, width: int, height: int) -> Dict[str, Any]:
        """Calculate grid boundaries"""
        boundaries = []
        
        if self.custom_grid_lines:
            logger.debug(f"Custom grid lines data: {self.custom_grid_lines} (type: {type(self.custom_grid_lines)})")
            
            # Convert percentage-based grid lines to pixel coordinates
            horizontal_positions = [0]  # Always start at 0
            for line in self.custom_grid_lines.get("horizontal", []):
                position = line["position"] if isinstance(line, dict) else line
                pixel_pos = int(height * position / 100.0)
                horizontal_positions.append(pixel_pos)
            horizontal_positions.append(height)  # Always end at image height
            
            vertical_positions = [0]  # Always start at 0
            for line in self.custom_grid_lines.get("vertical", []):
                position = line["position"] if isinstance(line, dict) else line
                pixel_pos = int(width * position / 100.0)
                vertical_positions.append(pixel_pos)
            vertical_positions.append(width)  # Always end at image width
            
            # Sort to ensure correct order
            horizontal_positions = sorted(set(horizontal_positions))
            vertical_positions = sorted(set(vertical_positions))
            
            # Create boundaries from grid lines
            for row in range(len(horizontal_positions) - 1):
                row_boundaries = []
                for col in range(len(vertical_positions) - 1):
                    x1 = vertical_positions[col]
                    y1 = horizontal_positions[row]
                    x2 = vertical_positions[col + 1]
                    y2 = horizontal_positions[row + 1]
                    row_boundaries.append((x1, y1, x2, y2))
                boundaries.append(row_boundaries)
        else:
            # Calculate regular grid
            cell_width = width // self.grid_cols
            cell_height = height // self.grid_rows
            
            for row in range(self.grid_rows):
                row_boundaries = []
                for col in range(self.grid_cols):
                    x1 = col * cell_width
                    y1 = row * cell_height
                    x2 = (col + 1) * cell_width if col < self.grid_cols - 1 else width
                    y2 = (row + 1) * cell_height if row < self.grid_rows - 1 else height
                    row_boundaries.append((x1, y1, x2, y2))
                boundaries.append(row_boundaries)
        
        return {"boundaries": boundaries}
    
    def _extract_icons_batch(self, image: np.ndarray, grid_info: Dict, output_dir: str) -> List[Dict]:
        """Extract icons using batch processing"""
        logger.info(f"🚀 Using batch processing with batch_size={self.batch_size}")
        
        all_icons = []
        boundaries = grid_info["boundaries"]
        
        # Prepare all cells
        cells = []
        for row_idx, row_boundaries in enumerate(boundaries):
            for col_idx, (x1, y1, x2, y2) in enumerate(row_boundaries):
                cell = image[y1:y2, x1:x2]
                cells.append({
                    "image": cell,
                    "row": row_idx,
                    "col": col_idx
                })
        
        # Process in batches
        for i in range(0, len(cells), self.batch_size):
            batch = cells[i:i + self.batch_size]
            batch_results = self._process_batch(batch, output_dir)
            all_icons.extend(batch_results)
        
        return all_icons
    
    def _process_batch(self, batch: List[Dict], output_dir: str) -> List[Dict]:
        """Process a batch of cells"""
        results = []
        
        for cell_info in batch:
            try:
                # Remove background using rembg
                cell_image = cell_info["image"]
                pil_image = Image.fromarray(cv2.cvtColor(cell_image, cv2.COLOR_BGR2RGB))
                
                # Use rembg for background removal
                if self.session:
                    result_image = remove(pil_image, session=self.session)
                else:
                    # Fallback to basic extraction
                    result_image = self._basic_extract(pil_image)
                
                # Save icon
                filename = f"ai_icon_r{cell_info['row']+1:02d}_c{cell_info['col']+1:02d}.png"
                icon_path = os.path.join(output_dir, filename)
                result_image.save(icon_path, "PNG", optimize=True)
                
                # Get file info
                file_size = os.path.getsize(icon_path)
                width, height = result_image.size
                
                results.append({
                    "success": True,
                    "filename": filename,
                    "path": icon_path,
                    "row": cell_info["row"],
                    "col": cell_info["col"],
                    "size": [width, height],
                    "file_size": file_size,
                    "quality_score": self._calculate_quality_score(result_image)
                })
                
            except Exception as e:
                logger.error(f"Failed to process cell ({cell_info['row']}, {cell_info['col']}): {e}")
                results.append({
                    "success": False,
                    "row": cell_info["row"],
                    "col": cell_info["col"],
                    "error": str(e)
                })
        
        return results
    
    def _process_single_image(self, image: np.ndarray, output_dir: str) -> List[Dict]:
        """Process entire image as single icon for portrait/object modes"""
        logger.info(f"Processing single image for {self.mode} mode")
        
        start_time = time.time()
        
        try:
            # Convert to PIL Image
            pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            
            # Remove background using appropriate model
            if self.session:
                result_image = remove(pil_image, session=self.session)
                logger.info(f"Background removed using {self.mode} model")
            else:
                # Fallback to basic extraction
                logger.warning("No AI model available, using basic extraction")
                result_image = self._extract_with_basic_method(pil_image)
            
            # Calculate quality score
            quality_score = self._calculate_quality_score(result_image)
            
            # Save the result
            output_filename = f"ai_icon_0_0.png"
            output_path = os.path.join(output_dir, output_filename)
            result_image.save(output_path, "PNG", optimize=True)
            
            processing_time = time.time() - start_time
            
            icon_info = {
                "filename": output_filename,
                "grid_position": [0, 0],
                "size": [result_image.width, result_image.height],
                "success": True,
                "quality_score": quality_score,
                "processing_time": processing_time,
                "ai_method": f"{self.mode}_mode",
                "name": "icon_0_0"
            }
            
            logger.info(f"✅ {self.mode.capitalize()} processed successfully in {processing_time:.2f}s")
            return [icon_info]
            
        except Exception as e:
            logger.error(f"Failed to process {self.mode} image: {e}")
            return [{
                "filename": "ai_icon_0_0.png",
                "grid_position": [0, 0],
                "success": False,
                "error": str(e),
                "name": "icon_0_0"
            }]
    
    def _extract_icons_parallel(self, image: np.ndarray, grid_info: Dict, output_dir: str) -> List[Dict]:
        """Extract icons using parallel processing for large grids"""
        logger.info(f"🚀 Using parallel processing with {self.max_workers} workers")
        
        all_icons = []
        boundaries = grid_info["boundaries"]
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = []
            
            for row_idx, row_boundaries in enumerate(boundaries):
                for col_idx, (x1, y1, x2, y2) in enumerate(row_boundaries):
                    cell = image[y1:y2, x1:x2]
                    future = executor.submit(
                        self._process_single_icon,
                        cell, row_idx, col_idx, output_dir
                    )
                    futures.append(future)
            
            # Collect results
            for future in as_completed(futures):
                try:
                    result = future.result()
                    all_icons.append(result)
                except Exception as e:
                    logger.error(f"Parallel processing error: {e}")
        
        # Sort by position
        all_icons.sort(key=lambda x: (x.get("row", 0), x.get("col", 0)))
        
        return all_icons
    
    def _process_single_icon(self, cell: np.ndarray, row: int, col: int, output_dir: str) -> Dict:
        """Process a single icon"""
        try:
            # Convert to PIL
            pil_image = Image.fromarray(cv2.cvtColor(cell, cv2.COLOR_BGR2RGB))
            
            # Remove background
            if self.session:
                result_image = remove(pil_image, session=self.session)
            else:
                result_image = self._basic_extract(pil_image)
            
            # Save icon
            filename = f"ai_icon_r{row+1:02d}_c{col+1:02d}.png"
            icon_path = os.path.join(output_dir, filename)
            result_image.save(icon_path, "PNG", optimize=True)
            
            # Get file info
            file_size = os.path.getsize(icon_path)
            width, height = result_image.size
            
            return {
                "success": True,
                "filename": filename,
                "path": icon_path,
                "row": row,
                "col": col,
                "size": [width, height],
                "file_size": file_size,
                "quality_score": self._calculate_quality_score(result_image)
            }
            
        except Exception as e:
            logger.error(f"Failed to process icon ({row}, {col}): {e}")
            return {
                "success": False,
                "row": row,
                "col": col,
                "error": str(e)
            }
    
    def _basic_extract(self, image: Image.Image) -> Image.Image:
        """Basic extraction fallback when AI models aren't available"""
        # Convert to RGBA
        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        
        # Simple threshold-based extraction with less aggressive threshold
        data = np.array(image)
        
        # Create alpha channel based on non-white pixels (less aggressive threshold)
        # Use 250 instead of 240 to preserve more details
        alpha = np.where(
            (data[:, :, 0] < 250) | 
            (data[:, :, 1] < 250) | 
            (data[:, :, 2] < 250),
            255, 0
        ).astype(np.uint8)
        
        # Apply some anti-aliasing to edges
        # Find edges
        edges = cv2.Canny(cv2.cvtColor(data[:,:,:3], cv2.COLOR_RGB2GRAY), 100, 200)
        edges_dilated = cv2.dilate(edges, np.ones((3,3), np.uint8), iterations=1)
        
        # Apply gentle blur only to edge areas for anti-aliasing
        alpha_smooth = alpha.copy()
        edge_mask = edges_dilated > 0
        alpha_smooth[edge_mask] = cv2.GaussianBlur(alpha, (3, 3), 0.5)[edge_mask]
        
        # Apply alpha channel
        data[:, :, 3] = alpha_smooth
        
        return Image.fromarray(data, 'RGBA')
    
    def _calculate_quality_score(self, image: Image.Image) -> float:
        """Calculate quality score for extracted icon"""
        # Convert to numpy array
        data = np.array(image)
        
        if len(data.shape) == 3 and data.shape[2] == 4:
            # Has alpha channel
            alpha = data[:, :, 3]
            
            # Calculate metrics
            non_transparent = np.sum(alpha > 0)
            total_pixels = alpha.size
            
            if total_pixels == 0:
                return 0.0
            
            # Score based on content ratio
            content_ratio = non_transparent / total_pixels
            
            # Don't penalize semi-transparent pixels as much
            # They are often part of natural anti-aliasing
            # Only penalize very few semi-transparent pixels (likely artifacts)
            semi_transparent = np.sum((alpha > 10) & (alpha < 245))
            semi_transparent_ratio = semi_transparent / total_pixels
            
            # Penalize only if there are too few or too many semi-transparent pixels
            # Good anti-aliasing typically has 5-20% semi-transparent pixels
            if 0.05 <= semi_transparent_ratio <= 0.20:
                edge_score = 1.0  # Good anti-aliasing
            elif semi_transparent_ratio < 0.05:
                edge_score = 0.8  # Too sharp, might be aliased
            else:
                edge_score = max(0.4, 1.0 - semi_transparent_ratio)  # Too many semi-transparent
            
            # Combined score
            score = (content_ratio * 0.7 + edge_score * 0.3)
            
            return min(1.0, max(0.0, score))
        
        return 0.5  # Default score for non-alpha images
    
    def _create_showcase(self, icons: List[Dict], width: int, height: int, output_dir: str) -> str:
        """Create a showcase image with all extracted icons"""
        showcase_path = os.path.join(output_dir, "showcase.png")
        
        # Create blank canvas
        showcase = np.ones((height, width, 3), dtype=np.uint8) * 255
        
        # Add grid lines
        cell_width = width // self.grid_cols
        cell_height = height // self.grid_rows
        
        # Vertical lines
        for i in range(1, self.grid_cols):
            x = i * cell_width
            cv2.line(showcase, (x, 0), (x, height), (200, 200, 200), 1)
        
        # Horizontal lines
        for i in range(1, self.grid_rows):
            y = i * cell_height
            cv2.line(showcase, (0, y), (width, y), (200, 200, 200), 1)
        
        # Add icons
        for icon_info in icons:
            if icon_info.get("success") and "path" in icon_info:
                try:
                    # Load icon
                    icon_img = cv2.imread(icon_info["path"], cv2.IMREAD_UNCHANGED)
                    if icon_img is not None:
                        row = icon_info["row"]
                        col = icon_info["col"]
                        
                        # Calculate position
                        cell_h = height // self.grid_rows
                        cell_w = width // self.grid_cols
                        y1 = row * cell_h
                        x1 = col * cell_w
                        
                        # Resize icon to fit cell
                        icon_h, icon_w = icon_img.shape[:2]
                        if icon_h > cell_h or icon_w > cell_w:
                            scale = min(cell_h / icon_h, cell_w / icon_w) * 0.9
                            new_w = int(icon_w * scale)
                            new_h = int(icon_h * scale)
                            icon_img = cv2.resize(icon_img, (new_w, new_h))
                        
                        # Center in cell
                        y_offset = (cell_h - icon_img.shape[0]) // 2
                        x_offset = (cell_w - icon_img.shape[1]) // 2
                        
                        # Overlay with alpha blending
                        if icon_img.shape[2] == 4:
                            alpha = icon_img[:, :, 3] / 255.0
                            for c in range(3):
                                showcase[y1+y_offset:y1+y_offset+icon_img.shape[0],
                                       x1+x_offset:x1+x_offset+icon_img.shape[1], c] = \
                                    (1 - alpha) * showcase[y1+y_offset:y1+y_offset+icon_img.shape[0],
                                                          x1+x_offset:x1+x_offset+icon_img.shape[1], c] + \
                                    alpha * icon_img[:, :, c]
                
                except Exception as e:
                    logger.error(f"Failed to add icon to showcase: {e}")
        
        # Save showcase
        cv2.imwrite(showcase_path, showcase)
        return showcase_path
    
    def _save_quality_report(self, icons: List[Dict], extraction_time: float, output_dir: str):
        """Save quality report"""
        successful = [i for i in icons if i.get("success")]
        
        report = f"""AI Icon Extraction Quality Report (V2)
=========================================
Total Icons: {len(icons)}
Successful: {len(successful)}
Failed: {len(icons) - len(successful)}
Extraction Time: {extraction_time:.2f}s
Average Time per Icon: {extraction_time / max(1, len(icons)):.3f}s

Method: Production Optimized ONNX V2
Model: {"ONNX/rembg" if self.session else "Basic Fallback"}
Batch Size: {self.batch_size}
Quality Mode: {self.ai_quality}
Smart Loading: Enabled
"""
        
        report_path = os.path.join(output_dir, "ai_quality_report.txt")
        with open(report_path, "w") as f:
            f.write(report)