"""
Icon extraction endpoints
"""
from fastapi import (
    APIRouter,
    HTTPException,
    Depends,
    UploadFile,
    File,
    BackgroundTasks,
    Form,
    Request,
    Response,
)
from fastapi.responses import StreamingResponse
from typing import Optional
import structlog
import json

from app.models.schemas import (
    ExtractionRequest,
    JobResponse,
    JobStatusResponse,
    ExtractionResult,
    ErrorResponse,
    JobStatus,
    BackgroundRemovalRequest,
    BackgroundRemovalResponse,
    BackgroundApplyRequest,
    BackgroundApplyResponse,
    ProcessingStep,
    GridSpecification,
    CustomGridLines,
)
from app.models.database import (
    ProcessingStep as ProcessingStepEnum,
    JobStatus as JobStatusDB,
)
from app.core.auth import get_current_api_key, get_current_user
from app.core.auth_optional import (
    get_optional_api_key,
    get_api_key_id_or_anonymous,
    get_optional_current_user,
)
from app.core.dependencies import get_db, get_redis
from app.services.extraction import ExtractionService
from app.services.storage import StorageService, get_storage_service
from app.services.anonymous_tracking import AnonymousUserTracker
from app.core.config import get_settings
from app.core.exceptions import (
    JobNotFoundError,
    InvalidImageError,
    ProcessingError,
    StorageError,
)

logger = structlog.get_logger()
router = APIRouter(prefix="/extractions")


@router.post("/", response_model=JobResponse)
async def create_extraction(
    request: Request,
    response: Response,
    file: UploadFile = File(...),
    grid_rows: Optional[int] = Form(None),
    grid_cols: Optional[int] = Form(None),
    custom_grid_lines: Optional[str] = Form(None),
    mode: Optional[str] = Form("icon"),
    export_formats: str = Form("png"),
    webhook_url: Optional[str] = Form(None),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    api_key=Depends(get_optional_api_key),
    api_key_id: Optional[str] = Depends(get_api_key_id_or_anonymous),
    current_user=Depends(get_optional_current_user),
    db=Depends(get_db),
    redis=Depends(get_redis),
    extraction_service: ExtractionService = Depends(),
    storage_service: StorageService = Depends(get_storage_service),
):
    """
    Submit a new extraction job with direct file upload

    This endpoint accepts multipart form data with an image file and optional parameters.
    The extraction is processed asynchronously, and you can poll the status endpoint
    or provide a webhook URL for completion notification.

    Modes:
    - icon: Extract icons from grid layouts
    - portrait: Remove background from portraits (internally mapped to portrait_removal)
    - object: Segment objects from images
    """
    try:
        settings = get_settings()
        is_authenticated = bool(current_user)
        will_watermark = False
        anon_id = None

        # Check authentication status and handle anonymous users
        if not is_authenticated:
            # Initialize anonymous tracker
            anonymous_tracker = AnonymousUserTracker(redis)
            anon_id = await anonymous_tracker.get_user_identifier(request, response)

            # Check anonymous usage limit
            can_use, usage_count = await anonymous_tracker.check_usage_limit(anon_id)

            if not can_use:
                raise HTTPException(
                    status_code=429,
                    detail={
                        "error": "Free trial limit reached",
                        "message": f"You've used all {settings.anonymous_free_limit} free watermarked extractions. Sign up for {settings.signup_bonus_credits} free credits!",
                        "usage": usage_count,
                        "limit": settings.anonymous_free_limit,
                        "signup_bonus": settings.signup_bonus_credits,
                    },
                )

            will_watermark = True
            logger.info(
                "Anonymous extraction request",
                anon_id=anon_id,
                usage_count=usage_count,
                will_watermark=will_watermark,
            )
        else:
            # Check authenticated user points
            if current_user.points_balance < 1:
                raise HTTPException(
                    status_code=402,
                    detail="Insufficient points. Please purchase more points to continue.",
                )

        # Log incoming request details
        logger.info(
            "Extraction request received",
            has_user=is_authenticated,
            user_id=str(current_user.id) if current_user else None,
            anon_id=anon_id,
            points_balance=current_user.points_balance if current_user else None,
            will_watermark=will_watermark,
            file_type=file.content_type if file else None,
            file_size=file.size if file else None,
            mode=mode,
            api_key_id=api_key_id,
        )
        # Validate file
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")

        if file.size > 50 * 1024 * 1024:  # 50MB
            raise HTTPException(status_code=400, detail="File size exceeds 50MB limit")

        # Upload to storage
        # Use anonymous prefix if no API key
        upload_prefix = f"uploads/{api_key_id}" if api_key_id else "uploads/anonymous"
        file_key = await storage_service.upload_file(
            file=file, prefix=upload_prefix, content_type=file.content_type
        )

        # Parse grid configuration - prioritize custom grid lines when available
        grid_spec = None
        if custom_grid_lines:
            try:
                lines_data = json.loads(custom_grid_lines)
                grid_spec = {"custom_lines": lines_data}
                # Also include grid dimensions if provided for reference
                if grid_rows and grid_cols:
                    grid_spec.update({"rows": grid_rows, "cols": grid_cols})
            except json.JSONDecodeError:
                raise HTTPException(
                    status_code=400, detail="Invalid custom grid lines format"
                )
        elif grid_rows and grid_cols:
            grid_spec = {"rows": grid_rows, "cols": grid_cols}

        # Create extraction job with watermark flag
        job = await extraction_service.create_job(
            db=db,
            api_key_id=api_key_id,
            user_id=str(current_user.id) if current_user else None,
            image_url=None,
            image_key=file_key,
            grid_spec=grid_spec,
            export_formats=[fmt.strip() for fmt in export_formats.split(",")]
            if export_formats
            else ["png"],
            webhook_url=webhook_url,
            metadata={
                "mode": mode,
                "is_anonymous": not is_authenticated,
                "will_watermark": will_watermark,
                "anon_id": anon_id,
            },
            processing_step=ProcessingStepEnum.SINGLE,
            background_config=None,  # Background config handled separately in two-phase process
            is_watermarked=will_watermark,
        )

        # Increment usage for anonymous users after job creation
        if not is_authenticated and anon_id:
            await anonymous_tracker.increment_usage(anon_id)
            remaining = await anonymous_tracker.get_remaining_uses(anon_id)
            logger.info(
                "Anonymous usage incremented", anon_id=anon_id, remaining_uses=remaining
            )

        # Queue for processing
        background_tasks.add_task(extraction_service.queue_job, job_id=str(job.id))

        logger.info(
            "Extraction job created",
            job_id=str(job.id),
            api_key_id=api_key_id,
            user_id=str(current_user.id) if current_user else None,
            anon_id=anon_id,
            will_deduct_points=is_authenticated,
            will_watermark=will_watermark,
        )

        return JobResponse(
            job_id=str(job.id),
            status=JobStatus(job.status.value),
            created_at=job.created_at,
            updated_at=job.created_at,  # TODO: Add updated_at column to database
            estimated_completion=extraction_service.estimate_completion_time(job),
        )

    except InvalidImageError as e:
        logger.error("InvalidImageError in extraction", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException as e:
        # Re-raise HTTP exceptions as-is
        logger.error(
            "HTTPException in extraction", status_code=e.status_code, detail=e.detail
        )
        raise
    except Exception as e:
        logger.error(
            "Failed to create extraction job",
            error=str(e),
            exc_info=True,
            error_type=type(e).__name__,
        )
        # Return more detailed error in development
        import os

        if os.getenv("DEBUG", "false").lower() == "true":
            raise HTTPException(
                status_code=500, detail=f"Failed to create extraction job: {str(e)}"
            )
        else:
            raise HTTPException(
                status_code=500, detail="Failed to create extraction job"
            )


@router.post("/upload-legacy", response_model=JobResponse, deprecated=True)
async def create_extraction_upload_legacy(
    file: UploadFile = File(...),
    grid_rows: Optional[int] = None,
    grid_cols: Optional[int] = None,
    custom_grid_lines: Optional[str] = None,
    export_formats: str = "png",
    webhook_url: Optional[str] = None,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    api_key=Depends(get_optional_api_key),
    api_key_id: Optional[str] = Depends(get_api_key_id_or_anonymous),
    db=Depends(get_db),
    extraction_service: ExtractionService = Depends(),
    storage_service: StorageService = Depends(get_storage_service),
):
    """
    Submit extraction job with direct file upload

    Upload an image file directly instead of providing a URL.
    Supports PNG, JPEG, GIF, and WebP formats up to 50MB.
    """
    try:
        # Validate file
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")

        if file.size > 50 * 1024 * 1024:  # 50MB
            raise HTTPException(status_code=400, detail="File size exceeds 50MB limit")

        # Upload to storage
        file_key = await storage_service.upload_file(
            file=file, prefix=f"uploads/{api_key_id if api_key_id else 'anonymous'}"
        )

        # Parse export formats
        formats = [f.strip() for f in export_formats.split(",")]

        # Parse custom grid lines if provided
        grid_spec = None
        if grid_rows or grid_cols:
            grid_spec = {"rows": grid_rows, "cols": grid_cols}

            # Add custom grid lines if provided
            if custom_grid_lines:
                try:
                    import json

                    custom_lines_data = json.loads(custom_grid_lines)
                    grid_spec["custom_lines"] = custom_lines_data
                except json.JSONDecodeError:
                    logger.warning(
                        "Failed to parse custom grid lines",
                        custom_grid_lines=custom_grid_lines,
                    )

        # Create job
        job = await extraction_service.create_job(
            db=db,
            api_key_id=api_key_id,
            image_key=file_key,
            grid_spec=grid_spec,
            export_formats=formats,
            webhook_url=webhook_url,
        )

        # Queue for processing
        background_tasks.add_task(extraction_service.queue_job, job_id=str(job.id))

        return JobResponse(
            job_id=str(job.id),
            status=JobStatus(job.status.value),
            created_at=job.created_at,
            updated_at=job.created_at,  # TODO: Add updated_at column to database
            estimated_completion=extraction_service.estimate_completion_time(job),
        )

    except StorageError as e:
        raise HTTPException(status_code=500, detail="Failed to upload file")
    except Exception as e:
        logger.error("Failed to create extraction job from upload", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to process upload")


@router.get("/{job_id}", response_model=JobStatusResponse)
async def get_job_status(
    job_id: str,
    api_key=Depends(get_optional_api_key),
    api_key_id: Optional[str] = Depends(get_api_key_id_or_anonymous),
    db=Depends(get_db),
    extraction_service: ExtractionService = Depends(),
):
    """
    Get extraction job status

    Poll this endpoint to check the status of your extraction job.
    Once completed, the result_url will contain a link to the full results.
    """
    try:
        job = await extraction_service.get_job(db, job_id, api_key_id)

        result_url = None
        intermediate_result_url = None

        if job.status == JobStatusDB.COMPLETED:
            # Use the API base URL from settings or default to the request's base URL
            settings = get_settings()
            base_url = settings.api_base_url or "http://localhost:8000"
            result_url = f"{base_url}/api/v1/extractions/{job_id}/results"

            # Check if this is a background removal job with intermediate result
            if (
                job.processing_step == ProcessingStepEnum.REMOVE
                and job.intermediate_result
            ):
                intermediate_result_url = job.intermediate_result.get("preview_url")

        return JobStatusResponse(
            job_id=str(job.id),
            status=JobStatus(job.status.value),
            progress=job.progress,
            created_at=job.created_at,
            updated_at=job.created_at,  # TODO: Add updated_at column to database
            estimated_completion=extraction_service.estimate_completion_time(job),
            result_url=result_url,
            error=job.error_message,
            intermediate_result_url=intermediate_result_url,
        )

    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Job not found")


@router.get("/{job_id}/results", response_model=ExtractionResult)
async def get_job_results(
    job_id: str,
    api_key=Depends(get_optional_api_key),
    api_key_id: Optional[str] = Depends(get_api_key_id_or_anonymous),
    db=Depends(get_db),
    extraction_service: ExtractionService = Depends(),
    storage_service: StorageService = Depends(get_storage_service),
):
    """
    Get extraction job results

    Returns detailed results including extracted icons, grid information,
    and download URLs for different export formats.
    """
    try:
        job = await extraction_service.get_job(db, job_id, api_key_id)

        if job.status != JobStatusDB.COMPLETED:
            raise HTTPException(
                status_code=400,
                detail=f"Job is not completed. Current status: {job.status}",
            )

        # Get result data with presigned URLs
        result = await extraction_service.get_job_results(job, storage_service)

        return result

    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Job not found")


@router.delete("/{job_id}")
async def cancel_job(
    job_id: str,
    api_key=Depends(get_optional_api_key),
    api_key_id: Optional[str] = Depends(get_api_key_id_or_anonymous),
    db=Depends(get_db),
    extraction_service: ExtractionService = Depends(),
):
    """
    Cancel an extraction job

    Cancel a pending or processing job. Completed jobs cannot be cancelled.
    """
    try:
        await extraction_service.cancel_job(db, job_id, api_key_id)
        return {"message": "Job cancelled successfully"}

    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Job not found")
    except ProcessingError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{job_id}/download/{format}")
async def download_results(
    job_id: str,
    format: str,
    api_key=Depends(get_optional_api_key),
    api_key_id: Optional[str] = Depends(get_api_key_id_or_anonymous),
    db=Depends(get_db),
    extraction_service: ExtractionService = Depends(),
    storage_service: StorageService = Depends(get_storage_service),
):
    """
    Download extraction results in specific format

    Stream the results directly in the requested format.
    Supported formats: png (zip), svg (zip), sprite_sheet, zip (all formats).
    """
    try:
        job = await extraction_service.get_job(db, job_id, api_key_id)

        if job.status != JobStatusDB.COMPLETED:
            raise HTTPException(
                status_code=400,
                detail=f"Job is not completed. Current status: {job.status}",
            )

        # Get download stream
        stream, content_type, filename = await extraction_service.get_download_stream(
            job, format, storage_service
        )

        return StreamingResponse(
            stream,
            media_type=content_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )

    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Job not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/remove-background", response_model=BackgroundRemovalResponse)
async def remove_background(
    file: UploadFile = File(...),
    output_format: str = "png",
    quality: int = 95,
    webhook_url: Optional[str] = None,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    api_key=Depends(get_optional_api_key),
    api_key_id: Optional[str] = Depends(get_api_key_id_or_anonymous),
    db=Depends(get_db),
    extraction_service: ExtractionService = Depends(),
    storage_service: StorageService = Depends(get_storage_service),
):
    """
    Remove background from an image

    This endpoint processes an uploaded image to remove its background, returning a PNG
    with transparency. The result can be used with the apply-background endpoint
    to add different backgrounds without reprocessing.
    """
    try:
        # Validate file
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")

        if file.size > 50 * 1024 * 1024:  # 50MB
            raise HTTPException(status_code=400, detail="File size exceeds 50MB limit")

        # Validate output format
        if output_format not in ["png", "webp"]:
            raise HTTPException(
                status_code=400, detail="Output format must be png or webp"
            )

        # Validate quality
        if not (1 <= quality <= 100):
            raise HTTPException(
                status_code=400, detail="Quality must be between 1 and 100"
            )

        # Upload to storage
        file_key = await storage_service.upload_file(
            file=file, prefix=f"uploads/{api_key_id if api_key_id else 'anonymous'}"
        )

        # Create extraction job for background removal
        job = await extraction_service.create_background_removal_job(
            db=db,
            api_key_id=api_key_id,
            image_url=None,
            image_key=file_key,
            output_format=output_format,
            quality=quality,
            webhook_url=webhook_url,
            metadata=None,
        )

        # Queue for processing
        background_tasks.add_task(
            extraction_service.queue_background_removal, job_id=str(job.id)
        )

        logger.info(
            "Background removal job created from file upload",
            job_id=str(job.id),
            api_key_id=api_key_id,
            file_key=file_key,
        )

        return BackgroundRemovalResponse(
            job_id=str(job.id),
            status=JobStatus(job.status.value),
            created_at=job.created_at,
            estimated_completion=extraction_service.estimate_completion_time(job),
        )

    except InvalidImageError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except StorageError as e:
        raise HTTPException(status_code=500, detail="Failed to upload file")
    except Exception as e:
        logger.error("Failed to create background removal job", error=str(e))
        raise HTTPException(
            status_code=500, detail="Failed to create background removal job"
        )


@router.post("/apply-background", response_model=BackgroundApplyResponse)
async def apply_background(
    request: BackgroundApplyRequest,
    background_tasks: BackgroundTasks,
    api_key=Depends(get_optional_api_key),
    api_key_id: Optional[str] = Depends(get_api_key_id_or_anonymous),
    db=Depends(get_db),
    extraction_service: ExtractionService = Depends(),
):
    """
    Apply background to a processed image

    This endpoint applies a new background (color, gradient, pattern, or image)
    to an image that has already had its background removed. This allows changing
    backgrounds without reprocessing the original image.
    """
    try:
        # Verify parent job exists and belongs to the API key
        parent_job = await extraction_service.get_job(db, request.job_id, api_key_id)

        # Verify parent job has intermediate result
        if not parent_job.intermediate_result:
            raise HTTPException(
                status_code=400,
                detail="Parent job does not have a background-removed result",
            )

        # Create new job for background application
        job = await extraction_service.create_background_apply_job(
            db=db,
            api_key_id=api_key_id,
            parent_job_id=parent_job.id,
            background_config=request.background.dict(),
            output_format=request.output_format,
            quality=request.quality,
            webhook_url=str(request.webhook_url) if request.webhook_url else None,
            metadata=request.metadata,
        )

        # Queue for processing
        background_tasks.add_task(
            extraction_service.queue_background_apply, job_id=str(job.id)
        )

        logger.info(
            "Background apply job created",
            job_id=str(job.id),
            parent_job_id=str(parent_job.id),
            api_key_id=api_key_id,
        )

        return BackgroundApplyResponse(
            job_id=str(job.id),
            parent_job_id=str(parent_job.id),
            status=JobStatus(job.status.value),
            created_at=job.created_at,
            estimated_completion=extraction_service.estimate_completion_time(job),
        )

    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Parent job not found")
    except InvalidImageError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Failed to create background apply job", error=str(e))
        raise HTTPException(
            status_code=500, detail="Failed to create background apply job"
        )
