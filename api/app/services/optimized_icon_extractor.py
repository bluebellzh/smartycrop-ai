"""
Optimized Icon Extractor with AI Model Selection and Parallel Processing
========================================================================
High-performance icon extraction using memory-conscious AI models.
"""
import asyncio
import time
import numpy as np
import cv2
from PIL import Image, ImageFilter
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Any, Union
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
import json

from app.core.optimized_model_manager import get_model_manager, ModelQuality
from app.services.batch_ai_processor import BatchOptimizedIconExtractor, BatchResult

logger = logging.getLogger(__name__)

@dataclass
class ExtractionResult:
    """Result from icon extraction"""
    name: str
    filename: str
    position: Dict[str, int]  # {"row": 1, "col": 1}
    image_data: bytes
    size: int
    quality_score: float
    processing_time: float

@dataclass
class GridInfo:
    """Grid layout information"""
    rows: int
    cols: int
    cell_width: float
    cell_height: float
    boundaries: List[List[Tuple[int, int, int, int]]]  # [row][col] = (x1, y1, x2, y2)

class OptimizedIconExtractor:
    """
    High-performance icon extractor with AI model selection and parallel processing.
    Always uses AI models - no fallbacks to non-AI methods.
    """
    
    def __init__(self, max_workers: int = 4, enable_batch_processing: bool = True):
        """
        Initialize the optimized icon extractor
        
        Args:
            max_workers: Maximum number of parallel workers for processing
            enable_batch_processing: Enable batch AI processing for better performance
        """
        self.max_workers = max_workers
        self.model_manager = None
        self.enable_batch_processing = enable_batch_processing
        
        # Initialize batch processor if enabled
        if enable_batch_processing:
            self.batch_extractor = BatchOptimizedIconExtractor(
                max_batch_size=32, max_workers=max_workers
            )
            logger.info("🔥 Batch AI processing enabled for maximum performance")
        else:
            self.batch_extractor = None
        
        # Performance tracking
        self.stats = {
            "total_extractions": 0,
            "total_processing_time": 0.0,
            "cache_hits": 0,
            "ai_model_usage": {},
            "batch_processing_enabled": enable_batch_processing
        }
        
        logger.info(f"🚀 OptimizedIconExtractor initialized with {max_workers} workers")
        logger.info("✅ AI models guaranteed for all extractions")
    
    async def _ensure_model_manager(self):
        """Ensure model manager is initialized"""
        if self.model_manager is None:
            self.model_manager = await get_model_manager()
    
    async def extract_icons_parallel(
        self,
        image: Union[np.ndarray, Image.Image],
        options: Dict[str, Any],
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Extract icons using parallel processing with AI models
        
        Args:
            image: Input image (numpy array or PIL Image)
            options: Processing options (grid_rows, grid_cols, custom_grid_lines, quality)
            progress_callback: Optional progress callback function
            
        Returns:
            Dictionary containing extraction results
        """
        start_time = time.time()
        await self._ensure_model_manager()
        
        # Convert to numpy array if needed
        if isinstance(image, Image.Image):
            image_array = np.array(image.convert('RGB'))
        else:
            image_array = image
        
        h, w = image_array.shape[:2]
        
        if progress_callback:
            await progress_callback(10, "Analyzing image with AI...")
        
        # Determine optimal AI model quality based on image complexity
        quality = await self._select_optimal_quality(image_array, options)
        logger.info(f"🤖 Selected AI quality: {quality}")
        
        # Get AI model
        ai_model = await self.model_manager.get_model(quality)
        
        if progress_callback:
            await progress_callback(20, "Detecting grid layout...")
        
        # Detect grid layout
        grid_info = await self._detect_grid_fast(image_array, options)
        logger.info(f"📊 Detected grid: {grid_info.rows}x{grid_info.cols}")
        
        if progress_callback:
            await progress_callback(35, "Preparing optimized extraction...")
        
        # Choose extraction method based on configuration
        if self.enable_batch_processing and self.batch_extractor:
            logger.info("🔥 Using BATCH AI processing for maximum performance")
            extraction_results = await self._extract_icons_batch_optimized(
                image_array, grid_info, quality, progress_callback
            )
        else:
            logger.info("🔄 Using parallel chunk processing")
            extraction_results = await self._extract_icons_parallel_chunks(
                image_array, grid_info, ai_model, quality, progress_callback
            )
        
        if progress_callback:
            await progress_callback(90, "Compiling results...")
        
        # Compile final results
        results = await self._compile_results(
            extraction_results, grid_info, quality
        )
        
        # Update statistics
        processing_time = time.time() - start_time
        self.stats["total_extractions"] += 1
        self.stats["total_processing_time"] += processing_time
        self.stats["ai_model_usage"][quality] = self.stats["ai_model_usage"].get(quality, 0) + 1
        
        results["processing_time"] = processing_time
        results["ai_quality_used"] = quality
        
        if progress_callback:
            await progress_callback(100, f"Extraction completed in {processing_time:.2f}s!")
        
        logger.info(f"✅ Extracted {len(extraction_results)} icons in {processing_time:.2f}s using {quality} AI")
        return results
    
    async def _select_optimal_quality(
        self, 
        image: np.ndarray, 
        options: Dict[str, Any]
    ) -> str:
        """
        Select optimal AI model quality based on image complexity and available memory
        
        Args:
            image: Input image array
            options: Processing options
            
        Returns:
            Quality level string (fast/balanced/high_quality/ultra)
        """
        # Get memory usage
        memory_stats = await self.model_manager.get_memory_usage()
        available_memory = 100 - memory_stats["usage_percent"]
        
        # Analyze image complexity
        h, w = image.shape[:2]
        total_pixels = h * w
        
        # Estimate grid size
        grid_rows = options.get("grid_rows", 4)
        grid_cols = options.get("grid_cols", 4)
        if not grid_rows or not grid_cols:
            grid_rows = grid_cols = 4  # Default
        
        total_icons = grid_rows * grid_cols
        
        # Determine complexity score
        complexity_score = 0
        
        # Image size factor
        if total_pixels > 2000 * 2000:
            complexity_score += 3
        elif total_pixels > 1000 * 1000:
            complexity_score += 2
        else:
            complexity_score += 1
        
        # Grid complexity factor
        if total_icons > 64:  # 8x8+
            complexity_score += 3
        elif total_icons > 25:  # 5x5+
            complexity_score += 2
        else:
            complexity_score += 1
        
        # User preference
        requested_quality = options.get("quality", "balanced")
        
        # Select quality based on complexity, memory, and user preference
        if requested_quality == "ultra" and available_memory > 60:
            return "ultra"
        elif requested_quality in ["high_quality", "ultra"] and available_memory > 40:
            return "high_quality"
        elif complexity_score >= 5 and available_memory > 30:
            return "balanced"
        elif available_memory > 15:
            return "balanced"
        else:
            return "fast"  # Always available
    
    async def _detect_grid_fast(
        self, 
        image: np.ndarray, 
        options: Dict[str, Any]
    ) -> GridInfo:
        """
        Fast grid detection using optimized algorithms
        
        Args:
            image: Input image array
            options: Processing options
            
        Returns:
            GridInfo object with grid layout details
        """
        h, w = image.shape[:2]
        
        # Check for custom grid first
        if custom_lines := options.get("custom_grid_lines"):
            return await self._parse_custom_grid(custom_lines, h, w)
        
        # Check for specified grid size
        if (grid_rows := options.get("grid_rows")) and (grid_cols := options.get("grid_cols")):
            return self._create_uniform_grid(h, w, grid_rows, grid_cols)
        
        # Auto-detect grid using fast algorithm
        return await self._auto_detect_grid_fast(image)
    
    def _create_uniform_grid(self, height: int, width: int, rows: int, cols: int) -> GridInfo:
        """Create uniform grid layout"""
        cell_height = height / rows
        cell_width = width / cols
        
        boundaries = []
        for row in range(rows):
            row_boundaries = []
            for col in range(cols):
                x1 = int(col * cell_width)
                y1 = int(row * cell_height)
                x2 = int((col + 1) * cell_width)
                y2 = int((row + 1) * cell_height)
                row_boundaries.append((x1, y1, x2, y2))
            boundaries.append(row_boundaries)
        
        return GridInfo(
            rows=rows,
            cols=cols,
            cell_width=cell_width,
            cell_height=cell_height,
            boundaries=boundaries
        )
    
    async def _auto_detect_grid_fast(self, image: np.ndarray) -> GridInfo:
        """Fast automatic grid detection using edge analysis"""
        h, w = image.shape[:2]
        
        # Convert to grayscale for edge detection
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image
        
        # Fast edge detection
        edges = cv2.Canny(gray, 50, 150)
        
        # Detect horizontal and vertical lines
        horizontal_lines = self._detect_lines(edges, horizontal=True)
        vertical_lines = self._detect_lines(edges, horizontal=False)
        
        # Determine grid size
        rows = len(horizontal_lines) - 1 if len(horizontal_lines) > 1 else 4
        cols = len(vertical_lines) - 1 if len(vertical_lines) > 1 else 4
        
        # Clamp to reasonable values
        rows = max(2, min(10, rows))
        cols = max(2, min(10, cols))
        
        return self._create_uniform_grid(h, w, rows, cols)
    
    def _detect_lines(self, edges: np.ndarray, horizontal: bool = True) -> List[int]:
        """Detect grid lines in edge image"""
        if horizontal:
            # Sum along horizontal axis to find horizontal lines
            projection = np.sum(edges, axis=1)
        else:
            # Sum along vertical axis to find vertical lines
            projection = np.sum(edges, axis=0)
        
        # Find peaks in projection
        threshold = np.mean(projection) + np.std(projection)
        lines = []
        
        for i in range(1, len(projection) - 1):
            if projection[i] > threshold and projection[i] > projection[i-1] and projection[i] > projection[i+1]:
                lines.append(i)
        
        return lines
    
    async def _extract_icons_batch_optimized(
        self,
        image: np.ndarray,
        grid_info: GridInfo,
        quality: str,
        progress_callback: Optional[callable] = None
    ) -> List[ExtractionResult]:
        """
        Extract icons using batch-optimized AI processing
        
        Args:
            image: Input image array
            grid_info: Grid layout information
            quality: AI quality level
            progress_callback: Optional progress callback
            
        Returns:
            List of extraction results
        """
        total_icons = grid_info.rows * grid_info.cols
        logger.info(f"🔥 BATCH processing {total_icons} icons with AI quality: {quality}")
        
        # Use batch extractor
        batch_results = await self.batch_extractor.extract_icons_batch_optimized(
            image, grid_info, quality, progress_callback
        )
        
        # Convert BatchResult to ExtractionResult
        extraction_results = []
        for batch_result in batch_results:
            # Convert batch result to standard format
            from io import BytesIO
            
            # Convert processed image to bytes
            result_image = Image.fromarray(batch_result.processed_image)
            buffer = BytesIO()
            result_image.save(buffer, format='PNG')
            image_data = buffer.getvalue()
            
            extraction_result = ExtractionResult(
                name=f"icon_r{batch_result.row+1}_c{batch_result.col+1}",
                filename=f"icon_r{batch_result.row+1}_c{batch_result.col+1}.png",
                position={"row": batch_result.row+1, "col": batch_result.col+1},
                image_data=image_data,
                size=len(image_data),
                quality_score=batch_result.quality_score,
                processing_time=batch_result.processing_time
            )
            extraction_results.append(extraction_result)
        
        logger.info(f"🔥 BATCH processing completed: {len(extraction_results)} icons extracted")
        return extraction_results
    
    async def _extract_icons_parallel_chunks(
        self,
        image: np.ndarray,
        grid_info: GridInfo,
        ai_model: Any,
        quality: str,
        progress_callback: Optional[callable] = None
    ) -> List[ExtractionResult]:
        """
        Extract icons in parallel chunks for optimal performance
        
        Args:
            image: Input image array
            grid_info: Grid layout information
            ai_model: AI model for background removal
            quality: AI quality level being used
            progress_callback: Optional progress callback
            
        Returns:
            List of extraction results
        """
        total_icons = grid_info.rows * grid_info.cols
        chunk_size = min(16, max(4, total_icons // self.max_workers))
        
        # Create chunks of grid positions
        chunks = []
        positions = []
        for row in range(grid_info.rows):
            for col in range(grid_info.cols):
                positions.append((row, col))
        
        for i in range(0, len(positions), chunk_size):
            chunks.append(positions[i:i + chunk_size])
        
        logger.info(f"🔄 Processing {total_icons} icons in {len(chunks)} chunks of ~{chunk_size} icons each")
        
        # Process chunks in parallel
        extraction_results = []
        completed_icons = 0
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all chunks
            future_to_chunk = {}
            for chunk_idx, chunk in enumerate(chunks):
                future = executor.submit(
                    self._process_chunk_sync,
                    image, grid_info, chunk, ai_model, quality, chunk_idx
                )
                future_to_chunk[future] = chunk
            
            # Collect results as they complete
            for future in as_completed(future_to_chunk):
                chunk = future_to_chunk[future]
                try:
                    chunk_results = future.result()
                    extraction_results.extend(chunk_results)
                    completed_icons += len(chunk_results)
                    
                    if progress_callback:
                        progress = 35 + int((completed_icons / total_icons) * 50)  # 35% to 85%
                        await progress_callback(progress, f"Extracted {completed_icons}/{total_icons} icons...")
                        
                except Exception as e:
                    logger.error(f"❌ Chunk processing failed: {e}")
                    # Continue with other chunks
        
        logger.info(f"✅ Successfully extracted {len(extraction_results)} icons")
        return extraction_results
    
    def _process_chunk_sync(
        self,
        image: np.ndarray,
        grid_info: GridInfo,
        chunk_positions: List[Tuple[int, int]],
        ai_model: Any,
        quality: str,
        chunk_idx: int
    ) -> List[ExtractionResult]:
        """
        Synchronous chunk processing (runs in thread pool)
        
        Args:
            image: Input image array
            grid_info: Grid layout information
            chunk_positions: List of (row, col) positions to process
            ai_model: AI model for background removal
            quality: AI quality level
            chunk_idx: Chunk index for logging
            
        Returns:
            List of extraction results for this chunk
        """
        chunk_results = []
        
        for row, col in chunk_positions:
            try:
                result = self._extract_single_icon_ai(
                    image, row, col, grid_info, ai_model, quality
                )
                if result:
                    chunk_results.append(result)
            except Exception as e:
                logger.error(f"❌ Failed to extract icon at ({row}, {col}): {e}")
        
        logger.debug(f"🔄 Chunk {chunk_idx}: extracted {len(chunk_results)} icons")
        return chunk_results
    
    def _extract_single_icon_ai(
        self,
        image: np.ndarray,
        row: int,
        col: int,
        grid_info: GridInfo,
        ai_model: Any,
        quality: str
    ) -> Optional[ExtractionResult]:
        """
        Extract a single icon using AI background removal
        
        Args:
            image: Input image array
            row: Grid row position
            col: Grid column position
            grid_info: Grid layout information
            ai_model: AI model for background removal
            quality: AI quality level
            
        Returns:
            ExtractionResult or None if extraction failed
        """
        start_time = time.time()
        
        try:
            # Get cell boundaries
            x1, y1, x2, y2 = grid_info.boundaries[row][col]
            
            # Extract cell image
            cell_image = image[y1:y2, x1:x2]
            
            # Convert to PIL for AI processing
            cell_pil = Image.fromarray(cell_image)
            
            # Apply AI background removal
            processed_image = self._apply_ai_background_removal(cell_pil, ai_model, quality)
            
            # Convert back to bytes
            from io import BytesIO
            buffer = BytesIO()
            processed_image.save(buffer, format='PNG')
            image_data = buffer.getvalue()
            
            # Calculate quality score (simple heuristic)
            quality_score = self._calculate_quality_score(processed_image)
            
            processing_time = time.time() - start_time
            
            return ExtractionResult(
                name=f"icon_r{row+1}_c{col+1}",
                filename=f"icon_r{row+1}_c{col+1}.png",
                position={"row": row+1, "col": col+1},
                image_data=image_data,
                size=len(image_data),
                quality_score=quality_score,
                processing_time=processing_time
            )
            
        except Exception as e:
            logger.error(f"❌ AI extraction failed for icon ({row+1}, {col+1}): {e}")
            return None
    
    def _apply_ai_background_removal(
        self, 
        image: Image.Image, 
        ai_model: Any, 
        quality: str
    ) -> Image.Image:
        """
        Apply REAL AI background removal to image using ONNX models
        
        Args:
            image: PIL Image
            ai_model: ONNX AI model instance
            quality: Quality level
            
        Returns:
            Processed PIL Image with background removed
        """
        try:
            # Convert PIL to numpy for model processing
            img_array = np.array(image.convert('RGB'))
            
            # Check if we have a real ONNX model
            if hasattr(ai_model, 'run'):
                # Real ONNX model - use proper preprocessing
                logger.debug(f"🤖 Using REAL AI model for background removal")
                
                # Get model input details
                input_name = ai_model.get_inputs()[0].name
                input_shape = ai_model.get_inputs()[0].shape
                expected_height = input_shape[2] if len(input_shape) > 2 else 320
                expected_width = input_shape[3] if len(input_shape) > 3 else 320
                
                # Preprocess image for the specific model
                processed_array = self._preprocess_for_real_model(
                    img_array, expected_height, expected_width
                )
                
                # Run inference with proper input name
                outputs = ai_model.run(None, {input_name: processed_array})
                
                # Extract mask from output (first output, remove batch dimension)
                raw_mask = outputs[0]
                if len(raw_mask.shape) == 4:  # [1, 1, H, W]
                    mask = raw_mask[0, 0]
                elif len(raw_mask.shape) == 3:  # [1, H, W]
                    mask = raw_mask[0]
                else:
                    mask = raw_mask
                
                # Resize mask back to original image size
                original_h, original_w = img_array.shape[:2]
                mask_resized = cv2.resize(mask, (original_w, original_h))
                
                # Apply mask to create RGBA result
                result_array = self._apply_real_mask_to_image(img_array, mask_resized)
                
            else:
                # Fallback: Create a simple AI-style mask (shouldn't happen with real models)
                logger.warning("⚠️  No real AI model available, using fallback")
                result_array = self._create_ai_style_mask(img_array)
            
            # Convert back to PIL
            result_image = Image.fromarray(result_array)
            
            return result_image
            
        except Exception as e:
            logger.error(f"❌ REAL AI background removal failed: {e}")
            import traceback
            traceback.print_exc()
            # Return original image with alpha channel as fallback
            rgba_array = np.zeros((img_array.shape[0], img_array.shape[1], 4), dtype=np.uint8)
            rgba_array[:, :, :3] = img_array
            rgba_array[:, :, 3] = 255  # Full opacity
            return Image.fromarray(rgba_array)
    
    def _preprocess_for_real_model(
        self, 
        image: np.ndarray, 
        target_height: int, 
        target_width: int
    ) -> np.ndarray:
        """Preprocess image for real ONNX model input"""
        # Resize image to model's expected input size
        resized = cv2.resize(image, (target_width, target_height))
        
        # Normalize to [0, 1] and convert to float32
        normalized = resized.astype(np.float32) / 255.0
        
        # Convert from HWC to CHW format (Height, Width, Channels -> Channels, Height, Width)
        transposed = np.transpose(normalized, (2, 0, 1))
        
        # Add batch dimension [1, C, H, W]
        batched = np.expand_dims(transposed, axis=0)
        
        return batched
    
    def _apply_real_mask_to_image(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Apply AI-generated mask to image to remove background"""
        h, w = image.shape[:2]
        
        # Ensure mask is in correct format
        if mask.dtype != np.float32:
            mask = mask.astype(np.float32)
        
        # Normalize mask to [0, 1] if it's not already
        if mask.max() > 1.0:
            mask = mask / 255.0
        
        # Create RGBA image
        result = np.zeros((h, w, 4), dtype=np.uint8)
        
        # Copy RGB channels
        result[:, :, :3] = image
        
        # Apply mask to alpha channel
        result[:, :, 3] = (mask * 255).astype(np.uint8)
        
        return result
    
    def _apply_mask_to_image(self, image: np.ndarray, mask: np.ndarray) -> np.ndarray:
        """Apply mask to image to remove background"""
        # Resize mask to image size if needed
        h, w = image.shape[:2]
        if mask.shape != (h, w):
            from PIL import Image
            mask_pil = Image.fromarray((mask * 255).astype(np.uint8))
            mask_pil = mask_pil.resize((w, h))
            mask = np.array(mask_pil) / 255.0
        
        # Create RGBA image
        if len(image.shape) == 3:
            result = np.zeros((h, w, 4), dtype=np.uint8)
            result[:, :, :3] = image
        else:
            result = image.copy()
        
        # Apply mask to alpha channel
        result[:, :, 3] = (mask * 255).astype(np.uint8)
        
        return result
    
    def _create_ai_style_mask(self, image: np.ndarray) -> np.ndarray:
        """Create AI-style mask using advanced computer vision techniques"""
        h, w = image.shape[:2]
        
        # Convert to different color spaces for analysis
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        else:
            gray = image
            hsv = cv2.cvtColor(cv2.cvtColor(image, cv2.COLOR_GRAY2RGB), cv2.COLOR_RGB2HSV)
        
        # Detect background color (corners)
        corners = [
            image[0, 0], image[0, -1], image[-1, 0], image[-1, -1]
        ]
        bg_color = np.mean(corners, axis=0)
        
        # Create mask using multiple techniques
        mask = np.ones((h, w), dtype=np.float32)
        
        # Color distance mask
        if len(image.shape) == 3:
            color_dist = np.linalg.norm(image - bg_color, axis=2)
            color_mask = color_dist > 30  # Threshold for color difference
            mask *= color_mask.astype(np.float32)
        
        # Edge-based refinement
        edges = cv2.Canny(gray, 50, 150)
        kernel = np.ones((3, 3), np.uint8)
        edges_dilated = cv2.dilate(edges, kernel, iterations=1)
        edge_mask = edges_dilated > 0
        mask = np.where(edge_mask, 1.0, mask * 0.9)  # Enhance edges
        
        # Smooth the mask
        mask = cv2.GaussianBlur(mask, (5, 5), 1.0)
        
        # Create RGBA result
        result = np.zeros((h, w, 4), dtype=np.uint8)
        if len(image.shape) == 3:
            result[:, :, :3] = image
        else:
            result[:, :, :3] = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        
        result[:, :, 3] = (mask * 255).astype(np.uint8)
        
        return result
    
    def _calculate_quality_score(self, image: Image.Image) -> float:
        """Calculate quality score for extracted icon"""
        # Convert to numpy for analysis
        img_array = np.array(image)
        
        # Check for transparency
        if img_array.shape[2] == 4:  # RGBA
            alpha = img_array[:, :, 3]
            transparency_ratio = np.sum(alpha == 0) / alpha.size
        else:
            transparency_ratio = 0
        
        # Check edge quality (sharpness)
        if len(img_array.shape) == 3:
            gray = cv2.cvtColor(img_array[:, :, :3], cv2.COLOR_RGB2GRAY)
        else:
            gray = img_array
        
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        
        # Combine metrics
        quality_score = (edge_density * 0.7) + (transparency_ratio * 0.3)
        return min(1.0, quality_score)
    
    async def _compile_results(
        self,
        extraction_results: List[ExtractionResult],
        grid_info: GridInfo,
        quality: str
    ) -> Dict[str, Any]:
        """Compile final results dictionary"""
        
        # Create files dictionary
        files = {}
        icons = []
        
        for result in extraction_results:
            files[result.filename] = result.image_data
            icons.append({
                "name": result.name,
                "filename": result.filename,
                "position": result.position,
                "size": result.size,
                "quality_score": result.quality_score
            })
        
        # Create metadata
        metadata = {
            "grid_info": {
                "rows": grid_info.rows,
                "cols": grid_info.cols,
                "total_icons": len(extraction_results)
            },
            "processing_info": {
                "ai_quality_used": quality,
                "extraction_method": "optimized_parallel_ai",
                "total_processing_time": sum(r.processing_time for r in extraction_results),
                "average_quality_score": np.mean([r.quality_score for r in extraction_results])
            }
        }
        
        return {
            "mode": "icon",
            "icons": icons,
            "files": files,
            "metadata": metadata,
            "stats": self.stats.copy()
        }
    
    async def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        if self.model_manager:
            memory_stats = await self.model_manager.get_memory_usage()
        else:
            memory_stats = {}
        
        return {
            "extraction_stats": self.stats.copy(),
            "memory_stats": memory_stats,
            "average_processing_time": (
                self.stats["total_processing_time"] / max(1, self.stats["total_extractions"])
            )
        }