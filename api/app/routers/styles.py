"""
Styles API Router - Endpoints for style generation
"""
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form,
    BackgroundTasks,
)
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.auth import get_current_user
from app.core.database import get_db
from app.models.database import User, JobStatus
from app.services.style_service import StyleService
from app.services.user_style_storage import UserStyleStorageService
from typing import Optional, List
from pathlib import Path
from pydantic import BaseModel
import json
import uuid
from app.core.config import get_settings
import logging

settings = get_settings()

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/styles", tags=["styles"])


class StyleGenerationRequest(BaseModel):
    """Request model for style generation"""

    style_code: str
    template_code: Optional[str] = None
    model_code: str
    custom_prompt: str
    model_parameters: Optional[dict] = None


class StyleGenerationResponse(BaseModel):
    job_id: str
    status: str
    message: str
    estimated_time: int
    cost: int


@router.get("/available")
async def get_available_styles(db: AsyncSession = Depends(get_db)):
    """Get all available styles with templates"""

    try:
        styles = await StyleService.get_active_styles(db)

        return {
            "styles": [
                {
                    "id": str(style.id),
                    "code": style.code,
                    "name": style.name,
                    "description": style.description,
                    "gradient": style.gradient,
                    "icon": style.icon,
                    "generation_cost": style.generation_cost,
                    "hd_download_cost": style.hd_download_cost,
                    "templates": [
                        {
                            "id": str(template.id),
                            "code": template.code,
                            "name": template.name,
                            "description": template.description,
                            "preview_url": template.preview_image_url,
                            "thumbnail_url": template.thumbnail_image_url,
                            "default_model": template.default_model,
                            "default_prompt": template.default_prompt,
                        }
                        for template in style.templates
                        if template.is_active
                    ],
                }
                for style in styles
            ]
        }
    except Exception as e:
        logger.error(f"Error getting styles: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get styles")


@router.get("/models")
async def get_available_models(db: AsyncSession = Depends(get_db)):
    """Get all available AI models"""

    try:
        models = await StyleService.get_active_models(db)

        return {
            "models": [
                {
                    "id": str(model.id),
                    "code": model.code,
                    "model_id": model.model_id,
                    "name": model.name,
                    "provider": model.provider,
                    "supports_styles": model.supports_styles,
                    "is_premium": model.is_premium,
                    "default_parameters": model.default_parameters,
                }
                for model in models
            ]
        }
    except Exception as e:
        logger.error(f"Error getting models: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get models")


@router.post("/generate", response_model=StyleGenerationResponse)
async def generate_style(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    style_code: str = Form(...),
    template_code: Optional[str] = Form(None),
    model_code: str = Form("flux_dev"),  # Default to flux_dev
    custom_prompt: Optional[str] = Form(None),  # Made optional
    model_parameters: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Generate artistic style transformation

    Parameters:
    - file: Image file to transform
    - style_code: Style identifier (e.g., 'one-line', 'watercolor')
    - template_code: Optional template identifier (e.g., 'minimal', 'detailed')
    - model_code: AI model to use (default: 'flux_dev')
    - custom_prompt: Optional custom prompt (uses template default if not provided)
    - model_parameters: Optional JSON string of model-specific parameters
    """

    try:
        # Parse model parameters if provided
        params = {}
        if model_parameters:
            try:
                params = json.loads(model_parameters)
            except json.JSONDecodeError:
                raise HTTPException(400, "Invalid model_parameters JSON")

        # Validate style
        style = await StyleService.get_style_by_code(style_code, db)
        if not style:
            raise HTTPException(400, f"Invalid style: {style_code}")

        # Validate template if provided
        template = None
        if template_code:
            template = await StyleService.get_template_by_code(
                style.id, template_code, db
            )
            if not template:
                raise HTTPException(400, f"Invalid template: {template_code}")

        # Use custom prompt or fall back to template's default prompt
        final_prompt = custom_prompt
        if not final_prompt and template and template.default_prompt:
            final_prompt = template.default_prompt
        if not final_prompt:
            raise HTTPException(
                400, "No prompt provided and no default prompt available"
            )

        # Validate model
        model = await StyleService.get_model_by_code(model_code, db)
        if not model:
            raise HTTPException(400, f"Invalid model: {model_code}")

        # Check if model supports this style
        if model.supports_styles and style_code not in model.supports_styles:
            raise HTTPException(
                400, f"Model {model_code} doesn't support {style_code} style"
            )

        # Check user points (still 2 points even with background removal)
        if current_user.points_balance < style.generation_cost:
            raise HTTPException(
                402,
                f"Insufficient points. Need {style.generation_cost}, have {current_user.points_balance}",
            )

        # Read and validate image
        image_data = await file.read()
        if len(image_data) > 10 * 1024 * 1024:  # 10MB limit
            raise HTTPException(400, "Image too large (max 10MB)")

        # Create job
        job = await StyleService.create_style_job(
            user_id=current_user.id,
            style_id=style.id,
            template_id=template.id if template else None,
            model_id=model.id,
            custom_prompt=final_prompt,
            model_parameters=params,
            image_data=image_data,
            filename=file.filename,
            db=db,
        )

        # Import and queue the new task with background removal
        from worker.tasks.style_generation_with_bg_removal import (
            process_style_generation_with_bg_removal,
        )

        # Queue the task for background processing with background removal
        task = process_style_generation_with_bg_removal.delay(
            job_id=str(job.id), image_data=image_data
        )

        # Update job with celery task ID
        job.celery_task_id = task.id
        await db.commit()

        return StyleGenerationResponse(
            job_id=str(job.id),
            status="processing",
            message="Style generation started",
            estimated_time=30,
            cost=style.generation_cost,
        )

    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        logger.error(f"Error generating style: {str(e)}")
        raise HTTPException(500, f"Failed to generate style: {str(e)}")


@router.get("/status/{job_id}")
async def get_style_status(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get style generation job status"""

    try:
        job = await StyleService.get_job(job_id, str(current_user.id), db)

        if not job:
            raise HTTPException(404, "Job not found")

        return {
            "job_id": str(job.id),
            "status": job.status.value if hasattr(job.status, "value") else job.status,
            "style": job.style.code if job.style else None,
            "template": job.template.code if job.template else None,
            "model": job.model.code if job.model else None,
            "created_at": job.created_at.isoformat(),
            "completed_at": job.completed_at.isoformat() if job.completed_at else None,
            "result_url": f"/api/v1/storage/local/{job.processed_file_key}"
            if job.status == JobStatus.COMPLETED and job.processed_file_key
            else None,
            "original_url": f"/api/v1/storage/local/{job.original_file_key}"
            if job.original_file_key
            else None,
            "error": job.error_message,
            "processing_time_ms": job.processing_time_ms,
            "processing_steps": job.processing_steps,
            "current_step": job.current_step,
            "step_progress": job.step_progress,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job status: {str(e)}")
        raise HTTPException(500, "Failed to get job status")


@router.post("/download-hd/{job_id}")
async def download_hd_result(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Download HD version (costs additional points)"""

    try:
        job = await StyleService.get_job(job_id, str(current_user.id), db)

        if not job:
            raise HTTPException(404, "Job not found")

        if job.status != JobStatus.COMPLETED:
            raise HTTPException(400, "Job not completed")

        if job.hd_downloaded:
            # Already downloaded, return existing URL
            download_url = await UserStyleStorageService.get_download_url(
                job.processed_file_key, filename=f"style_{job.style.code}_{job.id}.png"
            )
            return {
                "download_url": download_url,
                "filename": f"style_{job.style.code}_{job.id}.png",
                "message": "HD version already purchased",
            }

        # Check points for HD download
        hd_cost = job.style.hd_download_cost
        if current_user.points_balance < hd_cost:
            raise HTTPException(
                402,
                f"Insufficient points for HD. Need {hd_cost}, have {current_user.points_balance}",
            )

        # Deduct points and mark as downloaded
        await StyleService.process_hd_download(
            str(job.id), str(current_user.id), hd_cost, db
        )

        # Generate download URL
        download_url = await UserStyleStorageService.get_download_url(
            job.processed_file_key, filename=f"style_{job.style.code}_{job.id}_hd.png"
        )

        return {
            "download_url": download_url,
            "filename": f"style_{job.style.code}_{job.id}_hd.png",
            "cost": hd_cost,
            "remaining_points": current_user.points_balance - hd_cost,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing HD download: {str(e)}")
        raise HTTPException(500, "Failed to process HD download")


@router.get("/history")
async def get_user_style_history(
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get user's style generation history"""

    try:
        jobs = await StyleService.get_user_jobs(str(current_user.id), db, limit, offset)
        total = await StyleService.count_user_jobs(str(current_user.id), db)

        return {
            "jobs": [
                {
                    "job_id": str(job.id),
                    "style": job.style.code if job.style else None,
                    "template": job.template.code if job.template else None,
                    "model": job.model.code if job.model else None,
                    "status": job.status.value
                    if hasattr(job.status, "value")
                    else job.status,
                    "created_at": job.created_at.isoformat(),
                    "preview_url": f"/api/v1/storage/preview/{job.preview_file_key}"
                    if job.preview_file_key
                    else None,
                    "hd_downloaded": job.hd_downloaded,
                }
                for job in jobs
            ],
            "total": total,
            "limit": limit,
            "offset": offset,
        }
    except Exception as e:
        logger.error(f"Error getting user history: {str(e)}")
        raise HTTPException(500, "Failed to get user history")


@router.get("/templates/{style_code}/{template_code}/{image_type}")
async def get_template_image(
    style_code: str, template_code: str, image_type: str = "preview"
):
    """
    Serve template preview images from local storage

    Args:
        style_code: Style identifier (e.g., 'one-line')
        template_code: Template identifier (e.g., 'minimal')
        image_type: 'preview' or 'thumbnail'
    """

    # Validate image type
    if image_type not in ["preview", "thumbnail"]:
        raise HTTPException(400, "Invalid image type")

    # Build file path
    static_dir = Path(
        settings.STATIC_DIR if hasattr(settings, "STATIC_DIR") else "/app/static"
    )
    file_path = (
        static_dir
        / "styles"
        / "templates"
        / style_code
        / template_code
        / f"{image_type}.jpg"
    )

    # Check if file exists
    if not file_path.exists():
        # Return a placeholder image or 404
        raise HTTPException(404, "Template image not found")

    # Return file
    return FileResponse(
        path=file_path,
        media_type="image/jpeg",
        headers={
            "Cache-Control": "public, max-age=86400",  # Cache for 1 day
            "Content-Disposition": f"inline; filename={style_code}_{template_code}_{image_type}.jpg",
        },
    )
