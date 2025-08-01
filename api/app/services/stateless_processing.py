"""
Optimized Stateless processing service for SmartyCrop
Handles processing without persistent storage using memory-conscious AI models
"""
import os
import tempfile
import shutil
import asyncio
import json
import pickle
import time
from pathlib import Path
from typing import Dict, Any, Optional, AsyncGenerator, List
from contextlib import asynccontextmanager
from datetime import datetime
from io import BytesIO

from PIL import Image
import redis.asyncio as redis
from fastapi import HTTPException

from app.core.config import get_settings
import structlog
from app.core.metrics import (
    track_job_metrics,
    track_file_processed,
    track_background_removal,
    track_background_replacement,
    track_cache_operation,
    track_cleanup_operation,
    jobs_created_total,
    active_jobs
)
from app.services.optimized_icon_extractor import OptimizedIconExtractor
from app.services.intelligent_cache import get_intelligent_cache

settings = get_settings()
logger = structlog.get_logger(__name__)


class StatelessProcessingService:
    """Optimized service for processing files without persistent storage"""
    
    def __init__(self):
        self.redis_client = None
        if settings.enable_result_cache:
            self.redis_client = redis.from_url(settings.redis_url)
        
        # Initialize optimized icon extractor with intelligent caching
        self.icon_extractor = OptimizedIconExtractor(max_workers=4, enable_batch_processing=True)
        self.intelligent_cache = None
        logger.info("🚀 StatelessProcessingService initialized with OptimizedIconExtractor + IntelligentCache")
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.redis_client:
            await self.redis_client.close()
    
    @asynccontextmanager
    async def temporary_processing_directory(self):
        """Context manager for temporary processing directory"""
        temp_dir = tempfile.mkdtemp(
            prefix="iconextract_", 
            dir=settings.temp_dir
        )
        try:
            yield Path(temp_dir)
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
            track_cleanup_operation()
    
    async def _ensure_intelligent_cache(self):
        """Ensure intelligent cache is initialized"""
        if self.intelligent_cache is None:
            self.intelligent_cache = await get_intelligent_cache()

    @track_job_metrics("stateless")
    async def process_image(
        self, 
        file_data: bytes, 
        mode: str, 
        options: Dict[str, Any],
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Process image with intelligent multi-level caching
        
        Args:
            file_data: Raw image data
            mode: Processing mode (icon, portrait, object)
            options: Processing options
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dictionary containing processing results
        """
        await self._ensure_intelligent_cache()
        
        # For icon mode, use intelligent cache
        if mode == "icon":
            # Extract grid info for cache key
            grid_info = self._extract_grid_info(options)
            quality = options.get("quality", "balanced")
            
            # Check intelligent cache first
            cached_result = await self.intelligent_cache.get(
                file_data, grid_info, quality, options
            )
            if cached_result:
                logger.info("🚀 Intelligent cache HIT - instant response!")
                track_cache_operation("intelligent", "hit")
                return cached_result
            else:
                track_cache_operation("intelligent", "miss")
        
        # Fallback to old cache for non-icon modes
        elif self.redis_client:
            cache_key = self._generate_cache_key(file_data, mode, options)
            cached_result = await self.redis_client.get(cache_key)
            if cached_result:
                logger.info("Cache hit for processing request")
                track_cache_operation("result", "hit")
                return pickle.loads(cached_result)
            else:
                track_cache_operation("result", "miss")
        
        # Track job creation and start time
        jobs_created_total.labels(mode=mode).inc()
        start_time = time.time()
        
        # Track file metrics
        file_size = len(file_data)
        file_type = "image"  # Could be enhanced with actual detection
        track_file_processed(mode, file_type, file_size)
        
        # Process based on mode
        async with self.temporary_processing_directory() as temp_dir:
            if progress_callback:
                await progress_callback(10, "Setting up processing environment...")
            
            # Save input file
            input_path = temp_dir / "input.png"
            with open(input_path, "wb") as f:
                f.write(file_data)
            
            if mode == "icon":
                result = await self._process_icon_extraction(
                    input_path, temp_dir, options, progress_callback
                )
            elif mode == "portrait":
                result = await self._process_portrait_removal(
                    input_path, temp_dir, options, progress_callback
                )
            elif mode == "object":
                result = await self._process_object_segmentation(
                    input_path, temp_dir, options, progress_callback
                )
            else:
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported processing mode: {mode}"
                )
            
            # Calculate processing time for cache metrics
            processing_time = time.time() - start_time if 'start_time' in locals() else 0
            
            # Cache result intelligently
            if mode == "icon":
                # Store in intelligent cache
                await self.intelligent_cache.set(
                    file_data, grid_info, quality, options, result, processing_time
                )
                logger.info("💾 Result stored in intelligent cache")
            elif self.redis_client:
                # Fallback cache for non-icon modes
                await self.redis_client.setex(
                    cache_key, 
                    settings.cache_ttl, 
                    pickle.dumps(result)
                )
            
            return result
    
    async def _process_icon_extraction(
        self, 
        input_path: Path, 
        temp_dir: Path, 
        options: Dict[str, Any],
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """Process icon extraction using optimized AI extractor (no subprocess)"""
        logger.info("🚀 Using OptimizedIconExtractor for faster processing")
        
        if progress_callback:
            await progress_callback(20, "Loading image for AI processing...")
        
        # Load image directly (no subprocess overhead)
        image = Image.open(input_path).convert('RGB')
        
        if progress_callback:
            await progress_callback(25, "Optimizing AI model selection...")
        
        # Use optimized icon extractor
        results = await self.icon_extractor.extract_icons_parallel(
            image=image,
            options=options,
            progress_callback=progress_callback
        )
        
        logger.info(f"✅ Optimized extraction completed - processed {len(results.get('icons', []))} icons")
        return results
    
    async def _process_portrait_removal(
        self, 
        input_path: Path, 
        temp_dir: Path, 
        options: Dict[str, Any],
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """Process portrait background removal"""
        if progress_callback:
            await progress_callback(20, "Analyzing portrait...")
        
        # First phase: Remove background
        removed_data = await self._remove_background(input_path, "portrait")
        
        if progress_callback:
            await progress_callback(60, "Removing background...")
        
        # Second phase: Apply new background if specified
        final_data = await self._apply_background(
            removed_data, 
            options.get("background", {"type": "transparent"})
        )
        
        if progress_callback:
            await progress_callback(90, "Finalizing portrait...")
        
        results = {
            "mode": "portrait",
            "files": {
                "portrait_processed.png": final_data
            },
            "metadata": {
                "background_removed": True,
                "background_type": options.get("background", {}).get("type", "transparent")
            }
        }
        
        if progress_callback:
            await progress_callback(100, "Portrait processing completed!")
        
        return results
    
    async def _process_object_segmentation(
        self, 
        input_path: Path, 
        temp_dir: Path, 
        options: Dict[str, Any],
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """Process object segmentation"""
        if progress_callback:
            await progress_callback(20, "Analyzing objects...")
        
        # First phase: Segment objects
        segmented_data = await self._remove_background(input_path, "object")
        
        if progress_callback:
            await progress_callback(60, "Segmenting objects...")
        
        # Second phase: Apply new background if specified
        final_data = await self._apply_background(
            segmented_data, 
            options.get("background", {"type": "transparent"})
        )
        
        if progress_callback:
            await progress_callback(90, "Finalizing objects...")
        
        results = {
            "mode": "object",
            "files": {
                "object_segmented.png": final_data
            },
            "metadata": {
                "objects_segmented": True,
                "background_type": options.get("background", {}).get("type", "transparent")
            }
        }
        
        if progress_callback:
            await progress_callback(100, "Object segmentation completed!")
        
        return results
    
    async def _remove_background(self, input_path: Path, mode: str) -> bytes:
        """Remove background using AI models"""
        # Read image data
        with open(input_path, "rb") as f:
            input_data = f.read()
        
        # Use Runware for portrait mode if enabled
        if mode == "portrait" and settings.enable_runware_portrait:
            try:
                logger.info("Using Runware Bria RMBG 2.0 for portrait background removal")
                
                # Initialize Runware service if needed
                if not hasattr(self, 'runware_service'):
                    from app.services.runware_portrait_service import get_runware_service
                    self.runware_service = get_runware_service()
                
                # Remove background using Runware
                output_data = await self.runware_service.remove_background(input_data)
                
                # Verify output is RGBA PNG
                img = Image.open(BytesIO(output_data))
                if img.mode != 'RGBA':
                    logger.warning("Runware output not RGBA, converting...")
                    img = img.convert('RGBA')
                    buffer = BytesIO()
                    img.save(buffer, format='PNG')
                    buffer.seek(0)
                    output_data = buffer.read()
                
                logger.info("Successfully removed background with Runware")
                return output_data
                
            except Exception as e:
                logger.error(f"Runware failed, falling back to u2netp: {e}")
                # Fall through to existing models
        
        # Use existing AI models for other modes or as fallback
        if not settings.enable_ai_models:
            logger.warning("AI models disabled, using simulation")
            return await self._simulate_background_removal(input_path, mode)
        
        try:
            # Use AI model manager
            from app.core.ai_models import ai_model_manager
            
            if not ai_model_manager.is_available():
                logger.warning("AI models not available, using simulation")
                return await self._simulate_background_removal(input_path, mode)
            
            # Remove background using AI model manager
            output_data = await ai_model_manager.remove_background(input_data, mode)
            return output_data
            
        except Exception as e:
            logger.error(f"Background removal failed: {e}")
            return await self._simulate_background_removal(input_path, mode)
    
    async def _simulate_background_removal(self, input_path: Path, mode: str) -> bytes:
        """Simulate background removal for testing"""
        img = Image.open(input_path).convert("RGBA")
        
        # Create a simple mask based on mode
        mask = Image.new("L", img.size, 0)
        from PIL import ImageDraw
        draw = ImageDraw.Draw(mask)
        
        width, height = img.size
        
        if mode == "portrait":
            # Oval mask for portrait
            margin = min(width, height) // 4
            draw.ellipse([margin, margin // 2, width - margin, height - margin // 2], fill=255)
        else:
            # Rectangle mask for object
            margin = min(width, height) // 3
            draw.rectangle([margin, margin, width - margin, height - margin], fill=255)
        
        # Apply mask
        img.putalpha(mask)
        
        # Convert to bytes
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        return buffer.getvalue()
    
    def _extract_grid_info(self, options: Dict[str, Any]) -> Dict[str, Any]:
        """Extract grid information from processing options"""
        return {
            "rows": options.get("grid_rows", "auto"),
            "cols": options.get("grid_cols", "auto"),
            "spacing": options.get("grid_spacing", 0),
            "padding": options.get("grid_padding", 0)
        }
    
    async def get_cache_stats(self) -> Dict[str, Any]:
        """Get comprehensive cache statistics"""
        await self._ensure_intelligent_cache()
        
        # Get intelligent cache stats
        cache_stats = await self.intelligent_cache.get_stats()
        
        # Get traditional cache stats if available
        traditional_stats = {}
        if self.redis_client:
            try:
                info = await self.redis_client.info("memory")
                traditional_stats = {
                    "redis_memory_usage": info.get("used_memory_human", "N/A"),
                    "redis_connected": True
                }
            except:
                traditional_stats = {"redis_connected": False}
        
        return {
            "intelligent_cache": cache_stats,
            "traditional_cache": traditional_stats,
            "processing_service": {
                "icon_extractor_type": "OptimizedIconExtractor",
                "batch_processing_enabled": hasattr(self.icon_extractor, 'enable_batch_processing') and self.icon_extractor.enable_batch_processing,
                "max_workers": getattr(self.icon_extractor, 'max_workers', 4)
            }
        }
    
    async def _apply_background(self, image_data: bytes, background_option: Dict[str, Any]) -> bytes:
        """Apply background to transparent image"""
        if not background_option or background_option.get("type") == "transparent":
            return image_data
        
        # Load image with alpha channel
        image = Image.open(BytesIO(image_data)).convert("RGBA")
        
        if background_option["type"] == "color":
            # Apply solid color background
            color = background_option.get("value", "#FFFFFF")
            bg = Image.new("RGBA", image.size, color)
            bg.paste(image, mask=image.split()[3])
            result = bg.convert("RGB")
            
        elif background_option["type"] == "blur":
            # Apply blur background with proper implementation
            blur_intensity = background_option.get("intensity", 10)
            original_image_data = background_option.get("original_image")
            
            if original_image_data:
                # Use the original image for blur background
                from PIL import ImageFilter
                original = Image.open(BytesIO(original_image_data)).convert("RGBA")
                
                # Apply Gaussian blur
                blurred = original.filter(ImageFilter.GaussianBlur(radius=blur_intensity))
                
                # Paste the extracted subject onto blurred background
                blurred.paste(image, mask=image.split()[3])
                result = blurred.convert("RGB")
            else:
                # Fallback: Create a blurred version using the extracted image
                # Expand the canvas and blur
                from PIL import ImageFilter
                
                # Create a larger canvas
                padding = blur_intensity * 10
                new_size = (image.size[0] + padding * 2, image.size[1] + padding * 2)
                expanded = Image.new("RGBA", new_size, (255, 255, 255, 0))
                
                # Paste the image in the center
                paste_pos = (padding, padding)
                expanded.paste(image, paste_pos)
                
                # Create a blurred background from the expanded image
                bg_blurred = expanded.filter(ImageFilter.GaussianBlur(radius=blur_intensity * 2))
                
                # Create final image
                result = Image.new("RGB", image.size, (245, 245, 245))
                
                # Copy the blurred background to result
                crop_box = (padding, padding, padding + image.size[0], padding + image.size[1])
                result.paste(bg_blurred.crop(crop_box))
                
                # Paste the original subject on top
                result.paste(image.convert("RGB"), mask=image.split()[3])
            
        else:
            # Default to transparent
            result = image
        
        # Convert back to bytes
        buffer = BytesIO()
        result.save(buffer, format="PNG")
        return buffer.getvalue()
    
    def _generate_cache_key(self, file_data: bytes, mode: str, options: Dict[str, Any]) -> str:
        """Generate cache key for processing request"""
        import hashlib
        
        # Create hash from file data
        file_hash = hashlib.sha256(file_data).hexdigest()[:16]
        
        # Create hash from options
        options_str = json.dumps(options, sort_keys=True)
        options_hash = hashlib.sha256(options_str.encode()).hexdigest()[:8]
        
        return f"process:{mode}:{file_hash}:{options_hash}"
    
    async def create_zip_response(self, results: Dict[str, Any]) -> bytes:
        """Create ZIP file from processing results"""
        import zipfile
        
        zip_buffer = BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add all files
            for filename, file_data in results.get("files", {}).items():
                zipf.writestr(filename, file_data)
            
            # Add metadata
            if results.get("metadata"):
                zipf.writestr("metadata.json", json.dumps(results["metadata"], indent=2))
        
        zip_buffer.seek(0)
        return zip_buffer.getvalue()