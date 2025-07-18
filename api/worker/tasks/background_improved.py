"""
Enhanced Background Removal Task with Portrait-Specific Processing

This module provides improved background removal functionality with:
- Portrait-specific model selection (u2net_human_seg)
- Alpha matting for better edge quality
- Adaptive processing based on image content
- Better hair and fine detail preservation
"""

import io
import logging
from datetime import datetime
from typing import Dict, Any, Optional, Tuple
from uuid import UUID

from celery import Task
from PIL import Image
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_session
from app.models.database import ExtractionJob
from app.models.schemas import JobStatus
from app.services.storage import StorageService, get_storage_service
from worker.celery_app import celery_app

logger = logging.getLogger(__name__)


class BackgroundRemovalTask(Task):
    """Enhanced background removal task with portrait optimization"""

    def __init__(self):
        super().__init__()
        self._models_loaded = False
        self._portrait_model = None
        self._general_model = None

    def _load_models(self):
        """Lazy load AI models"""
        if not self._models_loaded:
            try:
                from rembg import new_session

                # Load both models for different use cases
                self._portrait_model = new_session("u2net_human_seg")
                self._general_model = new_session("u2net")
                self._models_loaded = True
                logger.info("Background removal models loaded successfully")
            except Exception as e:
                logger.error(f"Failed to load models: {e}")
                raise


async def _detect_portrait_image(image_data: bytes) -> bool:
    """
    Detect if the image contains a portrait/human subject

    Uses basic heuristics and optionally face detection to determine
    if the image should use portrait-specific processing
    """
    try:
        # Convert to PIL Image
        img = Image.open(io.BytesIO(image_data))

        # Check aspect ratio - portraits are often taller
        width, height = img.size
        aspect_ratio = height / width

        # Portrait images often have aspect ratios between 0.75 and 1.5
        is_portrait_ratio = 0.75 <= aspect_ratio <= 1.5

        # TODO: Add face detection for more accurate portrait detection
        # For now, we'll use aspect ratio as a simple heuristic

        return is_portrait_ratio
    except Exception as e:
        logger.warning(f"Failed to detect portrait: {e}")
        return False


async def _remove_background_enhanced(
    image_data: bytes,
    output_format: str = "png",
    is_portrait: bool = False,
    enable_alpha_matting: bool = True,
    edge_quality: str = "high",
) -> bytes:
    """
    Enhanced background removal with portrait-specific processing

    Args:
        image_data: Input image bytes
        output_format: Output format (png, webp)
        is_portrait: Whether to use portrait-specific model
        enable_alpha_matting: Enable alpha matting for better edges
        edge_quality: Edge quality level (low, medium, high, ultra)

    Returns:
        Processed image bytes with background removed
    """
    from rembg import remove

    # Configure alpha matting parameters based on quality
    alpha_matting_params = {
        "low": {"alpha_matting": False},
        "medium": {
            "alpha_matting": True,
            "alpha_matting_foreground_threshold": 240,
            "alpha_matting_background_threshold": 50,
            "alpha_matting_erode_size": 10,
        },
        "high": {
            "alpha_matting": True,
            "alpha_matting_foreground_threshold": 270,
            "alpha_matting_background_threshold": 0,
            "alpha_matting_erode_size": 5,
            "alpha_matting_base_size": 2000,
        },
        "ultra": {
            "alpha_matting": True,
            "alpha_matting_foreground_threshold": 270,
            "alpha_matting_background_threshold": 0,
            "alpha_matting_erode_size": 0,
            "alpha_matting_base_size": 4000,
        },
    }

    # Select model based on image type
    model_name = "u2net_human_seg" if is_portrait else "u2net"

    # Get alpha matting parameters
    params = alpha_matting_params.get(edge_quality, alpha_matting_params["high"])

    # If alpha matting is disabled, override params
    if not enable_alpha_matting:
        params = {"alpha_matting": False}

    logger.info(
        f"Processing with model: {model_name}, alpha_matting: {params.get('alpha_matting', False)}"
    )

    # Remove background with enhanced parameters
    output = remove(image_data, model=model_name, **params)

    # Post-process the image
    img = Image.open(io.BytesIO(output))

    # Ensure RGBA mode
    if img.mode != "RGBA":
        img = img.convert("RGBA")

    # Apply additional edge smoothing for portraits
    if is_portrait and enable_alpha_matting:
        img = _smooth_portrait_edges(img)

    # Save with optimal settings
    output_buffer = io.BytesIO()

    if output_format == "png":
        img.save(output_buffer, format="PNG", optimize=True)
    elif output_format == "webp":
        img.save(output_buffer, format="WEBP", quality=95, lossless=True)
    else:
        raise ValueError(f"Unsupported output format: {output_format}")

    return output_buffer.getvalue()


def _smooth_portrait_edges(img: Image.Image) -> Image.Image:
    """
    Apply additional edge smoothing for portrait images

    This helps with hair and fine details that may have rough edges
    """
    import numpy as np
    from PIL import ImageFilter

    # Convert to numpy array
    img_array = np.array(img)

    # Extract alpha channel
    if img_array.shape[2] == 4:
        alpha = img_array[:, :, 3]

        # Create a slightly blurred version of the alpha channel
        alpha_pil = Image.fromarray(alpha)
        alpha_smooth = alpha_pil.filter(ImageFilter.GaussianBlur(radius=1))

        # Blend original and smoothed alpha for edge areas only
        alpha_smooth_array = np.array(alpha_smooth)

        # Find edge pixels (alpha between 10 and 245)
        edge_mask = (alpha > 10) & (alpha < 245)

        # Apply smoothing only to edges
        alpha[edge_mask] = alpha_smooth_array[edge_mask]

        # Update the image with smoothed alpha
        img_array[:, :, 3] = alpha

        return Image.fromarray(img_array)

    return img


@celery_app.task(
    bind=True,
    name="worker.tasks.background.remove_background_enhanced",
    max_retries=3,
    soft_time_limit=300,
    time_limit=600,
)
async def remove_background_enhanced(
    self: BackgroundRemovalTask,
    job_id: str,
    quality_settings: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Enhanced background removal task with portrait detection and optimization

    Args:
        job_id: The extraction job ID
        quality_settings: Optional quality settings override
            - edge_quality: "low", "medium", "high", "ultra"
            - force_portrait: True/False to override auto-detection
            - enable_alpha_matting: True/False

    Returns:
        Task result with job status and result location
    """
    logger.info(f"Starting enhanced background removal for job {job_id}")
    start_time = datetime.utcnow()

    # Load models if not already loaded
    self._load_models()

    # Default quality settings
    settings = {
        "edge_quality": "high",
        "force_portrait": False,
        "enable_alpha_matting": True,
    }

    # Override with provided settings
    if quality_settings:
        settings.update(quality_settings)

    async for session in get_async_session():
        try:
            # Get the job
            stmt = select(ExtractionJob).where(ExtractionJob.id == UUID(job_id))
            result = await session.execute(stmt)
            job = result.scalar_one_or_none()

            if not job:
                raise ValueError(f"Job {job_id} not found")

            # Update job status
            job.status = JobStatus.PROCESSING.value
            job.started_at = datetime.utcnow()
            job.celery_task_id = self.request.id
            await session.commit()

            # Initialize storage service
            storage_service = get_storage_service()

            # Download the image
            if job.image_url:
                # Download from URL
                import httpx

                async with httpx.AsyncClient() as client:
                    response = await client.get(job.image_url)
                    response.raise_for_status()
                    image_data = response.content
            elif job.image_key:
                # Download from storage
                image_data = await storage_service.download_file(job.image_key)
            else:
                raise ValueError("No image source provided")

            # Detect if this is a portrait image
            is_portrait = settings["force_portrait"] or await _detect_portrait_image(
                image_data
            )

            logger.info(f"Image type detected - Portrait: {is_portrait}")

            # Process the image with enhanced background removal
            processed_image_data = await _remove_background_enhanced(
                image_data,
                output_format=job.export_formats[0] if job.export_formats else "png",
                is_portrait=is_portrait,
                enable_alpha_matting=settings["enable_alpha_matting"],
                edge_quality=settings["edge_quality"],
            )

            # Store the result
            result_key = f"backgrounds/removed/{job.id}.png"
            await storage_service.upload_data(
                data=processed_image_data, key=result_key, content_type="image/png"
            )

            # Generate preview URL
            preview_url = await storage_service.generate_presigned_url(result_key)

            # Calculate processing time
            processing_time = int(
                (datetime.utcnow() - start_time).total_seconds() * 1000
            )

            # Update job with results
            stmt = (
                update(ExtractionJob)
                .where(ExtractionJob.id == job_id)
                .values(
                    status=JobStatus.COMPLETED.value,
                    completed_at=datetime.utcnow(),
                    processing_time_ms=processing_time,
                    intermediate_result={
                        "storage_key": result_key,
                        "preview_url": preview_url,
                        "format": "png",
                        "has_transparency": True,
                        "processing_details": {
                            "model_used": "u2net_human_seg" if is_portrait else "u2net",
                            "alpha_matting": settings["enable_alpha_matting"],
                            "edge_quality": settings["edge_quality"],
                            "portrait_detected": is_portrait,
                        },
                    },
                    progress=100.0,
                )
            )
            await session.execute(stmt)
            await session.commit()

            logger.info(
                "Enhanced background removal completed",
                job_id=job_id,
                processing_time_ms=processing_time,
                portrait_mode=is_portrait,
            )

            # Send webhook if configured
            if job.webhook_url:
                await _send_webhook(
                    job.webhook_url,
                    {
                        "job_id": str(job.id),
                        "status": "completed",
                        "intermediate_result_url": preview_url,
                        "portrait_processed": is_portrait,
                    },
                )

            return {
                "job_id": str(job.id),
                "status": "completed",
                "result_key": result_key,
                "portrait_mode": is_portrait,
                "processing_time_ms": processing_time,
            }

        except Exception as e:
            logger.error(
                "Enhanced background removal failed",
                job_id=job_id,
                error=str(e),
                exc_info=True,
            )

            # Update job status to failed
            stmt = (
                update(ExtractionJob)
                .where(ExtractionJob.id == job_id)
                .values(
                    status=JobStatus.FAILED.value,
                    completed_at=datetime.utcnow(),
                    error_message=str(e),
                    processing_time_ms=int(
                        (datetime.utcnow() - start_time).total_seconds() * 1000
                    ),
                )
            )
            await session.execute(stmt)
            await session.commit()

            # Send failure webhook
            if job and job.webhook_url:
                await _send_webhook(
                    job.webhook_url,
                    {
                        "job_id": str(job.id),
                        "status": "failed",
                        "error": str(e),
                    },
                )

            raise


async def _send_webhook(webhook_url: str, data: Dict[str, Any]):
    """Send webhook notification"""
    try:
        import httpx

        async with httpx.AsyncClient() as client:
            await client.post(webhook_url, json=data, timeout=30.0)
    except Exception as e:
        logger.error(f"Failed to send webhook: {e}")
