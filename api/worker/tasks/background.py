"""
Background processing tasks for two-phase background replacement
"""
import os
import io
import json
from datetime import datetime
from typing import Dict, Any, Optional
import structlog
from PIL import Image
import numpy as np
import httpx
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from worker.celery_app import app
from celery import Task
from app.core.sync_database import get_sync_db, sync_engine
from app.models.database import ExtractionJob
from app.models.schemas import JobStatus, ProcessingStep
from app.services.storage import StorageService, get_storage_service

logger = structlog.get_logger()


class BackgroundTask(Task):
    """Base task class with synchronous database connection"""

    _db_engine = None

    @property
    def db_engine(self):
        """Get synchronous database engine"""
        if self._db_engine is None:
            self._db_engine = sync_engine
        return self._db_engine


@app.task(bind=True, base=BackgroundTask, name="tasks.background.remove")
def process_background_removal(task: BackgroundTask, job_id: str) -> Dict[str, Any]:
    """
    Process background removal job

    This task removes the background from an image and saves it with transparency
    """
    logger.info("Starting background removal", job_id=job_id)
    
    start_time = datetime.utcnow()
    
    # Use synchronous database session
    with next(get_sync_db()) as session:
        try:
            # Get job details
            job = session.query(ExtractionJob).filter(ExtractionJob.id == job_id).first()
            
            if not job:
                raise ValueError(f"Job {job_id} not found")
            
            # Update job status to processing
            job.status = JobStatus.PROCESSING.value
            job.started_at = datetime.utcnow()
            job.celery_task_id = task.request.id
            session.commit()
            
            # Initialize storage service (this remains async-capable but we'll use it synchronously)
            storage_service = get_storage_service()
            
            # Download the image
            if job.image_url:
                # Download from URL using synchronous httpx
                with httpx.Client() as client:
                    response = client.get(job.image_url)
                    response.raise_for_status()
                    image_data = response.content
            elif job.image_key:
                # Download from storage - we'll need to handle this synchronously
                image_data = _download_file_sync(storage_service, job.image_key)
            else:
                raise ValueError("No image source provided")
            
            # Process the image to remove background
            processed_image_data = _remove_background_sync(
                image_data, job.export_formats[0] if job.export_formats else "png"
            )
            
            # Store the result
            result_key = f"backgrounds/removed/{job.id}.png"
            _upload_data_sync(
                storage_service, 
                data=processed_image_data, 
                key=result_key, 
                content_type="image/png"
            )
            
            # Generate preview URL
            preview_url = _generate_presigned_url_sync(storage_service, result_key)
            
            # Calculate processing time
            processing_time = int(
                (datetime.utcnow() - start_time).total_seconds() * 1000
            )
            
            # Update job with results
            session.query(ExtractionJob).filter(ExtractionJob.id == job_id).update({
                "status": JobStatus.COMPLETED.value,
                "completed_at": datetime.utcnow(),
                "processing_time_ms": processing_time,
                "intermediate_result": {
                    "storage_key": result_key,
                    "preview_url": preview_url,
                    "format": "png",
                    "has_transparency": True,
                },
                "progress": 100.0,
            })
            session.commit()
            
            logger.info(
                "Background removal completed",
                job_id=job_id,
                processing_time_ms=processing_time,
            )
            
            # Send webhook if configured
            if job.webhook_url:
                _send_webhook_sync(
                    job.webhook_url,
                    {
                        "job_id": str(job.id),
                        "status": "completed",
                        "intermediate_result_url": preview_url,
                    },
                )
            
            return {
                "job_id": str(job.id),
                "status": "completed",
                "preview_url": preview_url,
                "processing_time_ms": processing_time,
            }
            
        except Exception as e:
            logger.error("Background removal failed", job_id=job_id, error=str(e))
            
            # Update job status to failed
            session.query(ExtractionJob).filter(ExtractionJob.id == job_id).update({
                "status": JobStatus.FAILED.value,
                "error_message": str(e),
                "completed_at": datetime.utcnow(),
            })
            session.commit()
            
            raise


@app.task(bind=True, base=BackgroundTask, name="tasks.background.apply")
def apply_new_background(task: BackgroundTask, job_id: str, background_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Apply new background to an image with removed background
    
    Args:
        job_id: The extraction job ID
        background_data: Background configuration (color, image, etc.)
    """
    logger.info("Starting background application", job_id=job_id, background_data=background_data)
    
    start_time = datetime.utcnow()
    
    # Use synchronous database session
    with next(get_sync_db()) as session:
        try:
            # Get job details
            job = session.query(ExtractionJob).filter(ExtractionJob.id == job_id).first()
            
            if not job:
                raise ValueError(f"Job {job_id} not found")
            
            # Check if background was removed
            if not job.intermediate_result or "storage_key" not in job.intermediate_result:
                raise ValueError("Background removal must be completed first")
            
            # Update job status
            job.processing_step = ProcessingStep.BACKGROUND_APPLICATION.value
            session.commit()
            
            # Initialize storage service
            storage_service = get_storage_service()
            
            # Download the image with removed background
            transparent_image_data = _download_file_sync(
                storage_service, job.intermediate_result["storage_key"]
            )
            
            # Apply new background
            final_image_data = _apply_background_sync(
                transparent_image_data, background_data
            )
            
            # Store the final result
            final_key = f"backgrounds/final/{job.id}.png"
            _upload_data_sync(
                storage_service,
                data=final_image_data,
                key=final_key,
                content_type="image/png"
            )
            
            # Generate final URL
            final_url = _generate_presigned_url_sync(storage_service, final_key)
            
            # Calculate processing time
            processing_time = int(
                (datetime.utcnow() - start_time).total_seconds() * 1000
            )
            
            # Update job with final results
            session.query(ExtractionJob).filter(ExtractionJob.id == job_id).update({
                "processing_step": ProcessingStep.COMPLETED.value,
                "completed_at": datetime.utcnow(),
                "processing_time_ms": job.processing_time_ms + processing_time,
                "result": {
                    "storage_key": final_key,
                    "final_url": final_url,
                    "format": "png",
                    "background_applied": background_data,
                },
            })
            session.commit()
            
            logger.info(
                "Background application completed",
                job_id=job_id,
                processing_time_ms=processing_time,
            )
            
            return {
                "job_id": str(job.id),
                "status": "completed",
                "final_url": final_url,
                "processing_time_ms": processing_time,
            }
            
        except Exception as e:
            logger.error("Background application failed", job_id=job_id, error=str(e))
            
            # Update job status to failed
            session.query(ExtractionJob).filter(ExtractionJob.id == job_id).update({
                "status": JobStatus.FAILED.value,
                "error_message": str(e),
                "completed_at": datetime.utcnow(),
            })
            session.commit()
            
            raise


def _remove_background_sync(image_data: bytes, output_format: str = "png") -> bytes:
    """Remove background from image synchronously using AI models"""
    try:
        # Import necessary modules
        from app.core.ai_models import get_ai_model_manager
        from app.core.config import get_settings
        
        settings = get_settings()
        
        # Convert image data to PIL Image for analysis
        img = Image.open(io.BytesIO(image_data))
        
        # Determine if this looks like a portrait/human image
        # Simple heuristic: check aspect ratio and size
        width, height = img.size
        aspect_ratio = height / width
        is_portrait_like = aspect_ratio > 1.2 and min(width, height) > 200
        
        # Use Runware for portrait mode if enabled
        if is_portrait_like and settings.enable_runware_portrait:
            try:
                logger.info("Using Runware Bria RMBG 2.0 for portrait background removal")
                from app.services.runware_portrait_service import get_runware_service
                import asyncio
                
                # Run async function in sync context
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    runware_service = get_runware_service()
                    output_data = loop.run_until_complete(
                        runware_service.remove_background(image_data)
                    )
                finally:
                    loop.close()
                    
                logger.info("Successfully removed background with Runware")
                
            except Exception as runware_error:
                logger.error(f"Runware failed, falling back to u2netp: {runware_error}")
                # Fall through to existing models
                
        # Use AI model manager if available and enabled
        if settings.enable_ai_models and not (is_portrait_like and settings.enable_runware_portrait):
            try:
                # Get AI model manager instance
                ai_manager = get_ai_model_manager()
                
                # Initialize if not already done
                if not ai_manager.is_available():
                    ai_manager.initialize_sync()
                
                # Select appropriate model
                model_type = "portrait" if is_portrait_like else "general"
                
                logger.info(
                    "Using AI model for background removal",
                    model_type=model_type,
                    image_size=f"{width}x{height}",
                    aspect_ratio=aspect_ratio
                )
                
                # Remove background using appropriate AI model
                output_data = ai_manager.remove_background_sync(image_data, model_type)
                
            except Exception as ai_error:
                logger.warning(
                    "AI model failed, falling back to basic removal",
                    error=str(ai_error)
                )
                # Fallback to basic rembg
                from rembg import remove
                output_data = remove(image_data)
        else:
            # Use basic rembg if AI models disabled
            from rembg import remove
            output_data = remove(image_data)
        
        # Convert to PIL Image for format conversion if needed
        img = Image.open(io.BytesIO(output_data))
        
        # Ensure RGBA mode for transparency
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        
        # Save to bytes
        output_buffer = io.BytesIO()
        img.save(output_buffer, format=output_format.upper())
        output_buffer.seek(0)
        
        return output_buffer.read()
        
    except Exception as e:
        logger.error("Failed to remove background", error=str(e))
        raise


def _apply_background_sync(transparent_image_data: bytes, background_data: Dict[str, Any]) -> bytes:
    """Apply new background to transparent image synchronously"""
    try:
        # Open the transparent image
        img = Image.open(io.BytesIO(transparent_image_data))
        
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        
        # Create background based on type
        if background_data.get("type") == "color":
            # Create solid color background
            color = background_data.get("color", "#FFFFFF")
            if color.startswith("#"):
                # Convert hex to RGB
                color = tuple(int(color[i:i+2], 16) for i in (1, 3, 5))
            background = Image.new("RGBA", img.size, color + (255,))
        
        elif background_data.get("type") == "image":
            # Load background image
            bg_url = background_data.get("url")
            if bg_url:
                with httpx.Client() as client:
                    response = client.get(bg_url)
                    response.raise_for_status()
                    background = Image.open(io.BytesIO(response.content))
                    background = background.resize(img.size, Image.Resampling.LANCZOS)
                    if background.mode != "RGBA":
                        background = background.convert("RGBA")
            else:
                # Default white background
                background = Image.new("RGBA", img.size, (255, 255, 255, 255))
        
        else:
            # Default white background
            background = Image.new("RGBA", img.size, (255, 255, 255, 255))
        
        # Composite the images
        final_img = Image.alpha_composite(background, img)
        
        # Save to bytes
        output_buffer = io.BytesIO()
        final_img.save(output_buffer, format="PNG")
        output_buffer.seek(0)
        
        return output_buffer.read()
        
    except Exception as e:
        logger.error("Failed to apply background", error=str(e))
        raise


def _download_file_sync(storage_service: StorageService, key: str) -> bytes:
    """Download file from storage synchronously"""
    import asyncio
    
    # Create a new event loop for this sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(storage_service.download_file(key))
    finally:
        loop.close()


def _upload_data_sync(storage_service: StorageService, data: bytes, key: str, content_type: str):
    """Upload data to storage synchronously"""
    import asyncio
    
    # Create a new event loop for this sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(storage_service.upload_data(data, key, content_type))
    finally:
        loop.close()


def _generate_presigned_url_sync(storage_service: StorageService, key: str) -> str:
    """Generate presigned URL synchronously"""
    import asyncio
    
    # Create a new event loop for this sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(storage_service.generate_presigned_url(key))
    finally:
        loop.close()


def _send_webhook_sync(webhook_url: str, data: Dict[str, Any]):
    """Send webhook notification synchronously"""
    try:
        with httpx.Client() as client:
            response = client.post(
                webhook_url,
                json=data,
                timeout=30.0,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            logger.info("Webhook sent successfully", url=webhook_url)
    except Exception as e:
        logger.error("Failed to send webhook", url=webhook_url, error=str(e))
        # Don't raise - webhook failures shouldn't fail the job