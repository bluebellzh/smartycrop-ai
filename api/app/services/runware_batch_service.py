"""
Runware Batch API Service for optimized batch processing
"""
import asyncio
import base64
import uuid
import time
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import structlog
import httpx
from PIL import Image
import io

from app.core.config import get_settings
from app.core.metrics import (
    runware_api_calls,
    runware_api_cost,
    runware_processing_time,
)

logger = structlog.get_logger(__name__)
settings = get_settings()


@dataclass
class BatchTask:
    """Represents a single task in a batch"""
    task_id: str  # Internal ID for tracking
    task_uuid: str  # UUID for Runware API
    task_type: str  # imageBackgroundRemoval, imageInference, etc.
    image_data: bytes
    metadata: Dict[str, Any]  # Additional task-specific parameters


@dataclass
class BatchResult:
    """Result from a batch operation"""
    task_id: str
    success: bool
    image_data: Optional[bytes] = None
    error: Optional[str] = None
    cost: float = 0.0
    processing_time: float = 0.0
    metadata: Optional[Dict[str, Any]] = None


class RunwareBatchService:
    """
    Service for optimized batch processing using Runware's native batch API
    """
    
    def __init__(self):
        self.api_key = settings.runware_api_key
        self.http_url = settings.runware_http_url
        self.batch_size = settings.runware_batch_size
        self.max_batch_size = settings.runware_max_batch_size
        self.min_batch_size = settings.runware_min_batch_size
        self.batch_timeout = settings.runware_batch_timeout
        self.retry_batch_size = settings.runware_batch_retry_size
        self.enable_batch = settings.runware_enable_batch_api
        
        logger.info(
            "RunwareBatchService initialized",
            batch_size=self.batch_size,
            max_batch_size=self.max_batch_size,
            min_batch_size=self.min_batch_size,
            batch_enabled=self.enable_batch,
            api_configured=bool(self.api_key),
            http_url=self.http_url
        )
        
    def calculate_optimal_batch_size(
        self, 
        total_items: int, 
        priority: str = "normal"
    ) -> int:
        """
        Calculate optimal batch size based on workload and priority
        
        Args:
            total_items: Total number of items to process
            priority: Processing priority (high, normal, low)
            
        Returns:
            Optimal batch size
        """
        if not self.enable_batch:
            logger.debug("Batch API disabled, using single processing")
            return 1  # Fallback to single processing if batch disabled
            
        if priority == "high":
            # Smaller batches for faster first result
            batch_size = min(self.min_batch_size, total_items)
        elif priority == "low":
            # Larger batches for efficiency
            batch_size = min(self.max_batch_size, total_items)
        else:
            # Default optimal size
            batch_size = min(self.batch_size, total_items)
            
        # Adjust based on total items
        if total_items <= self.min_batch_size:
            batch_size = total_items
        elif total_items > 100:
            # Use larger batches for bulk processing
            batch_size = min(self.batch_size * 2, self.max_batch_size)
        
        logger.debug(
            "Calculated optimal batch size",
            total_items=total_items,
            priority=priority,
            optimal_size=batch_size,
            chunks_needed=(total_items + batch_size - 1) // batch_size
        )
            
        return batch_size
    
    def _encode_image(self, image_data: bytes) -> str:
        """Convert image bytes to data URI format"""
        base64_data = base64.b64encode(image_data).decode("utf-8")
        
        # Detect image format
        if image_data.startswith(b"\x89PNG"):
            mime_type = "image/png"
        elif image_data.startswith(b"\xFF\xD8\xFF"):
            mime_type = "image/jpeg"
        elif image_data.startswith(b"RIFF") and b"WEBP" in image_data[:12]:
            mime_type = "image/webp"
        else:
            mime_type = "image/png"
            
        return f"data:{mime_type};base64,{base64_data}"
    
    def _decode_data_uri(self, data_uri: str) -> bytes:
        """Decode data URI to bytes"""
        try:
            header, encoded = data_uri.split(",", 1)
            return base64.b64decode(encoded)
        except Exception as e:
            logger.error(f"Failed to decode data URI: {str(e)}")
            raise
    
    async def process_background_removal_batch(
        self,
        images: List[Tuple[str, bytes]],
        output_format: str = "PNG"
    ) -> List[BatchResult]:
        """
        Process multiple images for background removal in a single batch
        
        Args:
            images: List of (image_id, image_bytes) tuples
            output_format: Output format (PNG, JPEG, WEBP)
            
        Returns:
            List of BatchResult objects
        """
        if not self.api_key:
            logger.error("Runware API key not configured")
            raise ValueError("Runware API key not configured")
            
        logger.info(
            "Starting batch background removal",
            image_count=len(images),
            output_format=output_format,
            batch_enabled=self.enable_batch
        )
            
        if not self.enable_batch and len(images) > 1:
            # Fallback to sequential processing if batch disabled
            logger.info("Batch API disabled, falling back to sequential processing")
            results = []
            for image_id, image_data in images:
                result = await self._process_single_background_removal(
                    image_id, image_data, output_format
                )
                results.append(result)
            return results
            
        start_time = time.time()
        
        # Create batch tasks
        batch_tasks = []
        task_mapping = {}  # Map UUID to our internal ID
        
        for image_id, image_data in images:
            task_uuid = str(uuid.uuid4())
            task_mapping[task_uuid] = image_id
            
            batch_tasks.append({
                "taskType": "imageBackgroundRemoval",
                "taskUUID": task_uuid,
                "inputImage": self._encode_image(image_data),
                "outputFormat": output_format,
                "outputType": "base64Data",
                "model": settings.runware_model,  # Bria RMBG 2.0
                "includeCost": True,
            })
        
        try:
            # Make batch API request
            async with httpx.AsyncClient(timeout=self.batch_timeout) as client:
                response = await client.post(
                    f"{self.http_url}/tasks",
                    json=batch_tasks,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    }
                )
                response.raise_for_status()
                
            result_data = response.json()
            processing_time = time.time() - start_time
            
            # Track metrics
            runware_processing_time.labels(model=settings.runware_model).observe(
                processing_time
            )
            runware_api_calls.labels(
                status="success", 
                model=settings.runware_model
            ).inc()
            
            # Process results
            results = []
            total_cost = 0.0
            
            for task_result in result_data.get("data", []):
                task_uuid = task_result.get("taskUUID")
                image_id = task_mapping.get(task_uuid)
                
                if not image_id:
                    logger.error(f"Unknown task UUID in response: {task_uuid}")
                    continue
                
                # Check for errors
                if task_result.get("error"):
                    results.append(BatchResult(
                        task_id=image_id,
                        success=False,
                        error=task_result.get("error"),
                        processing_time=processing_time / len(images)
                    ))
                    continue
                
                # Extract image data
                image_data_field = None
                for field in ["imageBase64Data", "imageBase64", "base64Data", "imageDataURI"]:
                    if field in task_result:
                        image_data_field = task_result[field]
                        break
                
                if not image_data_field:
                    results.append(BatchResult(
                        task_id=image_id,
                        success=False,
                        error="No image data in response",
                        processing_time=processing_time / len(images)
                    ))
                    continue
                
                # Decode image
                if image_data_field.startswith("data:"):
                    image_bytes = self._decode_data_uri(image_data_field)
                else:
                    image_bytes = base64.b64decode(image_data_field)
                
                # Ensure RGBA format for transparency
                img = Image.open(io.BytesIO(image_bytes))
                if img.mode != "RGBA":
                    img = img.convert("RGBA")
                
                output_buffer = io.BytesIO()
                img.save(output_buffer, format=output_format, optimize=True)
                output_buffer.seek(0)
                
                # Track cost
                cost = task_result.get("cost", 0.0)
                total_cost += cost
                
                results.append(BatchResult(
                    task_id=image_id,
                    success=True,
                    image_data=output_buffer.read(),
                    cost=cost,
                    processing_time=processing_time / len(images),
                    metadata={
                        "model": settings.runware_model,
                        "original_size": img.size,
                        "mode": img.mode,
                    }
                ))
            
            # Track total cost
            if total_cost > 0:
                runware_api_cost.labels(model=settings.runware_model).inc(
                    int(total_cost * 100)  # Convert to cents
                )
                logger.info(f"Batch processing cost: ${total_cost:.4f}")
            
            return results
            
        except httpx.HTTPStatusError as e:
            logger.error(
                f"Runware batch HTTP error: {e.response.status_code} - {e.response.text}"
            )
            runware_api_calls.labels(
                status="http_error", 
                model=settings.runware_model
            ).inc()
            
            # Return failure for all items
            return [
                BatchResult(
                    task_id=task_id,
                    success=False,
                    error=f"HTTP {e.response.status_code}: {e.response.text}",
                    processing_time=time.time() - start_time
                )
                for task_id in task_mapping.values()
            ]
            
        except Exception as e:
            logger.error(f"Runware batch processing failed: {e}")
            runware_api_calls.labels(
                status="error", 
                model=settings.runware_model
            ).inc()
            
            # Return failure for all items
            return [
                BatchResult(
                    task_id=image_id,
                    success=False,
                    error=str(e),
                    processing_time=time.time() - start_time
                )
                for image_id, _ in images
            ]
    
    async def process_style_generation_batch(
        self,
        images: List[Tuple[str, bytes, str, str, Dict[str, Any]]],
    ) -> List[BatchResult]:
        """
        Process multiple images for style generation in a single batch
        
        Args:
            images: List of (image_id, image_bytes, model, prompt, params) tuples
            
        Returns:
            List of BatchResult objects
        """
        if not self.api_key:
            raise ValueError("Runware API key not configured")
            
        if not self.enable_batch and len(images) > 1:
            # Fallback to sequential processing
            results = []
            for image_id, image_data, model, prompt, params in images:
                result = await self._process_single_style_generation(
                    image_id, image_data, model, prompt, params
                )
                results.append(result)
            return results
            
        start_time = time.time()
        
        # Create batch tasks
        batch_tasks = []
        task_mapping = {}
        
        for image_id, image_data, model, prompt, params in images:
            task_uuid = str(uuid.uuid4())
            task_mapping[task_uuid] = image_id
            
            # Build task based on model type
            task = {
                "taskType": "imageInference",
                "taskUUID": task_uuid,
                "model": model,
                "positivePrompt": prompt,
                "includeCost": True,
                "numberResults": 1,
            }
            
            # Different models have different requirements
            if model == "bytedance:4@1":
                # SeedEdit model - needs RGB input
                img = Image.open(io.BytesIO(image_data))
                if img.mode == "RGBA":
                    background = Image.new("RGB", img.size, (255, 255, 255))
                    background.paste(img, mask=img.split()[3])
                    output = io.BytesIO()
                    background.save(output, format="JPEG", quality=95)
                    output.seek(0)
                    image_data = output.getvalue()
                
                task["referenceImages"] = [self._encode_image(image_data)]
                task["outputType"] = ["dataURI", "URL"]
                # Remove unsupported parameters
                filtered_params = {
                    k: v for k, v in params.items()
                    if k not in ["steps", "strength", "width", "height"]
                }
            elif model.startswith("google:"):
                # Google models - image-to-image transformation
                task["inputImage"] = self._encode_image(image_data)
                task["outputType"] = ["dataURI"]
                # Google models may have different parameter requirements
                filtered_params = {
                    k: v for k, v in params.items()
                    if k not in ["referenceImages", "seed", "strength"]
                }
            elif model.startswith("civitai:") or model.startswith("runware:"):
                # Flux and other Civitai models
                # First, upload the image and get a URL (or use base64)
                # For now, we'll use seedImage with base64 data URI
                task["seedImage"] = self._encode_image(image_data)
                task["outputType"] = ["dataURI", "URL"]
                task["outputFormat"] = "JPEG"
                task["outputQuality"] = 85
                
                # Add model-specific parameters
                filtered_params = params
                # Add common parameters for Flux if not provided
                if "strength" not in filtered_params:
                    filtered_params["strength"] = 0.8
                if "steps" not in filtered_params:
                    filtered_params["steps"] = 28
                if "CFGScale" not in filtered_params:
                    filtered_params["CFGScale"] = 3.5
                if "scheduler" not in filtered_params:
                    filtered_params["scheduler"] = "FlowMatchEulerDiscreteScheduler"
                if "height" not in filtered_params:
                    filtered_params["height"] = 1024
                if "width" not in filtered_params:
                    filtered_params["width"] = 1024
            else:
                # Default handling for other models
                task["inputImage"] = self._encode_image(image_data)
                task["outputType"] = ["dataURI", "URL"]
                filtered_params = params
            
            # Add filtered parameters to task
            task.update(filtered_params)
            batch_tasks.append(task)
        
        try:
            # Make batch API request
            api_url = f"{self.http_url}/tasks"
            logger.info(f"Style generation API request to: {api_url}, tasks: {len(batch_tasks)}")
            
            # Log the first task for debugging (without the full image data)
            if batch_tasks:
                debug_task = batch_tasks[0].copy()
                if "seedImage" in debug_task:
                    debug_task["seedImage"] = f"<base64_image_length:{len(debug_task['seedImage'])}>"
                if "inputImage" in debug_task:
                    debug_task["inputImage"] = f"<base64_image_length:{len(debug_task['inputImage'])}>"
                if "referenceImages" in debug_task:
                    debug_task["referenceImages"] = f"<{len(debug_task['referenceImages'])} images>"
                logger.info(f"Sample task structure: {debug_task}")
            
            async with httpx.AsyncClient(timeout=self.batch_timeout) as client:
                response = await client.post(
                    api_url,
                    json=batch_tasks,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    }
                )
                response.raise_for_status()
                
            result_data = response.json()
            processing_time = time.time() - start_time
            
            # Track metrics
            runware_processing_time.labels(model="batch_style").observe(
                processing_time
            )
            runware_api_calls.labels(status="success", model="batch_style").inc()
            
            # Process results
            results = []
            total_cost = 0.0
            
            for task_result in result_data.get("data", []):
                task_uuid = task_result.get("taskUUID")
                image_id = task_mapping.get(task_uuid)
                
                if not image_id:
                    logger.error(f"Unknown task UUID in response: {task_uuid}")
                    continue
                
                # Check for errors
                if task_result.get("error"):
                    results.append(BatchResult(
                        task_id=image_id,
                        success=False,
                        error=task_result.get("error"),
                        processing_time=processing_time / len(images)
                    ))
                    continue
                
                # Extract image URL or data
                image_url = task_result.get("imageURL") or task_result.get("outputImageURL")
                if image_url:
                    # Download image
                    async with httpx.AsyncClient() as client:
                        img_response = await client.get(image_url)
                        image_bytes = img_response.content
                else:
                    # Try data URI
                    image_data_uri = task_result.get("imageDataURI")
                    if image_data_uri:
                        image_bytes = self._decode_data_uri(image_data_uri)
                    else:
                        results.append(BatchResult(
                            task_id=image_id,
                            success=False,
                            error="No image in response",
                            processing_time=processing_time / len(images)
                        ))
                        continue
                
                # Track cost
                cost = task_result.get("cost", 0.0)
                total_cost += cost
                
                results.append(BatchResult(
                    task_id=image_id,
                    success=True,
                    image_data=image_bytes,
                    cost=cost,
                    processing_time=processing_time / len(images),
                    metadata=task_result
                ))
            
            # Track total cost
            if total_cost > 0:
                runware_api_cost.labels(model="batch_style").inc(
                    int(total_cost * 100)
                )
                logger.info(f"Batch style generation cost: ${total_cost:.4f}")
            
            return results
            
        except httpx.HTTPStatusError as e:
            # Try to get error details from response
            error_detail = str(e)
            try:
                error_body = e.response.json()
                error_detail = f"API Error {e.response.status_code}: {error_body}"
                logger.error(f"Runware API error response: {error_body}")
            except:
                error_detail = f"API Error {e.response.status_code}: {e.response.text[:500]}"
            
            logger.error(f"Batch style generation failed: {error_detail}")
            return [
                BatchResult(
                    task_id=image_id,
                    success=False,
                    error=error_detail,
                    processing_time=time.time() - start_time
                )
                for image_id, _, _, _, _ in images
            ]
        except Exception as e:
            logger.error(f"Batch style generation failed: {e}")
            return [
                BatchResult(
                    task_id=image_id,
                    success=False,
                    error=str(e),
                    processing_time=time.time() - start_time
                )
                for image_id, _, _, _, _ in images
            ]
    
    async def process_two_phase_pipeline(
        self,
        images: List[Tuple[str, bytes]],
        style_model: str,
        style_prompt: str,
        style_params: Dict[str, Any] = None
    ) -> List[BatchResult]:
        """
        Process images through background removal then style generation
        
        Args:
            images: List of (image_id, image_bytes) tuples
            style_model: Model to use for style generation
            style_prompt: Prompt for style generation
            style_params: Additional style generation parameters
            
        Returns:
            List of BatchResult objects with styled images
        """
        logger.info(
            f"Starting two-phase pipeline for {len(images)} images",
            style_model=style_model
        )
        
        # Phase 1: Background removal
        bg_removal_results = await self.process_background_removal_batch(images)
        
        # Filter successful results for phase 2
        transparent_images = []
        failed_results = []
        
        for result in bg_removal_results:
            if result.success and result.image_data:
                transparent_images.append((
                    result.task_id,
                    result.image_data,
                    style_model,
                    style_prompt,
                    style_params or {}
                ))
            else:
                failed_results.append(result)
        
        if not transparent_images:
            # All failed in phase 1
            return bg_removal_results
        
        # Phase 2: Style generation on transparent images
        style_results = await self.process_style_generation_batch(transparent_images)
        
        # Combine results
        final_results = failed_results + style_results
        
        logger.info(
            f"Two-phase pipeline complete",
            total=len(images),
            successful=len([r for r in final_results if r.success]),
            failed=len([r for r in final_results if not r.success])
        )
        
        return final_results
    
    async def _process_single_background_removal(
        self,
        image_id: str,
        image_data: bytes,
        output_format: str
    ) -> BatchResult:
        """Fallback for single image background removal"""
        from app.services.runware_portrait_service import get_runware_service
        
        try:
            service = get_runware_service()
            result_bytes, metadata = await service.remove_background_http(image_data)
            
            return BatchResult(
                task_id=image_id,
                success=True,
                image_data=result_bytes,
                cost=metadata.get("cost", 0.0),
                processing_time=metadata.get("processing_time", 0.0),
                metadata=metadata
            )
        except Exception as e:
            return BatchResult(
                task_id=image_id,
                success=False,
                error=str(e)
            )
    
    async def _process_single_style_generation(
        self,
        image_id: str,
        image_data: bytes,
        model: str,
        prompt: str,
        params: Dict[str, Any]
    ) -> BatchResult:
        """Fallback for single image style generation"""
        from app.services.runware_integration import RunwareIntegration
        
        try:
            result = await RunwareIntegration.generate_style(
                image_data, model, prompt, **params
            )
            
            if result.success:
                return BatchResult(
                    task_id=image_id,
                    success=True,
                    image_data=result.image_data,
                    cost=result.cost or 0.0,
                    metadata=result.metadata
                )
            else:
                return BatchResult(
                    task_id=image_id,
                    success=False,
                    error=result.error
                )
        except Exception as e:
            return BatchResult(
                task_id=image_id,
                success=False,
                error=str(e)
            )


# Singleton instance
_batch_service: Optional[RunwareBatchService] = None


def get_runware_batch_service() -> RunwareBatchService:
    """Get or create RunwareBatchService instance"""
    global _batch_service
    if _batch_service is None:
        _batch_service = RunwareBatchService()
    return _batch_service