"""
Style Generation Worker Task
"""
from celery import shared_task
from app.services.runware_integration import RunwareIntegration
from app.services.user_style_storage import UserStyleStorageService
from app.models.database import StyleJob, JobStatus, Style, StyleTemplate, AIModel
from app.core.database import AsyncSessionLocal
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from datetime import datetime
from PIL import Image
import io
import time
import logging
import asyncio
import uuid

logger = logging.getLogger(__name__)

@shared_task(bind=True, max_retries=3)
def process_style_generation_task(self, job_id: str, image_data: bytes):
    """Process style generation using Runware API"""
    
    start_time = time.time()
    
    try:
        # Run async function in sync context
        asyncio.run(process_style_generation_async(self, job_id, image_data, start_time))
        
    except Exception as e:
        logger.error(f"Style generation error for job {job_id}: {str(e)}")
        
        # Update job status to failed
        asyncio.run(update_job_failed(job_id, str(e)))
        
        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))

async def update_job_failed(job_id: str, error_message: str):
    """Update job status to failed"""
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(StyleJob).where(StyleJob.id == uuid.UUID(job_id))
        )
        job = result.scalar_one_or_none()
        if job:
            job.status = JobStatus.FAILED
            job.error_message = error_message
            job.retry_count = (job.retry_count or 0) + 1
            await db.commit()

async def process_style_generation_async(task, job_id: str, image_data: bytes, start_time: float):
    """Async processing of style generation"""
    
    async with AsyncSessionLocal() as db:
        # Get job with relationships
        result = await db.execute(
            select(StyleJob)
            .where(StyleJob.id == uuid.UUID(job_id))
            .options(
                selectinload(StyleJob.style),
                selectinload(StyleJob.template),
                selectinload(StyleJob.model)
            )
        )
        job = result.scalar_one_or_none()
        
        if not job:
            logger.error(f"Job {job_id} not found")
            return
        
        # Load related objects
        style = job.style
        template = job.template
        model = job.model
        
        # Update status
        job.status = JobStatus.PROCESSING
        job.started_at = datetime.utcnow()
        job.celery_task_id = task.request.id
        await db.commit()
        
        try:
            # Get model configuration
            final_params = model.default_parameters or {}
            if job.model_parameters:
                final_params.update(job.model_parameters)
            
            # Add style-specific parameter adjustments
            final_params = adjust_params_for_style(
                final_params, 
                style.code,
                template.code if template else None
            )
            
            logger.info(f"Processing job {job_id} with model {model.model_id} and params: {final_params}")
            
            # Call Runware API (using sync version in worker)
            result = RunwareIntegration.generate_style_sync(
                image_data=image_data,
                model=model.model_id,
                prompt=job.final_prompt,
                **final_params
            )
            
            if result.success:
                # Store result images
                result_key = await UserStyleStorageService.upload_result_image(
                    user_id=str(job.user_id),
                    job_id=str(job_id),
                    image_data=result.image_data,
                    is_watermarked=False  # Authenticated users don't get watermarks
                )
                
                # Generate preview (lower res)
                preview_data = generate_preview(result.image_data)
                preview_key = await UserStyleStorageService.upload_preview_image(
                    user_id=str(job.user_id),
                    job_id=str(job_id),
                    image_data=preview_data
                )
                
                # Update job
                job.status = JobStatus.COMPLETED
                job.processed_file_key = result_key
                job.preview_file_key = preview_key
                job.completed_at = datetime.utcnow()
                job.processing_time_ms = int((time.time() - start_time) * 1000)
                job.api_cost = result.cost
                job.api_response = result.metadata
                
                logger.info(f"Style generation completed for job {job_id}")
                
            else:
                job.status = JobStatus.FAILED
                job.error_message = result.error
                job.retry_count = (job.retry_count or 0) + 1
                
                logger.error(f"Style generation failed for job {job_id}: {result.error}")
                
                # Retry if under limit
                if job.retry_count < 3:
                    await db.commit()
                    raise Exception(result.error)  # This will trigger retry
            
            await db.commit()
            
        except Exception as e:
            logger.error(f"Error processing job {job_id}: {str(e)}")
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            job.retry_count = (job.retry_count or 0) + 1
            await db.commit()
            raise

def adjust_params_for_style(params: dict, style: str, template: str = None) -> dict:
    """Adjust model parameters based on style and template"""
    
    adjusted = params.copy()
    
    # Style-specific adjustments
    if style == "one-line":
        # Higher guidance for cleaner lines
        if "guidanceScale" in adjusted:
            adjusted["guidanceScale"] = max(adjusted.get("guidanceScale", 7), 8.0)
        if "CFGScale" in adjusted:
            adjusted["CFGScale"] = max(adjusted.get("CFGScale", 5), 7.0)
        # Ensure good quality
        adjusted["outputQuality"] = max(adjusted.get("outputQuality", 85), 90)
        
    elif style == "watercolor":
        # Softer transformation
        if "strength" in adjusted:
            adjusted["strength"] = min(adjusted.get("strength", 0.7), 0.6)
        # More steps for better blending
        if "steps" in adjusted:
            adjusted["steps"] = max(adjusted.get("steps", 30), 35)
        adjusted["outputQuality"] = max(adjusted.get("outputQuality", 85), 90)
            
    elif style == "oil-painting":
        # More steps for texture
        if "steps" in adjusted:
            adjusted["steps"] = max(adjusted.get("steps", 30), 45)
        # Higher quality for texture detail
        adjusted["outputQuality"] = max(adjusted.get("outputQuality", 85), 95)
        if "guidanceScale" in adjusted:
            adjusted["guidanceScale"] = max(adjusted.get("guidanceScale", 7), 7.5)
    
    # Template-specific adjustments
    if template == "minimal":
        if "steps" in adjusted:
            adjusted["steps"] = min(adjusted.get("steps", 30), 25)
    elif template == "detailed":
        if "steps" in adjusted:
            adjusted["steps"] = max(adjusted.get("steps", 30), 40)
        adjusted["outputQuality"] = max(adjusted.get("outputQuality", 85), 95)
    
    # Ensure output format is PNG for quality
    adjusted["outputFormat"] = "PNG"
    
    return adjusted

def generate_preview(image_data: bytes, max_size: int = 800) -> bytes:
    """Generate preview image"""
    try:
        # Open image
        img = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if necessary
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGB')
        
        # Resize maintaining aspect ratio
        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        
        # Save as JPEG with optimization
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=85, optimize=True)
        
        return output.getvalue()
    except Exception as e:
        logger.error(f"Error generating preview: {str(e)}")
        # Return original if preview generation fails
        return image_data