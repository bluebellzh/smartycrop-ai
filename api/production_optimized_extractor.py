#!/usr/bin/env python3
"""
Production-Optimized Icon Extractor with ONNX Models
====================================================
Fast icon extraction using ONNX models without PyTorch dependency.
Includes batch processing and parallel extraction optimizations.
"""
import os
import cv2
import numpy as np
from PIL import Image
import json
import time
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Any
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import onnxruntime as ort
from rembg import remove, new_session

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PRODUCTION-EXTRACTOR")

class ProductionOptimizedExtractor:
    """
    Production-ready extractor using ONNX models for fast performance.
    No PyTorch dependency required.
    """
    
    def __init__(self, grid_size=None, custom_grid_lines=None, ai_quality="balanced", mode="icon"):
        """Initialize extractor with production optimizations"""
        self.grid_rows = grid_size[0] if grid_size else 3
        self.grid_cols = grid_size[1] if grid_size else 3
        self.custom_grid_lines = custom_grid_lines
        self.ai_quality = ai_quality
        self.mode = mode  # Store processing mode: icon, portrait, or object
        
        # Initialize ONNX session for batch processing
        self.session = None
        self._init_ai_models()
        
        # Batch processing settings
        self.batch_size = 8 if ai_quality == "balanced" else 4
        self.max_workers = 4
        
        logger.info(f"✅ Production Extractor initialized: {self.grid_rows}x{self.grid_cols}, quality={ai_quality}")
    
    def _init_ai_models(self):
        """Initialize ONNX models for fast inference"""
        try:
            # Use rembg's built-in model management
            model_name = "u2net" if self.ai_quality in ["balanced", "fast"] else "u2net_human_seg"
            self.session = new_session(model_name)
            logger.info(f"✅ ONNX model loaded: {model_name}")
        except Exception as e:
            logger.warning(f"⚠️ Failed to load ONNX model: {e}")
            self.session = None
    
    def extract_icons(self, image_path: str, output_dir: str) -> Dict[str, Any]:
        """
        Extract icons with batch processing optimizations
        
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
        logger.info(f"📏 Image loaded: {width}x{height}")
        
        # Calculate grid
        grid_info = self._calculate_grid(width, height)
        
        # Extract icons in batches for better performance
        all_icons = []
        if self.session and self.grid_rows * self.grid_cols <= 16:
            # Use batch processing for smaller grids
            all_icons = self._extract_icons_batch(image, grid_info, icons_dir)
        else:
            # Use parallel processing for larger grids
            all_icons = self._extract_icons_parallel(image, grid_info, icons_dir)
        
        # Create showcase image
        showcase_path = self._create_showcase(image, all_icons, output_dir)
        
        # Prepare metadata
        extraction_time = time.time() - start_time
        metadata = {
            "source": {
                "width": width,
                "height": height,
                "channels": 3
            },
            "extraction_info": {
                "grid": {
                    "rows": self.grid_rows,
                    "cols": self.grid_cols,
                    "type": "custom" if self.custom_grid_lines else "uniform"
                },
                "total_icons": len(all_icons),
                "method": "production_optimized_batch",
                "extraction_time": extraction_time,
                "batch_size": self.batch_size
            },
            "ai_background_analysis": {
                "method": "onnx_rembg",
                "model": "u2net" if self.session else "fallback",
                "processing_time": extraction_time
            },
            "icons": []
        }
        
        # Add icon details
        for icon_info in all_icons:
            if icon_info["success"]:
                metadata["icons"].append({
                    "name": icon_info["filename"],
                    "position": {
                        "row": icon_info["row"] + 1,
                        "col": icon_info["col"] + 1
                    },
                    "size": icon_info["size"],
                    "file_size": icon_info["file_size"],
                    "ai_quality_score": icon_info.get("quality_score", 0.9),
                    "ai_method_used": "onnx_batch_removal"
                })
        
        # Save metadata
        metadata_path = os.path.join(output_dir, "ai_extraction_metadata.json")
        with open(metadata_path, "w") as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"✅ Extraction completed in {extraction_time:.2f}s - {len(all_icons)} icons extracted")
        
        # Save quality report
        self._save_quality_report(all_icons, extraction_time, output_dir)
        
        return metadata
    
    def _calculate_grid(self, width: int, height: int) -> Dict[str, Any]:
        """Calculate grid layout"""
        cell_width = width / self.grid_cols
        cell_height = height / self.grid_rows
        
        boundaries = []
        for row in range(self.grid_rows):
            row_boundaries = []
            for col in range(self.grid_cols):
                x1 = int(col * cell_width)
                y1 = int(row * cell_height)
                x2 = int((col + 1) * cell_width)
                y2 = int((row + 1) * cell_height)
                row_boundaries.append((x1, y1, x2, y2))
            boundaries.append(row_boundaries)
        
        return {
            "cell_width": cell_width,
            "cell_height": cell_height,
            "boundaries": boundaries
        }
    
    def _extract_icons_batch(self, image: np.ndarray, grid_info: Dict, output_dir: str) -> List[Dict]:
        """Extract icons using batch processing for efficiency"""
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
                    "col": col_idx,
                    "bounds": (x1, y1, x2, y2)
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
        
        # Simple background removal based on edges
        data = image.getdata()
        new_data = []
        
        for item in data:
            # Basic white/light background removal
            if item[0] > 240 and item[1] > 240 and item[2] > 240:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append(item)
        
        image.putdata(new_data)
        return image
    
    def _calculate_quality_score(self, image: Image.Image) -> float:
        """Calculate quality score for extracted icon"""
        if image.mode == 'RGBA':
            # Check alpha channel
            alpha = np.array(image.split()[3])
            non_transparent = np.sum(alpha > 0)
            total = alpha.size
            
            if total > 0:
                return min(1.0, non_transparent / total + 0.3)
        
        return 0.8
    
    def _create_showcase(self, original: np.ndarray, icons: List[Dict], output_dir: str) -> str:
        """Create a showcase image showing all extracted icons"""
        showcase_path = os.path.join(output_dir, "ai_showcase.png")
        
        # Create a white background
        height, width = original.shape[:2]
        showcase = np.ones((height, width, 3), dtype=np.uint8) * 255
        
        # Add extracted icons
        for icon_info in icons:
            if icon_info.get("success") and "path" in icon_info:
                try:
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
        
        report = f"""AI Icon Extraction Quality Report
=====================================
Total Icons: {len(icons)}
Successful: {len(successful)}
Failed: {len(icons) - len(successful)}
Extraction Time: {extraction_time:.2f}s
Average Time per Icon: {extraction_time / max(1, len(icons)):.3f}s

Method: Production Optimized ONNX
Model: {"ONNX/rembg" if self.session else "Basic Fallback"}
Batch Size: {self.batch_size}
Quality Mode: {self.ai_quality}
"""
        
        report_path = os.path.join(output_dir, "ai_quality_report.txt")
        with open(report_path, "w") as f:
            f.write(report)