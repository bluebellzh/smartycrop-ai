"""
Style Generation Worker Task with Background Removal (Optimized)
"""
from celery import shared_task
from app.services.runware_integration import RunwareIntegration, RunwareResult
from app.services.runware_portrait_service import RunwarePortraitService
from app.services.user_style_storage import UserStyleStorageService
from app.models.database import StyleJob, JobStatus
from app.core.sync_database import SyncSessionLocal
from app.core.sync_redis import (
    JobStatusCache, 
    ModelParameterCache, 
    APIResponseCache,
    SyncCacheManager
)
from app.core.http_pool import http_pool
from app.core.circuit_breaker import get_circuit_breaker, CircuitOpenError
from sqlalchemy.orm import joinedload
from datetime import datetime
from PIL import Image
import io
import time
import logging
import uuid
import hashlib
from typing import Dict, Any, Optional, Tuple
from contextlib import contextmanager

logger = logging.getLogger(__name__)

# Set logging level based on environment
import os
if os.getenv("ENVIRONMENT", "development") == "production":
    logger.setLevel(logging.WARNING)  # Reduce verbosity in production
else:
    logger.setLevel(logging.INFO)

# Initialize cache managers
job_cache = JobStatusCache()
model_cache = ModelParameterCache()
api_cache = APIResponseCache()
general_cache = SyncCacheManager()


@contextmanager
def job_transaction(job_id: str):
    """Context manager for database transactions with automatic rollback"""
    session = SyncSessionLocal()
    try:
        job = (
            session.query(StyleJob)
            .options(
                joinedload(StyleJob.style),
                joinedload(StyleJob.template),
                joinedload(StyleJob.model),
            )
            .filter(StyleJob.id == uuid.UUID(job_id))
            .first()
        )
        if not job:
            raise ValueError(f"Job {job_id} not found")
        yield session, job
        session.commit()
    except Exception as e:
        session.rollback()
        raise
    finally:
        session.close()


def update_job_progress(job_id: str, step: str, progress: float, step_details: Optional[Dict] = None):
    """Update job progress in Redis cache for real-time updates"""
    status = {
        "status": "processing",
        "step": step,
        "progress": progress,
        "step_details": step_details or {},
        "updated_at": str(datetime.utcnow())
    }
    job_cache.update_status(job_id, status)


def get_cached_style_params(style_code: str, template_code: Optional[str]) -> Dict[str, Any]:
    """Get style parameters with caching"""
    # Try cache first
    cached = model_cache.get_style_params(style_code, template_code)
    if cached:
        return cached
    
    # Generate parameters
    params = generate_style_params(style_code, template_code)
    
    # Cache for future use
    model_cache.set_style_params(style_code, template_code, params)
    
    return params


def generate_style_params(style_code: str, template_code: Optional[str] = None) -> Dict[str, Any]:
    """Generate style-specific parameters (moved from adjust_params_for_style)"""
    # Base parameters
    params = {}
    
    # Style-specific adjustments
    # Note: bytedance:4@1 (SeedEdit v3.0) doesn't support 'steps' parameter
    # Using CFGScale instead of guidanceScale for this model
    # Using 5.5 for all styles as it works well with bytedance:4@1
    style_adjustments = {
        "one-line": {"CFGScale": 5.5, "strength": 0.7},
        "watercolor": {"CFGScale": 5.5, "strength": 0.8},
        "oil-painting": {"CFGScale": 5.5, "strength": 0.85},
        "pencil-sketch": {"CFGScale": 5.5, "strength": 0.75},
        "digital-art": {"CFGScale": 5.5, "strength": 0.8},
        "anime": {"CFGScale": 5.5, "strength": 0.9},
        "photorealistic": {"CFGScale": 5.5, "strength": 0.6},
        "abstract": {"CFGScale": 5.5, "strength": 0.95},
    }
    
    if style_code in style_adjustments:
        params.update(style_adjustments[style_code])
    
    # Template-specific adjustments for bytedance model
    if template_code:
        template_adjustments = {
            "minimal": {"CFGScale": 5.5},  # Keep same value for stability
            "detailed": {"CFGScale": 5.5},  # Keep same value for stability
            "balanced": {},  # Use default parameters
        }
        
        if template_code in template_adjustments:
            params.update(template_adjustments[template_code])
    
    return params


def process_image_optimized(image_data: bytes, target_format: str = "PNG") -> Tuple[bytes, Dict[str, Any]]:
    """Optimized image processing with minimal conversions"""
    start = time.time()
    
    # Check if conversion is needed
    img = Image.open(io.BytesIO(image_data))
    metadata = {
        "original_mode": img.mode,
        "original_size": img.size,
        "original_format": img.format
    }
    
    # Only convert if necessary
    if target_format == "PNG" and img.mode != "RGBA":
        img = img.convert("RGBA")
        output = io.BytesIO()
        img.save(output, format="PNG", optimize=True)
        output.seek(0)
        result = output.getvalue()
    elif target_format == "JPEG" and img.mode == "RGBA":
        # Convert RGBA to RGB for JPEG
        background = Image.new("RGB", img.size, (255, 255, 255))
        background.paste(img, mask=img.split()[3] if len(img.split()) > 3 else None)
        output = io.BytesIO()
        background.save(output, format="JPEG", quality=85, optimize=True)
        output.seek(0)
        result = output.getvalue()
    else:
        # No conversion needed
        result = image_data
    
    metadata["processing_time"] = time.time() - start
    return result, metadata


def generate_preview_optimized(image_data: bytes, max_size: int = 800) -> bytes:
    """Optimized preview generation with lazy evaluation"""
    try:
        img = Image.open(io.BytesIO(image_data))
        
        # Only resize if needed
        if img.width > max_size or img.height > max_size:
            ratio = min(max_size / img.width, max_size / img.height)
            new_size = (int(img.width * ratio), int(img.height * ratio))
            img.thumbnail(new_size, Image.Resampling.LANCZOS)
        
        # Convert to RGB for JPEG if needed
        if img.mode == "RGBA":
            background = Image.new("RGB", img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3] if len(img.split()) > 3 else None)
            img = background
        
        # Save optimized JPEG
        output = io.BytesIO()
        img.save(output, format="JPEG", quality=85, optimize=True)
        return output.getvalue()
        
    except Exception as e:
        logger.error(f"Error generating preview: {str(e)}")
        return image_data


@shared_task(bind=True, max_retries=3, soft_time_limit=120, time_limit=180, rate_limit='100/m')
def process_style_generation_with_bg_removal(self, job_id: str, image_data: bytes):
    """Optimized style generation with background removal using caching and connection pooling"""
    
    start_time = time.time()
    logger.info(f"Starting optimized style generation for job {job_id}")
    
    try:
        # Use transaction context manager
        with job_transaction(job_id) as (db, job):
            # Cache job metadata for quick access
            job_metadata = {
                "user_id": str(job.user_id),
                "style_code": job.style.code if job.style else None,
                "template_code": job.template.code if job.template else None,
                "model_id": job.model.model_id if job.model else None,
                "prompt": job.final_prompt
            }
            general_cache.set(f"job_meta:{job_id}", job_metadata, ttl=300)
            
            # Update initial status (single commit at end of transaction)
            job.status = JobStatus.PROCESSING
            job.started_at = datetime.utcnow()
            job.celery_task_id = self.request.id
            job.current_step = "prepare"
            job.step_progress = 0.0
            
            # Update processing steps
            steps = job.processing_steps or []
            if steps:
                steps[0]["status"] = "processing"
            job.processing_steps = steps
        
        # Update progress in Redis (non-blocking)
        update_job_progress(job_id, "prepare", 0.2)
        
        # Step 1: Background Removal with caching
        logger.info(f"Processing background removal for job {job_id}")
        
        # Check if we have cached background removal for this image
        image_hash = hashlib.md5(image_data).hexdigest()
        bg_cache_key = f"bg_removed:{image_hash}"
        cached_bg = general_cache.get(bg_cache_key)
        
        if cached_bg:
            logger.info(f"Using cached background removal for job {job_id}")
            bg_removed_data = bytes.fromhex(cached_bg["data"])
            bg_metadata = cached_bg["metadata"]
        else:
            try:
                # Perform background removal with circuit breaker
                bg_breaker = get_circuit_breaker(
                    "runware_bg_removal",
                    failure_threshold=3,
                    recovery_timeout=30
                )
                
                def bg_removal_call():
                    logger.info(f"Calling RunwarePortraitService for job {job_id}")
                    service = RunwarePortraitService()
                    result = service.remove_background_sync(image_data)
                    logger.info(f"Background removal returned for job {job_id}, result size: {len(result[0])} bytes")
                    return result
                
                try:
                    bg_removed_data, bg_metadata = bg_breaker.call(bg_removal_call)
                    # Only cache successful background removal
                    general_cache.set(bg_cache_key, {
                        "data": bg_removed_data.hex(),
                        "metadata": bg_metadata
                    }, ttl=3600)
                    logger.info(f"Background removed and cached successfully for job {job_id}")
                except CircuitOpenError:
                    logger.warning(f"Background removal circuit open for job {job_id}, using original image")
                    bg_removed_data = image_data
                    bg_metadata = {}
                    # Don't cache the original image as background-removed
            except Exception as e:
                logger.error(f"Background removal failed for job {job_id}: {str(e)}")
                logger.error(f"Exception details: {type(e).__name__}: {str(e)}")
                bg_removed_data = image_data
                bg_metadata = {}
                # Don't cache the failed result
        
        # Store background-removed image
        storage = UserStyleStorageService()
        bg_removed_key = storage.upload_intermediate_image_sync(
            user_id=job_metadata["user_id"],
            job_id=job_id,
            image_data=bg_removed_data,
            suffix="bg_removed"
        )
        
        # Update progress
        update_job_progress(job_id, "style", 0.4, {"bg_removed": True})
        
        # Step 2: Style Generation with API response caching
        logger.info(f"Applying style transformation for job {job_id}")
        
        # Get style parameters from cache
        style_params = get_cached_style_params(
            job_metadata["style_code"],
            job_metadata["template_code"]
        )
        
        # Get model configuration from cache or database
        model_config = model_cache.get_model_config(job_metadata["model_id"])
        if not model_config:
            with job_transaction(job_id) as (db, job):
                model_config = job.model.default_parameters or {}
                model_cache.set_model_config(job_metadata["model_id"], model_config)
        
        # Merge parameters
        final_params = {**model_config, **style_params}
        # Get job model_parameters from cache or database if needed
        job_model_params = general_cache.get(f"job_model_params:{job_id}")
        if not job_model_params:
            with job_transaction(job_id) as (db, job):
                if job.model_parameters:
                    job_model_params = job.model_parameters
                    general_cache.set(f"job_model_params:{job_id}", job_model_params, ttl=300)
        
        if job_model_params:
            final_params.update(job_model_params)
        
        # Handle parameters for Flux Kontext Pro model
        # bfl:3@1 is FLUX.1 Kontext [pro] which uses different parameter format
        if job_metadata["model_id"] == "bfl:3@1":
            # Remove unsupported parameters
            unsupported_params = ["CFGScale", "steps", "strength"]
            for param in unsupported_params:
                if param in final_params:
                    logger.info(f"Removing {param} parameter for Flux Kontext Pro model (job {job_id})")
                    del final_params[param]
            
            # Add required parameters for Flux Kontext Pro
            if "height" not in final_params:
                final_params["height"] = 1024
            if "width" not in final_params:
                final_params["width"] = 1024
            
            # Optionally add advanced features if needed
            # We can use guidanceEndStepPercentage for control similar to strength
            # Lower values = more like original, higher values = more stylized
            final_params["advancedFeatures"] = {
                "guidanceEndStepPercentage": 75  # Default value from the example
            }
        
        # Check API response cache
        cached_response = api_cache.get_cached_response(
            bg_removed_data,
            job_metadata["model_id"],
            job_metadata["prompt"],
            final_params
        )
        
        if cached_response:
            logger.info(f"Using cached API response for job {job_id}")
            result = RunwareResult(
                success=True,
                image_data=bytes.fromhex(cached_response["image_data"]),
                cost=cached_response.get("cost", 0),
                metadata=cached_response.get("metadata", {})
            )
        else:
            # Make API call with circuit breaker and connection pooling
            logger.info(f"Making API call for style generation for job {job_id}")
            
            style_breaker = get_circuit_breaker(
                "runware_style_generation",
                failure_threshold=3,
                recovery_timeout=30
            )
            
            def style_gen_call():
                return RunwareIntegration.generate_style_sync(
                    image_data=bg_removed_data,
                    model=job_metadata["model_id"],
                    prompt=job_metadata["prompt"],
                    **final_params
                )
            
            try:
                result = style_breaker.call(style_gen_call)
            except CircuitOpenError:
                logger.error(f"Style generation circuit open for job {job_id}")
                result = RunwareResult(
                    success=False,
                    error="Service temporarily unavailable (circuit open)"
                )
            
            # Cache successful response
            if result.success:
                api_cache.cache_response(
                    bg_removed_data,
                    job_metadata["model_id"],
                    job_metadata["prompt"],
                    final_params,
                    {
                        "image_data": result.image_data.hex(),
                        "cost": result.cost,
                        "metadata": result.metadata
                    }
                )
        
        if result.success:
            # Update progress
            update_job_progress(job_id, "finalize", 0.9, {"style_applied": True})
            
            # Step 3: Finalize with optimized image processing
            logger.info(f"Finalizing job {job_id}")
            
            # Store result images
            result_key = storage.upload_result_image_sync(
                user_id=job_metadata["user_id"],
                job_id=job_id,
                image_data=result.image_data,
                is_watermarked=False
            )
            
            # Generate optimized preview
            preview_data = generate_preview_optimized(result.image_data)
            preview_key = storage.upload_preview_image_sync(
                user_id=job_metadata["user_id"],
                job_id=job_id,
                image_data=preview_data
            )
            
            # Final database update (single transaction)
            with job_transaction(job_id) as (db, job):
                job.status = JobStatus.COMPLETED
                job.processed_file_key = result_key
                job.preview_file_key = preview_key
                job.background_removed_url = bg_removed_key
                job.completed_at = datetime.utcnow()
                job.processing_time_ms = int((time.time() - start_time) * 1000)
                job.api_response = result.metadata if result.metadata else {}
                job.api_cost = result.cost if result.cost else 0.0
                job.step_progress = 1.0
                job.error_message = None  # Clear any previous error messages
                
                if job.processing_steps:
                    for step in job.processing_steps:
                        step["status"] = "completed"
                        step["progress"] = 100
                job.current_step = "completed"
            
            # Update cache with completion
            job_cache.mark_completed(job_id, result_key)
            
            logger.info(
                f"Style generation completed for job {job_id} in "
                f"{int((time.time() - start_time) * 1000)}ms"
            )
            
        else:
            # Handle failure
            with job_transaction(job_id) as (db, job):
                job.status = JobStatus.FAILED
                job.error_message = result.error or "Generation failed"
                job.completed_at = datetime.utcnow()
            
            job_cache.mark_failed(job_id, result.error or "Generation failed")
            
            logger.error(f"Style generation failed for job {job_id}: {result.error}")
            
            # Retry with exponential backoff
            if self.request.retries < self.max_retries:
                raise self.retry(
                    exc=Exception(result.error),
                    countdown=60 * (2 ** self.request.retries)
                )
    
    except Exception as e:
        logger.error(f"Style generation error for job {job_id}: {str(e)}")
        
        # Update job status to failed
        try:
            with job_transaction(job_id) as (db, job):
                job.status = JobStatus.FAILED
                job.error_message = str(e)
                job.retry_count = (job.retry_count or 0) + 1
        except:
            pass
        
        job_cache.mark_failed(job_id, str(e))
        
        # Retry with exponential backoff
        if self.request.retries < self.max_retries:
            raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))

