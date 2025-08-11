"""
Cleanup tasks for old jobs, temporary files, and statistics
"""
import structlog
from datetime import datetime, timedelta
from typing import Dict, Any
from celery import Task
from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete, func

from worker.celery_app import app
from app.core.sync_database import get_sync_db, sync_engine
from app.models.database import ExtractionJob, WebhookDelivery, ApiKey
from app.models.schemas import JobStatus
from app.services.storage import StorageService, get_storage_service

logger = structlog.get_logger()


class CleanupTask(Task):
    """Base task class with synchronous database connection"""

    _db_engine = None

    @property
    def db_engine(self):
        """Get synchronous database engine"""
        if self._db_engine is None:
            self._db_engine = sync_engine
        return self._db_engine


@app.task(bind=True, base=CleanupTask, name="worker.tasks.cleanup.cleanup_expired_jobs")
def cleanup_expired_jobs(self):
    """Clean up expired jobs and their associated files"""
    logger.info("Starting cleanup of expired jobs")

    from app.core.config import get_settings

    settings = get_settings()

    # Calculate cutoff date
    cutoff_date = datetime.utcnow() - timedelta(days=settings.job_retention_days)

    try:
        with next(get_sync_db()) as session:
            # Get expired jobs
            expired_jobs = (
                session.query(ExtractionJob)
                .filter(ExtractionJob.created_at < cutoff_date)
                .all()
            )

            if not expired_jobs:
                logger.info("No expired jobs found")
                return

            # Initialize storage service for file cleanup
            storage_service = get_storage_service()

            cleaned_jobs = 0
            cleaned_files = 0

            for job in expired_jobs:
                try:
                    # Clean up storage files
                    if job.result_data and job.result_data.get("storage"):
                        storage_data = job.result_data["storage"]

                        # Clean up icons
                        if storage_data.get("icons"):
                            for icon_key in storage_data["icons"].values():
                                try:
                                    _delete_file_sync(storage_service, icon_key)
                                    cleaned_files += 1
                                except Exception as e:
                                    logger.warning(
                                        "Failed to delete icon file",
                                        key=icon_key,
                                        error=str(e),
                                    )

                        # Clean up showcase
                        if storage_data.get("showcase"):
                            try:
                                _delete_file_sync(
                                    storage_service, storage_data["showcase"]
                                )
                                cleaned_files += 1
                            except Exception as e:
                                logger.warning(
                                    "Failed to delete showcase file",
                                    key=storage_data["showcase"],
                                    error=str(e),
                                )

                        # Clean up metadata
                        if storage_data.get("metadata"):
                            try:
                                _delete_file_sync(
                                    storage_service, storage_data["metadata"]
                                )
                                cleaned_files += 1
                            except Exception as e:
                                logger.warning(
                                    "Failed to delete metadata file",
                                    key=storage_data["metadata"],
                                    error=str(e),
                                )

                    # Clean up background removal results if any
                    if job.intermediate_result and job.intermediate_result.get(
                        "storage_key"
                    ):
                        try:
                            _delete_file_sync(
                                storage_service, job.intermediate_result["storage_key"]
                            )
                            cleaned_files += 1
                        except Exception as e:
                            logger.warning(
                                "Failed to delete background removal file",
                                key=job.intermediate_result["storage_key"],
                                error=str(e),
                            )

                    # Clean up final background application results if any
                    if job.result and job.result.get("storage_key"):
                        try:
                            _delete_file_sync(
                                storage_service, job.result["storage_key"]
                            )
                            cleaned_files += 1
                        except Exception as e:
                            logger.warning(
                                "Failed to delete final background file",
                                key=job.result["storage_key"],
                                error=str(e),
                            )

                    cleaned_jobs += 1

                except Exception as e:
                    logger.error(
                        "Error cleaning up job files",
                        job_id=str(job.id),
                        error=str(e),
                    )

            # Delete webhook delivery records for expired jobs
            webhook_delete_count = (
                session.query(WebhookDelivery)
                .filter(WebhookDelivery.job_id.in_([job.id for job in expired_jobs]))
                .delete(synchronize_session=False)
            )

            # Delete the expired jobs from database
            job_delete_count = (
                session.query(ExtractionJob)
                .filter(ExtractionJob.id.in_([job.id for job in expired_jobs]))
                .delete(synchronize_session=False)
            )

            session.commit()

            logger.info(
                "Cleanup completed",
                expired_jobs_found=len(expired_jobs),
                jobs_deleted=job_delete_count,
                files_cleaned=cleaned_files,
                webhooks_deleted=webhook_delete_count,
                cutoff_date=cutoff_date.isoformat(),
            )

    except Exception as e:
        logger.error("Error during cleanup", error=str(e))
        raise


@app.task(bind=True, base=CleanupTask, name="worker.tasks.cleanup.update_usage_stats")
def update_usage_stats(self):
    """Update usage statistics for API keys"""
    logger.info("Updating usage statistics")

    try:
        with next(get_sync_db()) as session:
            # Get all API keys
            api_keys = session.query(ApiKey).all()

            for api_key in api_keys:
                # Calculate usage stats for last 24 hours
                last_24h = datetime.utcnow() - timedelta(hours=24)

                # Count jobs in last 24 hours
                jobs_24h = (
                    session.query(ExtractionJob)
                    .filter(
                        ExtractionJob.api_key_id == api_key.id,
                        ExtractionJob.created_at >= last_24h,
                    )
                    .count()
                )

                # Count successful jobs
                successful_jobs_24h = (
                    session.query(ExtractionJob)
                    .filter(
                        ExtractionJob.api_key_id == api_key.id,
                        ExtractionJob.created_at >= last_24h,
                        ExtractionJob.status == JobStatus.COMPLETED.value,
                    )
                    .count()
                )

                # Calculate average processing time
                avg_processing_time = (
                    session.query(func.avg(ExtractionJob.processing_time_ms))
                    .filter(
                        ExtractionJob.api_key_id == api_key.id,
                        ExtractionJob.created_at >= last_24h,
                        ExtractionJob.status == JobStatus.COMPLETED.value,
                        ExtractionJob.processing_time_ms.isnot(None),
                    )
                    .scalar()
                    or 0
                )

                # UsageStats table not implemented yet
                # TODO: Implement usage statistics tracking
                pass

                # Update API key last used timestamp
                if jobs_24h > 0:
                    api_key.last_used_at = datetime.utcnow()

            session.commit()

            logger.info(
                "Usage statistics updated",
                api_keys_processed=len(api_keys),
            )

    except Exception as e:
        logger.error("Error updating usage statistics", error=str(e))
        raise


@app.task(bind=True, base=CleanupTask, name="worker.tasks.cleanup.cleanup_old_stats")
def cleanup_old_stats(self):
    """Clean up old usage statistics"""
    logger.info("Cleaning up old usage statistics")

    # Keep stats for 90 days
    cutoff_date = datetime.utcnow().date() - timedelta(days=90)

    try:
        with next(get_sync_db()) as session:
            # UsageStats cleanup not implemented yet
            deleted_count = 0  # session.query(UsageStats).filter(
            # UsageStats.date < cutoff_date
            # ).delete()

            session.commit()

            logger.info(
                "Old usage statistics cleaned up",
                deleted_count=deleted_count,
                cutoff_date=cutoff_date.isoformat(),
            )

    except Exception as e:
        logger.error("Error cleaning up old usage statistics", error=str(e))
        raise


def _delete_file_sync(storage_service: StorageService, key: str):
    """Delete file from storage synchronously"""
    import asyncio

    # Create a new event loop for this sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(storage_service.delete_file(key))
    finally:
        loop.close()
