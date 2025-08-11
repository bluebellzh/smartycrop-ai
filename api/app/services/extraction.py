"""
Icon extraction service
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any, AsyncGenerator
from uuid import UUID
import asyncio
import structlog
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_
from fastapi import UploadFile

from app.models.database import (
    ExtractionJob,
    ApiKey,
    JobStatus as JobStatusEnum,
    ProcessingStep as ProcessingStepEnum,
)
from app.models.schemas import JobStatus, ExtractionResult, IconInfo, ExportFormat
from app.core.exceptions import JobNotFoundError, InvalidImageError, ProcessingError
from app.core.redis import cache
from app.core.celery_app import app as celery_app

logger = structlog.get_logger()


class ExtractionService:
    """Service for managing icon extraction jobs"""

    def __init__(self):
        self.supported_formats = [
            "image/png",
            "image/jpeg",
            "image/jpg",
            "image/gif",
            "image/webp",
        ]
        self.max_file_size = 50 * 1024 * 1024  # 50MB

    async def create_job(
        self,
        db: AsyncSession,
        api_key_id: Optional[UUID],
        user_id: Optional[str] = None,
        image_url: Optional[str] = None,
        image_key: Optional[str] = None,
        grid_spec: Optional[Dict[str, int]] = None,
        export_formats: Optional[List[str]] = None,
        webhook_url: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        processing_step: Optional[ProcessingStepEnum] = None,
        background_config: Optional[Dict[str, Any]] = None,
        is_watermarked: bool = False,
    ) -> ExtractionJob:
        """Create a new extraction job"""

        # Validate input
        if not image_url and not image_key:
            raise InvalidImageError("Either image_url or image_key must be provided")

        # Validate grid specification
        if grid_spec:
            rows = grid_spec.get("rows")
            cols = grid_spec.get("cols")
            if rows and (rows < 1 or rows > 20):
                raise InvalidImageError("Grid rows must be between 1 and 20")
            if cols and (cols < 1 or cols > 20):
                raise InvalidImageError("Grid columns must be between 1 and 20")

        # Set defaults
        export_formats = export_formats or ["png"]
        metadata = metadata or {}

        # Create job record
        # Handle user_id conversion - it's already a string UUID
        try:
            job_user_id = UUID(user_id) if user_id else None
        except (ValueError, TypeError):
            logger.error(f"Invalid user_id format: {user_id}")
            job_user_id = None

        job = ExtractionJob(
            api_key_id=api_key_id,
            user_id=job_user_id,
            status=JobStatusEnum.PENDING,
            processing_step=processing_step or ProcessingStepEnum.SINGLE,
            image_url=image_url,
            image_key=image_key,
            grid_rows=grid_spec.get("rows") if grid_spec else None,
            grid_cols=grid_spec.get("cols") if grid_spec else None,
            custom_grid_lines=grid_spec.get("custom_lines") if grid_spec else None,
            export_formats=export_formats,
            webhook_url=webhook_url,
            user_metadata=metadata,
            background_config=background_config,
            is_watermarked=is_watermarked,
            created_at=datetime.utcnow(),
        )

        db.add(job)
        await db.flush()  # Get the ID before commit
        await db.commit()  # Commit the transaction

        logger.info(
            "Created extraction job",
            job_id=str(job.id),
            api_key_id=str(api_key_id) if api_key_id else None,
            user_id=user_id,
            has_image_url=bool(image_url),
            has_image_key=bool(image_key),
            grid_spec=grid_spec,
            processing_step=str(processing_step or ProcessingStepEnum.SINGLE),
        )

        return job

    async def get_job(
        self, db: AsyncSession, job_id: str, api_key_id: Optional[UUID]
    ) -> ExtractionJob:
        """Get extraction job by ID, ensuring it belongs to the API key or is anonymous"""
        if api_key_id:
            stmt = select(ExtractionJob).where(
                and_(ExtractionJob.id == job_id, ExtractionJob.api_key_id == api_key_id)
            )
        else:
            # For anonymous access, only allow access to anonymous jobs
            stmt = select(ExtractionJob).where(
                and_(ExtractionJob.id == job_id, ExtractionJob.api_key_id.is_(None))
            )
        result = await db.execute(stmt)
        job = result.scalar_one_or_none()

        if not job:
            raise JobNotFoundError(job_id)

        return job

    async def queue_job(self, job_id: str):
        """Queue job for processing with Celery"""
        try:
            # Submit to Celery
            task = celery_app.send_task(
                "worker.tasks.extraction.process_extraction", args=[job_id]
            )

            logger.info(
                "Queued job for processing", job_id=job_id, celery_task_id=task.id
            )

        except Exception as e:
            logger.error("Failed to queue job", job_id=job_id, error=str(e))
            raise ProcessingError(f"Failed to queue job: {str(e)}")

    async def cancel_job(
        self, db: AsyncSession, job_id: str, api_key_id: Optional[UUID]
    ):
        """Cancel a pending or processing job"""
        job = await self.get_job(db, job_id, api_key_id)

        if job.status not in [JobStatusEnum.PENDING, JobStatusEnum.PROCESSING]:
            raise ProcessingError(f"Cannot cancel job in status: {job.status}")

        # Update job status
        stmt = (
            update(ExtractionJob)
            .where(ExtractionJob.id == job_id)
            .values(status=JobStatusEnum.CANCELLED)
        )
        await db.execute(stmt)
        await db.commit()

        # Try to revoke Celery task if it has one
        if job.celery_task_id:
            try:
                celery_app.control.revoke(job.celery_task_id, terminate=True)
            except Exception as e:
                logger.warning(
                    "Failed to revoke Celery task",
                    task_id=job.celery_task_id,
                    error=str(e),
                )

        logger.info(
            "Cancelled extraction job", job_id=job_id, api_key_id=str(api_key_id)
        )

    async def get_job_results(
        self, job: ExtractionJob, storage_service
    ) -> ExtractionResult:
        """Get detailed job results with presigned URLs"""
        if job.status != JobStatusEnum.COMPLETED:
            raise ProcessingError(f"Job is not completed. Status: {job.status}")

        if not job.result_data:
            raise ProcessingError("Job completed but no result data available")

        result_data = job.result_data

        # Generate presigned URLs for icons
        icons = []
        if "storage" in result_data and "icons" in result_data["storage"]:
            for icon_name, icon_key in result_data["storage"]["icons"].items():
                download_url = await storage_service.generate_presigned_url(icon_key)

                # Find icon info from extraction results
                icon_info = next(
                    (
                        icon
                        for icon in result_data.get("icons", [])
                        if icon["name"] == icon_name
                    ),
                    {"name": icon_name, "size": (0, 0), "grid_pos": None},
                )

                # Convert size from dict to tuple if needed
                size_data = icon_info.get("size", (0, 0))
                if isinstance(size_data, dict):
                    size = (size_data.get("width", 0), size_data.get("height", 0))
                else:
                    size = size_data

                icons.append(
                    IconInfo(
                        name=icon_name,
                        size=size,
                        grid_position=icon_info.get("grid_pos"),
                        download_url=download_url,
                    )
                )

        # Generate export URLs
        export_urls = {}
        if "storage" in result_data:
            storage_data = result_data["storage"]

            # PNG icons (zip)
            if "icons" in storage_data:
                export_urls[ExportFormat.PNG] = await self._create_zip_download_url(
                    job.id, "png", storage_service
                )

            # Showcase/sprite sheet
            if "showcase" in storage_data:
                export_urls[
                    ExportFormat.SPRITE_SHEET
                ] = await storage_service.generate_presigned_url(
                    storage_data["showcase"]
                )

        # Parse grid_info if it's a string like "4x4"
        grid_info = result_data.get("grid_info")
        if isinstance(grid_info, str) and "x" in grid_info:
            try:
                rows, cols = grid_info.split("x")
                grid_info = {"rows": int(rows), "cols": int(cols)}
            except (ValueError, AttributeError):
                # If parsing fails, keep original
                pass
        elif grid_info and not isinstance(grid_info, dict):
            # Convert to dict if it's some other type
            grid_info = {"grid_size": str(grid_info)}

        return ExtractionResult(
            job_id=str(job.id),
            status=JobStatus(job.status.value),
            created_at=job.created_at,
            completed_at=job.completed_at,
            processing_time_ms=job.processing_time_ms,
            source_image=result_data.get("source_image", {}),
            grid_info=grid_info,
            background_info=result_data.get("background_info"),
            icons_extracted=result_data.get("icons_extracted", 0),
            icons=icons,
            export_urls=export_urls,
            error=job.error_message,
        )

    async def get_download_stream(
        self, job: ExtractionJob, format: str, storage_service
    ) -> tuple[AsyncGenerator[bytes, None], str, str]:
        """Get download stream for specific format"""
        if job.status != JobStatusEnum.COMPLETED:
            raise ValueError(f"Job is not completed. Status: {job.status}")

        if format == "png":
            return await self._stream_icons_zip(job, storage_service)
        elif format == "sprite_sheet":
            return await self._stream_sprite_sheet(job, storage_service)
        elif format == "zip":
            return await self._stream_all_formats(job, storage_service)
        else:
            raise ValueError(f"Unsupported format: {format}")

    def estimate_completion_time(self, job: ExtractionJob) -> Optional[datetime]:
        """Estimate completion time based on queue and job complexity"""
        if job.status == JobStatusEnum.COMPLETED:
            return job.completed_at

        if job.status in [JobStatusEnum.FAILED, JobStatusEnum.CANCELLED]:
            return None

        # Rough estimates based on queue position and complexity
        base_time = 30  # 30 seconds base processing time

        # Add time based on grid size if specified
        if job.grid_rows and job.grid_cols:
            complexity_factor = (job.grid_rows * job.grid_cols) / 16  # 4x4 as baseline
            base_time += int(complexity_factor * 10)

        return datetime.utcnow() + timedelta(seconds=base_time)

    async def _create_zip_download_url(
        self, job_id: UUID, format: str, storage_service
    ) -> str:
        """Create temporary URL for zip download"""
        # This would be implemented to create a temporary zip file or stream
        # For now, return a placeholder URL
        from app.core.config import get_settings

        settings = get_settings()
        base_url = settings.api_base_url or "http://localhost:8000"
        # Remove /api/v1 from base_url if it exists to avoid double path
        if base_url.endswith("/api/v1"):
            base_url = base_url[:-7]  # Remove '/api/v1'
        return f"{base_url}/api/v1/extractions/{job_id}/download/{format}"

    async def _stream_icons_zip(self, job: ExtractionJob, storage_service):
        """Stream icons as ZIP file"""
        import zipfile
        import io

        zip_buffer = io.BytesIO()

        async def zip_generator():
            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
                if job.result_data and "storage" in job.result_data:
                    icons = job.result_data["storage"].get("icons", {})

                    for icon_name, icon_key in icons.items():
                        try:
                            content = await storage_service.download_file(icon_key)
                            zip_file.writestr(f"{icon_name}.png", content)
                        except Exception as e:
                            logger.warning(
                                "Failed to include icon in zip",
                                icon_name=icon_name,
                                error=str(e),
                            )

            zip_buffer.seek(0)
            yield zip_buffer.getvalue()

        return (zip_generator(), "application/zip", f"icons_{job.id}.zip")

    async def _stream_sprite_sheet(self, job: ExtractionJob, storage_service):
        """Stream sprite sheet image"""
        if not job.result_data or "storage" not in job.result_data:
            raise ValueError("No sprite sheet available")

        showcase_key = job.result_data["storage"].get("showcase")
        if not showcase_key:
            raise ValueError("No sprite sheet found")

        async def sprite_generator():
            content = await storage_service.download_file(showcase_key)
            yield content

        return (sprite_generator(), "image/png", f"sprite_sheet_{job.id}.png")

    async def _stream_all_formats(self, job: ExtractionJob, storage_service):
        """Stream all available formats as ZIP"""
        import zipfile
        import io

        zip_buffer = io.BytesIO()

        async def all_formats_generator():
            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
                if job.result_data and "storage" in job.result_data:
                    storage_data = job.result_data["storage"]

                    # Add individual icons
                    icons = storage_data.get("icons", {})
                    for icon_name, icon_key in icons.items():
                        try:
                            content = await storage_service.download_file(icon_key)
                            zip_file.writestr(f"icons/{icon_name}.png", content)
                        except Exception as e:
                            logger.warning(
                                "Failed to include icon",
                                icon_name=icon_name,
                                error=str(e),
                            )

                    # Add sprite sheet if available
                    if "showcase" in storage_data:
                        try:
                            content = await storage_service.download_file(
                                storage_data["showcase"]
                            )
                            zip_file.writestr("sprite_sheet.png", content)
                        except Exception as e:
                            logger.warning(
                                "Failed to include sprite sheet", error=str(e)
                            )

                    # Add metadata
                    if "metadata" in storage_data:
                        try:
                            content = await storage_service.download_file(
                                storage_data["metadata"]
                            )
                            zip_file.writestr("metadata.json", content)
                        except Exception as e:
                            logger.warning("Failed to include metadata", error=str(e))

            zip_buffer.seek(0)
            yield zip_buffer.getvalue()

        return (all_formats_generator(), "application/zip", f"extraction_{job.id}.zip")

    async def create_background_removal_job(
        self,
        db: AsyncSession,
        api_key_id: UUID,
        image_url: Optional[str] = None,
        image_key: Optional[str] = None,
        output_format: str = "png",
        quality: int = 95,
        webhook_url: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ExtractionJob:
        """Create a new background removal job"""

        # Validate input
        if not image_url and not image_key:
            raise InvalidImageError("Either image_url or image_key must be provided")

        # Create job record
        job = ExtractionJob(
            api_key_id=api_key_id,
            status=JobStatusEnum.PENDING,
            processing_step=ProcessingStepEnum.REMOVE,
            image_url=image_url,
            image_key=image_key,
            export_formats=[output_format],
            webhook_url=webhook_url,
            user_metadata=metadata or {},
            created_at=datetime.utcnow(),
        )

        db.add(job)
        await db.flush()
        await db.commit()

        logger.info(
            "Created background removal job",
            job_id=str(job.id),
            api_key_id=str(api_key_id),
            output_format=output_format,
        )

        return job

    async def create_background_apply_job(
        self,
        db: AsyncSession,
        api_key_id: UUID,
        parent_job_id: UUID,
        background_config: Dict[str, Any],
        output_format: str = "png",
        quality: int = 95,
        webhook_url: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ExtractionJob:
        """Create a new background apply job"""

        # Create job record
        job = ExtractionJob(
            api_key_id=api_key_id,
            status=JobStatusEnum.PENDING,
            processing_step=ProcessingStepEnum.APPLY,
            parent_job_id=parent_job_id,
            background_config=background_config,
            export_formats=[output_format],
            webhook_url=webhook_url,
            user_metadata=metadata or {},
            created_at=datetime.utcnow(),
        )

        db.add(job)
        await db.flush()
        await db.commit()

        logger.info(
            "Created background apply job",
            job_id=str(job.id),
            parent_job_id=str(parent_job_id),
            api_key_id=str(api_key_id),
            background_type=background_config.get("background_type"),
        )

        return job

    async def queue_background_removal(self, job_id: str):
        """Queue background removal job for processing"""
        try:
            # Submit to Celery
            task = celery_app.send_task("tasks.background.remove", args=[job_id])

            logger.info(
                "Queued background removal job", job_id=job_id, celery_task_id=task.id
            )

        except Exception as e:
            logger.error(
                "Failed to queue background removal job", job_id=job_id, error=str(e)
            )
            raise ProcessingError(f"Failed to queue job: {str(e)}")

    async def queue_background_apply(self, job_id: str):
        """Queue background apply job for processing"""
        try:
            # Submit to Celery
            task = celery_app.send_task("worker.tasks.background.apply", args=[job_id])

            logger.info(
                "Queued background apply job", job_id=job_id, celery_task_id=task.id
            )

        except Exception as e:
            logger.error(
                "Failed to queue background apply job", job_id=job_id, error=str(e)
            )
            raise ProcessingError(f"Failed to queue job: {str(e)}")
