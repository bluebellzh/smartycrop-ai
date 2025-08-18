"""
Style Generation Worker Task with Background Removal
"""
from celery import shared_task
from app.services.runware_integration import RunwareIntegration
from app.services.runware_portrait_service import RunwarePortraitService
from app.services.user_style_storage import UserStyleStorageService
from app.models.database import StyleJob, JobStatus
from app.core.sync_database import SyncSessionLocal
from sqlalchemy.orm import joinedload
from datetime import datetime
from PIL import Image
import io
import time
import logging
import uuid

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def process_style_generation_with_bg_removal(self, job_id: str, image_data: bytes):
    """Process style generation with background removal using Runware API"""

    start_time = time.time()
    logger.info(f"Starting style generation with bg removal for job {job_id}")
    logger.info(f"Original image size: {len(image_data)} bytes")

    with SyncSessionLocal() as db:
        try:
            # Get job with relationships
            job = (
                db.query(StyleJob)
                .options(
                    joinedload(StyleJob.style),
                    joinedload(StyleJob.template),
                    joinedload(StyleJob.model),
                )
                .filter(StyleJob.id == uuid.UUID(job_id))
                .first()
            )

            if not job:
                logger.error(f"Job {job_id} not found")
                return

            # Load related objects
            style = job.style
            template = job.template
            model = job.model

            # Update status to processing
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
            db.commit()

            # Step 1: Remove background (40% of progress)
            logger.info(f"Removing background for job {job_id}")
            logger.info(f"Using model: {model.model_id if model else 'No model'}")
            logger.info(f"Final prompt: {job.final_prompt}")
            job.step_progress = 0.2
            db.commit()

            try:
                # Use RunwarePortraitService for background removal
                logger.info(f"Calling RunwarePortraitService for job {job_id}")
                service = RunwarePortraitService()
                bg_removed_data, metadata = service.remove_background_sync(image_data)
                logger.info(f"Background removed. New image size: {len(bg_removed_data)} bytes")
                logger.info(f"BG removal metadata: {metadata}")

                # Store background-removed image
                storage = UserStyleStorageService()
                bg_removed_key = storage.upload_intermediate_image_sync(
                    user_id=str(job.user_id),
                    job_id=str(job.id),
                    image_data=bg_removed_data,
                    suffix="bg_removed",
                )
                job.background_removed_url = bg_removed_key

                # Update progress
                job.step_progress = 0.4
                if steps:
                    steps[0]["status"] = "completed"
                    steps[0]["progress"] = 100
                    steps[1]["status"] = "processing"
                job.processing_steps = steps
                job.current_step = "style"
                db.commit()

                logger.info(f"Background removed for job {job_id}")

            except Exception as e:
                logger.error(f"Background removal failed for job {job_id}: {str(e)}")
                # Continue with original image if background removal fails
                bg_removed_data = image_data

            # Step 2: Apply style transformation (50% of progress)
            logger.info(f"Applying style for job {job_id}")
            logger.info(f"Style: {style.code if style else 'No style'}")
            logger.info(f"Template: {template.code if template else 'No template'}")
            job.step_progress = 0.6
            db.commit()

            # Get model configuration
            final_params = model.default_parameters or {}
            if job.model_parameters:
                final_params.update(job.model_parameters)

            # Add style-specific parameter adjustments
            final_params = adjust_params_for_style(
                final_params, style.code, template.code if template else None
            )

            # Call Runware API for style generation
            logger.info(f"Calling RunwareIntegration.generate_style_sync for job {job_id}")
            logger.info(f"Model ID: {model.model_id}")
            logger.info(f"Prompt: {job.final_prompt}")
            logger.info(f"Parameters: {final_params}")
            logger.info(f"Image data size for style gen: {len(bg_removed_data)} bytes")
            
            result = RunwareIntegration.generate_style_sync(
                image_data=bg_removed_data,
                model=model.model_id,
                prompt=job.final_prompt,
                **final_params,
            )
            
            logger.info(f"Style generation result: success={result.success}, error={result.error}")

            if result.success:
                # Update progress
                job.step_progress = 0.9
                if steps:
                    steps[1]["status"] = "completed"
                    steps[1]["progress"] = 100
                    steps[2]["status"] = "processing"
                job.processing_steps = steps
                job.current_step = "finalize"
                db.commit()

                # Step 3: Finalize and store results (10% of progress)
                logger.info(f"Finalizing job {job_id}")

                # Store result images
                result_key = storage.upload_result_image_sync(
                    user_id=str(job.user_id),
                    job_id=str(job.id),
                    image_data=result.image_data,
                    is_watermarked=False,
                )

                # Generate preview
                preview_data = generate_preview(result.image_data)
                preview_key = storage.upload_preview_image_sync(
                    user_id=str(job.user_id),
                    job_id=str(job.id),
                    image_data=preview_data,
                )

                # Update job as completed
                job.status = JobStatus.COMPLETED
                job.processed_file_key = result_key
                job.preview_file_key = preview_key
                job.completed_at = datetime.utcnow()
                job.processing_time_ms = int((time.time() - start_time) * 1000)
                job.api_response = result.metadata if result.metadata else {}
                job.api_cost = result.cost if result.cost else 0.0
                job.step_progress = 1.0

                if steps:
                    steps[2]["status"] = "completed"
                    steps[2]["progress"] = 100
                job.processing_steps = steps
                job.current_step = "completed"
                db.commit()

                logger.info(
                    "Style generation with background removal completed "
                    f"for job {job_id}"
                )

            else:
                # Handle failure
                job.status = JobStatus.FAILED
                job.error_message = result.error or "Generation failed"
                job.completed_at = datetime.utcnow()
                db.commit()

                logger.error(
                    f"Style generation failed for job {job_id}: {result.error}"
                )

                # Retry if retries available
                if self.request.retries < self.max_retries:
                    raise self.retry(
                        exc=Exception(result.error),
                        countdown=60 * (2**self.request.retries),
                    )

        except Exception as e:
            logger.error(f"Style generation error for job {job_id}: {str(e)}")

            # Update job status to failed
            job = db.query(StyleJob).filter(StyleJob.id == uuid.UUID(job_id)).first()
            if job:
                job.status = JobStatus.FAILED
                job.error_message = str(e)
                job.retry_count = (job.retry_count or 0) + 1
                db.commit()

            # Retry with exponential backoff
            if self.request.retries < self.max_retries:
                raise self.retry(exc=e, countdown=60 * (2**self.request.retries))


def generate_preview(image_data: bytes, max_size: int = 800) -> bytes:
    """Generate a preview image with reduced size"""
    try:
        # Open image
        img = Image.open(io.BytesIO(image_data))

        # Convert RGBA to RGB if needed for JPEG
        if img.mode == "RGBA":
            # Create a white background
            background = Image.new("RGB", img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3] if len(img.split()) > 3 else None)
            img = background

        # Calculate new size maintaining aspect ratio
        ratio = min(max_size / img.width, max_size / img.height)
        if ratio < 1:
            new_size = (int(img.width * ratio), int(img.height * ratio))
            img = img.resize(new_size, Image.Resampling.LANCZOS)

        # Save as JPEG with compression
        output = io.BytesIO()
        img.save(output, format="JPEG", quality=85, optimize=True)
        return output.getvalue()

    except Exception as e:
        logger.error(f"Error generating preview: {str(e)}")
        # Return original if preview generation fails
        return image_data


def adjust_params_for_style(
    params: dict, style_code: str, template_code: str = None
) -> dict:
    """Adjust generation parameters based on style and template"""
    adjusted = params.copy()

    # Style-specific adjustments
    style_adjustments = {
        "one-line": {"guidanceScale": 8.0, "strength": 0.7, "steps": 25},
        "watercolor": {"guidanceScale": 7.5, "strength": 0.8, "steps": 30},
        "oil-painting": {"guidanceScale": 9.0, "strength": 0.85, "steps": 35},
        "pencil-sketch": {"guidanceScale": 6.5, "strength": 0.75, "steps": 20},
        "digital-art": {"guidanceScale": 8.5, "strength": 0.8, "steps": 30},
        "anime": {"guidanceScale": 9.0, "strength": 0.9, "steps": 35},
        "photorealistic": {"guidanceScale": 7.0, "strength": 0.6, "steps": 40},
        "abstract": {"guidanceScale": 10.0, "strength": 0.95, "steps": 30},
    }

    if style_code in style_adjustments:
        adjusted.update(style_adjustments[style_code])

    # Template-specific adjustments (if any)
    if template_code:
        template_adjustments = {
            "minimal": {"steps": max(15, adjusted.get("steps", 20) - 5)},
            "detailed": {
                "steps": min(50, adjusted.get("steps", 30) + 10),
                "guidanceScale": min(12, adjusted.get("guidanceScale", 8) + 1),
            },
            "balanced": {
                # Use default parameters
            },
        }

        if template_code in template_adjustments:
            adjusted.update(template_adjustments[template_code])

    return adjusted
