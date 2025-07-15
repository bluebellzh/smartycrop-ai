"""
Background processing tasks for two-phase background replacement
"""
import os
import io
import json
from datetime import datetime
from typing import Dict, Any, Optional
import asyncio
import structlog
from PIL import Image
import numpy as np

from worker.celery_app import app
from celery import Task

logger = structlog.get_logger()


@app.task(bind=True, name="tasks.background.remove")
def process_background_removal(task: Task, job_id: str) -> Dict[str, Any]:
    """
    Process background removal job
    
    This task removes the background from an image and saves it with transparency
    """
    logger.info("Starting background removal", job_id=job_id)
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        result = loop.run_until_complete(_process_background_removal_async(task, job_id))
        return result
    finally:
        loop.close()


@app.task(bind=True, name="tasks.background.apply")
def process_background_apply(task: Task, job_id: str) -> Dict[str, Any]:
    """
    Apply background to a processed image
    
    This task applies a new background to an image that has already had its background removed
    """
    logger.info("Starting background apply", job_id=job_id)
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        result = loop.run_until_complete(_process_background_apply_async(task, job_id))
        return result
    finally:
        loop.close()


async def _process_background_removal_async(task: Task, job_id: str) -> Dict[str, Any]:
    """Async implementation of background removal"""
    from sqlalchemy.ext.asyncio import AsyncSession
    from sqlalchemy import select, update
    from app.models.database import ExtractionJob, JobStatusEnum
    from app.services.storage import StorageService
    
    start_time = datetime.utcnow()
    
    async with AsyncSession(engine) as session:
        try:
            # Get job details
            stmt = select(ExtractionJob).where(ExtractionJob.id == job_id)
            result = await session.execute(stmt)
            job = result.scalar_one_or_none()
            
            if not job:
                raise ValueError(f"Job {job_id} not found")
            
            # Update job status to processing
            job.status = JobStatusEnum.PROCESSING
            job.started_at = datetime.utcnow()
            job.celery_task_id = task.request.id
            await session.commit()
            
            # Initialize storage service
            storage_service = StorageService()
            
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
            
            # Process the image to remove background
            processed_image_data = await _remove_background(image_data, job.export_formats[0])
            
            # Store the result
            result_key = f"backgrounds/removed/{job.id}.png"
            await storage_service.upload_data(
                data=processed_image_data,
                key=result_key,
                content_type="image/png"
            )
            
            # Generate preview URL
            preview_url = await storage_service.generate_presigned_url(result_key)
            
            # Calculate processing time
            processing_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            # Update job with results
            stmt = update(ExtractionJob).where(
                ExtractionJob.id == job_id
            ).values(
                status=JobStatusEnum.COMPLETED,
                completed_at=datetime.utcnow(),
                processing_time_ms=processing_time,
                intermediate_result={
                    "storage_key": result_key,
                    "preview_url": preview_url,
                    "format": "png",
                    "has_transparency": True
                },
                progress=100.0
            )
            await session.execute(stmt)
            await session.commit()
            
            logger.info(
                "Background removal completed",
                job_id=job_id,
                processing_time_ms=processing_time
            )
            
            # Send webhook if configured
            if job.webhook_url:
                await _send_webhook(job.webhook_url, {
                    "job_id": str(job.id),
                    "status": "completed",
                    "intermediate_result_url": preview_url
                })
            
            return {
                "job_id": str(job.id),
                "status": "completed",
                "result_key": result_key
            }
            
        except Exception as e:
            logger.error(
                "Background removal failed",
                job_id=job_id,
                error=str(e),
                exc_info=True
            )
            
            # Update job status to failed
            stmt = update(ExtractionJob).where(
                ExtractionJob.id == job_id
            ).values(
                status=JobStatusEnum.FAILED,
                completed_at=datetime.utcnow(),
                error_message=str(e),
                processing_time_ms=int((datetime.utcnow() - start_time).total_seconds() * 1000)
            )
            await session.execute(stmt)
            await session.commit()
            
            raise


async def _process_background_apply_async(task: Task, job_id: str) -> Dict[str, Any]:
    """Async implementation of background application"""
    from sqlalchemy.ext.asyncio import AsyncSession
    from sqlalchemy import select, update
    from app.models.database import ExtractionJob, JobStatusEnum
    from app.services.storage import StorageService
    
    start_time = datetime.utcnow()
    
    async with AsyncSession(engine) as session:
        try:
            # Get job details
            stmt = select(ExtractionJob).where(ExtractionJob.id == job_id)
            result = await session.execute(stmt)
            job = result.scalar_one_or_none()
            
            if not job:
                raise ValueError(f"Job {job_id} not found")
            
            # Get parent job
            stmt = select(ExtractionJob).where(ExtractionJob.id == job.parent_job_id)
            result = await session.execute(stmt)
            parent_job = result.scalar_one_or_none()
            
            if not parent_job or not parent_job.intermediate_result:
                raise ValueError("Parent job or intermediate result not found")
            
            # Update job status to processing
            job.status = JobStatusEnum.PROCESSING
            job.started_at = datetime.utcnow()
            job.celery_task_id = task.request.id
            await session.commit()
            
            # Initialize storage service
            storage_service = StorageService()
            
            # Download the background-removed image
            intermediate_key = parent_job.intermediate_result.get("storage_key")
            if not intermediate_key:
                raise ValueError("No intermediate result key found")
            
            image_data = await storage_service.download_file(intermediate_key)
            
            # Apply the background
            processed_image_data = await _apply_background(
                image_data,
                job.background_config,
                job.export_formats[0]
            )
            
            # Store the result
            result_key = f"backgrounds/applied/{job.id}.{job.export_formats[0]}"
            await storage_service.upload_data(
                data=processed_image_data,
                key=result_key,
                content_type=f"image/{job.export_formats[0]}"
            )
            
            # Generate download URL
            download_url = await storage_service.generate_presigned_url(result_key)
            
            # Calculate processing time
            processing_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            # Update job with results
            stmt = update(ExtractionJob).where(
                ExtractionJob.id == job_id
            ).values(
                status=JobStatusEnum.COMPLETED,
                completed_at=datetime.utcnow(),
                processing_time_ms=processing_time,
                result_data={
                    "storage_key": result_key,
                    "download_url": download_url,
                    "format": job.export_formats[0],
                    "background_config": job.background_config
                },
                progress=100.0
            )
            await session.execute(stmt)
            await session.commit()
            
            logger.info(
                "Background apply completed",
                job_id=job_id,
                processing_time_ms=processing_time
            )
            
            # Send webhook if configured
            if job.webhook_url:
                await _send_webhook(job.webhook_url, {
                    "job_id": str(job.id),
                    "status": "completed",
                    "result_url": download_url
                })
            
            return {
                "job_id": str(job.id),
                "status": "completed",
                "result_key": result_key
            }
            
        except Exception as e:
            logger.error(
                "Background apply failed",
                job_id=job_id,
                error=str(e),
                exc_info=True
            )
            
            # Update job status to failed
            stmt = update(ExtractionJob).where(
                ExtractionJob.id == job_id
            ).values(
                status=JobStatusEnum.FAILED,
                completed_at=datetime.utcnow(),
                error_message=str(e),
                processing_time_ms=int((datetime.utcnow() - start_time).total_seconds() * 1000)
            )
            await session.execute(stmt)
            await session.commit()
            
            raise


async def _remove_background(image_data: bytes, output_format: str = "png") -> bytes:
    """
    Remove background from image using AI/ML service
    
    This is a placeholder implementation. In production, this would call
    a background removal service like remove.bg, Clipdrop, or a custom model.
    """
    # For now, we'll use a simple implementation that makes the background transparent
    # In production, this would use a proper ML model or service
    
    from rembg import remove
    
    # Remove background
    output = remove(image_data)
    
    # Convert to desired format
    img = Image.open(io.BytesIO(output))
    output_buffer = io.BytesIO()
    
    if output_format == "png":
        img.save(output_buffer, format="PNG", optimize=True)
    elif output_format == "webp":
        img.save(output_buffer, format="WEBP", quality=95, lossless=True)
    else:
        raise ValueError(f"Unsupported output format: {output_format}")
    
    return output_buffer.getvalue()


async def _apply_background(
    image_data: bytes,
    background_config: Dict[str, Any],
    output_format: str = "png"
) -> bytes:
    """Apply background to an image with transparency"""
    
    # Open the image with transparency
    img = Image.open(io.BytesIO(image_data))
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
    
    # Create background based on config
    bg_type = background_config.get("background_type")
    
    if bg_type == "color":
        # Solid color background
        color = background_config.get("color", "#FFFFFF")
        background = Image.new('RGBA', img.size, color)
        
    elif bg_type == "gradient":
        # Gradient background
        gradient_config = background_config.get("gradient", {})
        background = _create_gradient(
            img.size,
            gradient_config.get("start_color", "#FFFFFF"),
            gradient_config.get("end_color", "#000000"),
            gradient_config.get("direction", "vertical")
        )
        
    elif bg_type == "pattern":
        # Pattern background
        pattern_config = background_config.get("pattern", {})
        background = _create_pattern(
            img.size,
            pattern_config.get("pattern_type", "stripes"),
            pattern_config.get("primary_color", "#FFFFFF"),
            pattern_config.get("secondary_color", "#CCCCCC"),
            pattern_config.get("scale", 1.0)
        )
        
    elif bg_type == "image":
        # Image background
        if background_config.get("image_url"):
            # Download background image
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.get(background_config["image_url"])
                response.raise_for_status()
                bg_data = response.content
        elif background_config.get("image_key"):
            # Load from storage
            from app.services.storage import StorageService
            storage_service = StorageService()
            bg_data = await storage_service.download_file(background_config["image_key"])
        else:
            raise ValueError("No background image provided")
        
        background = Image.open(io.BytesIO(bg_data))
        background = background.resize(img.size, Image.Resampling.LANCZOS)
        
        # Apply blur if requested
        blur_radius = background_config.get("blur_radius", 0)
        if blur_radius > 0:
            from PIL import ImageFilter
            background = background.filter(ImageFilter.GaussianBlur(radius=blur_radius))
    
    else:
        raise ValueError(f"Unknown background type: {bg_type}")
    
    # Composite the images
    if background.mode != 'RGBA':
        background = background.convert('RGBA')
    
    result = Image.alpha_composite(background, img)
    
    # Save to desired format
    output_buffer = io.BytesIO()
    
    if output_format == "png":
        result.save(output_buffer, format="PNG", optimize=True)
    elif output_format == "jpeg":
        # Convert to RGB for JPEG
        result = result.convert('RGB')
        result.save(output_buffer, format="JPEG", quality=95, optimize=True)
    elif output_format == "webp":
        result.save(output_buffer, format="WEBP", quality=95)
    else:
        raise ValueError(f"Unsupported output format: {output_format}")
    
    return output_buffer.getvalue()


def _create_gradient(size: tuple, start_color: str, end_color: str, direction: str) -> Image:
    """Create a gradient background"""
    width, height = size
    gradient = Image.new('RGBA', size)
    
    # Convert hex colors to RGB
    start_rgb = tuple(int(start_color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
    end_rgb = tuple(int(end_color.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
    
    # Create numpy array for efficient pixel manipulation
    pixels = np.zeros((height, width, 4), dtype=np.uint8)
    
    if direction == "vertical":
        for y in range(height):
            ratio = y / height
            color = [
                int(start_rgb[i] * (1 - ratio) + end_rgb[i] * ratio)
                for i in range(3)
            ]
            pixels[y, :] = color + [255]
    
    elif direction == "horizontal":
        for x in range(width):
            ratio = x / width
            color = [
                int(start_rgb[i] * (1 - ratio) + end_rgb[i] * ratio)
                for i in range(3)
            ]
            pixels[:, x] = color + [255]
    
    elif direction == "diagonal":
        for y in range(height):
            for x in range(width):
                ratio = (x + y) / (width + height)
                color = [
                    int(start_rgb[i] * (1 - ratio) + end_rgb[i] * ratio)
                    for i in range(3)
                ]
                pixels[y, x] = color + [255]
    
    gradient = Image.fromarray(pixels, 'RGBA')
    return gradient


def _create_pattern(
    size: tuple,
    pattern_type: str,
    primary_color: str,
    secondary_color: str,
    scale: float
) -> Image:
    """Create a pattern background"""
    width, height = size
    pattern = Image.new('RGBA', size, primary_color)
    
    # Convert colors to RGB
    primary_rgb = primary_color
    secondary_rgb = secondary_color or primary_rgb
    
    if pattern_type == "stripes":
        # Create striped pattern
        from PIL import ImageDraw
        draw = ImageDraw.Draw(pattern)
        stripe_width = int(20 * scale)
        
        for x in range(0, width, stripe_width * 2):
            draw.rectangle([x, 0, x + stripe_width, height], fill=secondary_rgb)
    
    elif pattern_type == "dots":
        # Create dotted pattern
        from PIL import ImageDraw
        draw = ImageDraw.Draw(pattern)
        dot_size = int(10 * scale)
        spacing = int(30 * scale)
        
        for y in range(0, height, spacing):
            for x in range(0, width, spacing):
                draw.ellipse(
                    [x, y, x + dot_size, y + dot_size],
                    fill=secondary_rgb
                )
    
    elif pattern_type == "grid":
        # Create grid pattern
        from PIL import ImageDraw
        draw = ImageDraw.Draw(pattern)
        line_width = int(2 * scale)
        spacing = int(40 * scale)
        
        for x in range(0, width, spacing):
            draw.line([(x, 0), (x, height)], fill=secondary_rgb, width=line_width)
        
        for y in range(0, height, spacing):
            draw.line([(0, y), (width, y)], fill=secondary_rgb, width=line_width)
    
    return pattern


async def _send_webhook(url: str, data: Dict[str, Any]):
    """Send webhook notification"""
    import httpx
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                url,
                json=data,
                timeout=30.0
            )
            response.raise_for_status()
            
        logger.info("Webhook sent successfully", url=url)
        
    except Exception as e:
        logger.error(
            "Failed to send webhook",
            url=url,
            error=str(e)
        )


# Import database engine
from app.core.database import engine