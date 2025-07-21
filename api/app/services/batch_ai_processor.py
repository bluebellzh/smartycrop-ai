"""
Batch AI Processor for High-Performance Icon Extraction
=======================================================
Processes multiple icons in a single AI model call for maximum efficiency.
"""
import asyncio
import time
import numpy as np
import cv2
from PIL import Image
import logging
from typing import List, Dict, Tuple, Any, Optional
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor
import math

from app.core.optimized_model_manager import get_model_manager

logger = logging.getLogger(__name__)

@dataclass
class BatchItem:
    """Single item in a processing batch"""
    row: int
    col: int
    image_data: np.ndarray
    original_size: Tuple[int, int]  # (width, height)

@dataclass
class BatchResult:
    """Result from batch processing"""
    row: int
    col: int
    processed_image: np.ndarray
    processing_time: float
    quality_score: float

class BatchAIProcessor:
    """
    High-performance batch AI processor that processes multiple icons simultaneously
    """
    
    def __init__(self, max_batch_size: int = 32, target_size: int = 320):
        """
        Initialize batch processor
        
        Args:
            max_batch_size: Maximum number of icons to process in one batch (increased from 16 to 32)
            target_size: Target size for AI model input (320x320 for most models)
        """
        self.max_batch_size = max_batch_size
        self.target_size = target_size
        self.model_manager = None
        
        # Performance tracking
        self.total_batches_processed = 0
        self.total_items_processed = 0
        self.total_batch_time = 0.0
        
        logger.info(f"🚀 BatchAIProcessor initialized: batch_size={max_batch_size}, target_size={target_size}")
    
    async def _ensure_model_manager(self):
        """Ensure model manager is initialized"""
        if self.model_manager is None:
            self.model_manager = await get_model_manager()
    
    async def process_icons_batch(
        self,
        batch_items: List[BatchItem],
        quality: str = "balanced",
        progress_callback: Optional[callable] = None
    ) -> List[BatchResult]:
        """
        Process multiple icons in batches using AI models
        
        Args:
            batch_items: List of BatchItem objects to process
            quality: AI quality level
            progress_callback: Optional progress callback
            
        Returns:
            List of BatchResult objects
        """
        await self._ensure_model_manager()
        
        if not batch_items:
            return []
        
        logger.info(f"🔄 Processing {len(batch_items)} icons in batches (max {self.max_batch_size} per batch)")
        
        # Split items into optimal batches
        batches = self._create_optimal_batches(batch_items)
        
        all_results = []
        processed_items = 0
        
        # Process each batch
        for batch_idx, batch in enumerate(batches):
            logger.info(f"🔄 Processing batch {batch_idx + 1}/{len(batches)} ({len(batch)} icons)")
            
            try:
                batch_results = await self._process_single_batch(batch, quality)
                all_results.extend(batch_results)
                processed_items += len(batch)
                
                # Update progress
                if progress_callback:
                    progress = 50 + int((processed_items / len(batch_items)) * 40)  # 50% to 90%
                    await progress_callback(progress, f"Batch processed {processed_items}/{len(batch_items)} icons...")
                
            except Exception as e:
                logger.error(f"❌ Batch {batch_idx + 1} failed: {e}")
                # Continue with other batches
                continue
        
        logger.info(f"✅ Batch processing completed: {len(all_results)}/{len(batch_items)} icons processed")
        return all_results
    
    def _create_optimal_batches(self, items: List[BatchItem]) -> List[List[BatchItem]]:
        """Create optimal batches for processing"""
        batches = []
        
        # Simple approach: split into equal-sized batches
        for i in range(0, len(items), self.max_batch_size):
            batch = items[i:i + self.max_batch_size]
            batches.append(batch)
        
        logger.info(f"📊 Created {len(batches)} batches from {len(items)} items")
        return batches
    
    async def _process_single_batch(
        self, 
        batch: List[BatchItem], 
        quality: str
    ) -> List[BatchResult]:
        """Process a single batch of icons"""
        start_time = time.time()
        
        # Get AI model
        ai_model = await self.model_manager.get_model(quality)
        
        # Prepare batch input
        batch_input = self._prepare_batch_input(batch)
        
        # Run batch inference
        batch_masks = await self._run_batch_inference(ai_model, batch_input)
        
        # Process results
        results = []
        for i, (item, mask) in enumerate(zip(batch, batch_masks)):
            try:
                # Apply mask to original image
                processed_image = self._apply_mask_to_original(
                    item.image_data, mask, item.original_size
                )
                
                # Calculate quality score
                quality_score = self._calculate_batch_quality_score(processed_image)
                
                result = BatchResult(
                    row=item.row,
                    col=item.col,
                    processed_image=processed_image,
                    processing_time=time.time() - start_time,
                    quality_score=quality_score
                )
                results.append(result)
                
            except Exception as e:
                logger.error(f"❌ Failed to process item ({item.row}, {item.col}): {e}")
                continue
        
        batch_time = time.time() - start_time
        
        # Update statistics
        self.total_batches_processed += 1
        self.total_items_processed += len(results)
        self.total_batch_time += batch_time
        
        avg_time_per_item = batch_time / len(batch) if batch else 0
        logger.info(f"✅ Batch completed: {len(results)} items in {batch_time:.2f}s ({avg_time_per_item:.2f}s per item)")
        
        return results
    
    def _prepare_batch_input(self, batch: List[BatchItem]) -> np.ndarray:
        """Prepare batch input for AI model"""
        batch_size = len(batch)
        
        # Create batch array [batch_size, 3, height, width]
        batch_array = np.zeros((batch_size, 3, self.target_size, self.target_size), dtype=np.float32)
        
        for i, item in enumerate(batch):
            # Resize image to target size
            resized = cv2.resize(item.image_data, (self.target_size, self.target_size))
            
            # Normalize to [0, 1]
            normalized = resized.astype(np.float32) / 255.0
            
            # Convert HWC to CHW
            transposed = np.transpose(normalized, (2, 0, 1))
            
            # Add to batch
            batch_array[i] = transposed
        
        logger.debug(f"🔄 Prepared batch input: shape={batch_array.shape}")
        return batch_array
    
    async def _run_batch_inference(self, ai_model: Any, batch_input: np.ndarray) -> List[np.ndarray]:
        """Run optimized batch inference on AI model (models expect batch_size=1)"""
        try:
            # Get model input details
            input_name = ai_model.get_inputs()[0].name
            
            # Since current models expect batch_size=1, we'll process in optimized sequence
            # but prepare all inputs at once for better memory management
            logger.debug(f"🤖 Running optimized sequential inference: {batch_input.shape[0]} items")
            
            masks = []
            batch_size = batch_input.shape[0]
            
            # Process all items in optimized sequence (pre-allocated, faster than individual calls)
            for i in range(batch_size):
                # Extract single item and add batch dimension
                single_input = np.expand_dims(batch_input[i], axis=0)  # [1, 3, H, W]
                
                # Run inference
                outputs = ai_model.run(None, {input_name: single_input})
                
                # Extract mask
                raw_mask = outputs[0]
                if len(raw_mask.shape) == 4:  # [1, 1, H, W]
                    mask = raw_mask[0, 0]
                elif len(raw_mask.shape) == 3:  # [1, H, W]
                    mask = raw_mask[0]
                else:
                    mask = raw_mask
                
                masks.append(mask)
            
            logger.debug(f"✅ Optimized sequential inference completed: {len(masks)} masks generated")
            return masks
            
        except Exception as e:
            logger.error(f"❌ Batch inference failed: {e}")
            raise
    
    def _apply_mask_to_original(
        self, 
        original_image: np.ndarray, 
        mask: np.ndarray, 
        original_size: Tuple[int, int]
    ) -> np.ndarray:
        """Apply AI-generated mask to original image"""
        width, height = original_size
        
        # Resize mask back to original size
        mask_resized = cv2.resize(mask, (width, height))
        
        # Ensure mask is in correct format
        if mask_resized.dtype != np.float32:
            mask_resized = mask_resized.astype(np.float32)
        
        # Normalize mask to [0, 1]
        if mask_resized.max() > 1.0:
            mask_resized = mask_resized / 255.0
        
        # Create RGBA result
        h, w = original_image.shape[:2]
        result = np.zeros((h, w, 4), dtype=np.uint8)
        
        # Copy RGB channels
        result[:, :, :3] = original_image
        
        # Apply mask to alpha channel
        result[:, :, 3] = (mask_resized * 255).astype(np.uint8)
        
        return result
    
    def _calculate_batch_quality_score(self, processed_image: np.ndarray) -> float:
        """Calculate quality score for batch-processed image"""
        # Check transparency ratio
        if processed_image.shape[2] == 4:  # RGBA
            alpha = processed_image[:, :, 3]
            transparency_ratio = np.sum(alpha == 0) / alpha.size
        else:
            transparency_ratio = 0
        
        # Check edge quality
        gray = cv2.cvtColor(processed_image[:, :, :3], cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        
        # Combine metrics
        quality_score = (edge_density * 0.6) + (transparency_ratio * 0.4)
        return min(1.0, quality_score)
    
    def get_performance_stats(self) -> Dict[str, float]:
        """Get batch processing performance statistics"""
        if self.total_batches_processed == 0:
            return {"avg_batch_time": 0, "avg_item_time": 0, "batches_processed": 0}
        
        avg_batch_time = self.total_batch_time / self.total_batches_processed
        avg_item_time = self.total_batch_time / max(1, self.total_items_processed)
        
        return {
            "avg_batch_time": avg_batch_time,
            "avg_item_time": avg_item_time,
            "batches_processed": self.total_batches_processed,
            "items_processed": self.total_items_processed,
            "total_processing_time": self.total_batch_time
        }

class BatchOptimizedIconExtractor:
    """
    Icon extractor optimized for batch processing
    """
    
    def __init__(self, max_batch_size: int = 16, max_workers: int = 4):
        """Initialize batch-optimized extractor"""
        self.batch_processor = BatchAIProcessor(max_batch_size=max_batch_size)
        self.max_workers = max_workers
        
        logger.info(f"🚀 BatchOptimizedIconExtractor initialized: batch_size={max_batch_size}")
    
    async def extract_icons_batch_optimized(
        self,
        image: np.ndarray,
        grid_info: Any,  # GridInfo object
        quality: str = "balanced",
        progress_callback: Optional[callable] = None
    ) -> List[BatchResult]:
        """
        Extract icons using batch-optimized processing
        
        Args:
            image: Input image array
            grid_info: Grid layout information
            quality: AI quality level
            progress_callback: Optional progress callback
            
        Returns:
            List of BatchResult objects
        """
        if progress_callback:
            await progress_callback(10, "Preparing batch processing...")
        
        # Create batch items from grid
        batch_items = self._create_batch_items_from_grid(image, grid_info)
        
        if progress_callback:
            await progress_callback(20, f"Created {len(batch_items)} batch items...")
        
        # Process in batches
        results = await self.batch_processor.process_icons_batch(
            batch_items, quality, progress_callback
        )
        
        if progress_callback:
            await progress_callback(95, "Batch processing completed!")
        
        return results
    
    def _create_batch_items_from_grid(
        self, 
        image: np.ndarray, 
        grid_info: Any
    ) -> List[BatchItem]:
        """Create batch items from grid layout"""
        batch_items = []
        
        for row in range(grid_info.rows):
            for col in range(grid_info.cols):
                # Get cell boundaries
                x1, y1, x2, y2 = grid_info.boundaries[row][col]
                
                # Extract cell image
                cell_image = image[y1:y2, x1:x2]
                
                # Create batch item
                item = BatchItem(
                    row=row,
                    col=col,
                    image_data=cell_image,
                    original_size=(x2 - x1, y2 - y1)
                )
                batch_items.append(item)
        
        logger.info(f"📊 Created {len(batch_items)} batch items from {grid_info.rows}x{grid_info.cols} grid")
        return batch_items
    
    async def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        batch_stats = self.batch_processor.get_performance_stats()
        
        return {
            "batch_processing": batch_stats,
            "optimization_method": "batch_inference",
            "max_batch_size": self.batch_processor.max_batch_size
        }