"""
Cleanup and maintenance tasks
"""
from datetime import datetime, timedelta
from typing import List
import structlog
from sqlalchemy import select, delete, update, and_
from sqlalchemy.ext.asyncio import AsyncSession

from worker.celery_app import app, async_context

logger = structlog.get_logger()


@app.task(name="worker.tasks.cleanup.cleanup_expired_jobs")
def cleanup_expired_jobs():
    """Remove expired extraction jobs and their data"""
    with async_context() as loop:
        return loop.run_until_complete(_cleanup_expired_jobs_async())


async def _cleanup_expired_jobs_async():
    """Async implementation of job cleanup"""
    from app.models.database import ExtractionJob, WebhookDelivery
    from app.core.database import engine
    from app.core.config import get_settings
    from app.services.storage import StorageService
    
    settings = get_settings()
    cutoff_date = datetime.utcnow() - timedelta(days=settings.job_retention_days)
    
    async with AsyncSession(engine) as session:
        # Find expired jobs
        stmt = select(ExtractionJob).where(
            ExtractionJob.created_at < cutoff_date
        )
        result = await session.execute(stmt)
        expired_jobs = result.scalars().all()
        
        if not expired_jobs:
            logger.info("No expired jobs to clean up")
            return {"cleaned_jobs": 0}
        
        # Clean up storage for each job
        storage_service = StorageService()
        cleaned_count = 0
        
        for job in expired_jobs:
            try:
                # Delete storage files
                if job.result_data and "storage" in job.result_data:
                    storage_paths = job.result_data["storage"]
                    for key_type, key_value in storage_paths.items():
                        if isinstance(key_value, dict):
                            # For icons dict
                            for icon_key in key_value.values():
                                await storage_service.delete_file(icon_key)
                        else:
                            # For single files
                            await storage_service.delete_file(key_value)
                
                # Delete webhook delivery records
                webhook_stmt = delete(WebhookDelivery).where(
                    WebhookDelivery.job_id == job.id
                )
                await session.execute(webhook_stmt)
                
                # Delete job record
                job_stmt = delete(ExtractionJob).where(
                    ExtractionJob.id == job.id
                )
                await session.execute(job_stmt)
                
                cleaned_count += 1
                
            except Exception as e:
                logger.error(
                    "Failed to clean up job",
                    job_id=str(job.id),
                    error=str(e)
                )
        
        await session.commit()
        
        logger.info(
            "Cleaned up expired jobs",
            cleaned_count=cleaned_count,
            total_expired=len(expired_jobs)
        )
        
        return {"cleaned_jobs": cleaned_count}


@app.task(name="worker.tasks.cleanup.update_usage_stats")
def update_usage_stats():
    """Update API usage statistics"""
    with async_context() as loop:
        return loop.run_until_complete(_update_usage_stats_async())


async def _update_usage_stats_async():
    """Async implementation of usage stats update"""
    from app.models.database import ApiKey, ExtractionJob, UsageStats, JobStatusEnum
    from app.core.database import engine
    from sqlalchemy import func, and_
    
    # Calculate stats for the last hour
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(hours=1)
    
    async with AsyncSession(engine) as session:
        # Get all active API keys
        api_keys_stmt = select(ApiKey).where(ApiKey.is_active == True)
        result = await session.execute(api_keys_stmt)
        api_keys = result.scalars().all()
        
        stats_created = 0
        
        for api_key in api_keys:
            # Calculate stats for this API key and time period
            stats_stmt = select(
                func.count(ExtractionJob.id).label("total_requests"),
                func.count().filter(ExtractionJob.status == JobStatusEnum.COMPLETED).label("successful"),
                func.count().filter(ExtractionJob.status == JobStatusEnum.FAILED).label("failed"),
                func.count().filter(ExtractionJob.status == JobStatusEnum.CANCELLED).label("cancelled"),
                func.coalesce(func.sum(ExtractionJob.processing_time_ms), 0).label("compute_time_ms"),
            ).where(
                and_(
                    ExtractionJob.api_key_id == api_key.id,
                    ExtractionJob.created_at >= start_time,
                    ExtractionJob.created_at < end_time
                )
            )
            
            result = await session.execute(stats_stmt)
            stats_data = result.first()
            
            if stats_data and stats_data.total_requests > 0:
                # Check if stats already exist for this period
                existing_stmt = select(UsageStats).where(
                    and_(
                        UsageStats.api_key_id == api_key.id,
                        UsageStats.period_start == start_time,
                        UsageStats.period_end == end_time
                    )
                )
                existing_result = await session.execute(existing_stmt)
                existing_stats = existing_result.scalar_one_or_none()
                
                if not existing_stats:
                    # Create new usage stats record
                    usage_stats = UsageStats(
                        api_key_id=api_key.id,
                        period_start=start_time,
                        period_end=end_time,
                        total_requests=stats_data.total_requests,
                        successful_extractions=stats_data.successful,
                        failed_extractions=stats_data.failed,
                        cancelled_extractions=stats_data.cancelled,
                        compute_time_seconds=stats_data.compute_time_ms / 1000.0,
                    )
                    session.add(usage_stats)
                    stats_created += 1
        
        await session.commit()
        
        logger.info(
            "Updated usage statistics",
            period_start=start_time.isoformat(),
            period_end=end_time.isoformat(),
            stats_created=stats_created
        )
        
        return {"stats_created": stats_created}


@app.task(name="worker.tasks.cleanup.cleanup_failed_uploads")
def cleanup_failed_uploads():
    """Clean up orphaned files from failed uploads"""
    with async_context() as loop:
        return loop.run_until_complete(_cleanup_failed_uploads_async())


async def _cleanup_failed_uploads_async():
    """Async implementation of failed upload cleanup"""
    from app.services.storage import StorageService
    from app.models.database import ExtractionJob
    from app.core.database import engine
    
    # Find upload files older than 24 hours that aren't referenced by jobs
    cutoff_time = datetime.utcnow() - timedelta(hours=24)
    
    storage_service = StorageService()
    
    try:
        # List all files in uploads/ prefix
        upload_files = await storage_service.list_files(prefix="uploads/")
        
        async with AsyncSession(engine) as session:
            deleted_count = 0
            
            for file_info in upload_files:
                # Check if file is old enough
                if file_info.get("last_modified", datetime.utcnow()) > cutoff_time:
                    continue
                
                # Check if file is referenced by any job
                file_key = file_info["key"]
                stmt = select(ExtractionJob.id).where(
                    ExtractionJob.image_key == file_key
                )
                result = await session.execute(stmt)
                referenced_job = result.scalar_one_or_none()
                
                if not referenced_job:
                    # File is orphaned, delete it
                    await storage_service.delete_file(file_key)
                    deleted_count += 1
                    logger.info("Deleted orphaned upload file", file_key=file_key)
            
            logger.info(
                "Cleaned up failed uploads",
                deleted_count=deleted_count,
                checked_files=len(upload_files)
            )
            
            return {"deleted_files": deleted_count}
            
    except Exception as e:
        logger.error("Failed to cleanup uploads", error=str(e))
        return {"error": str(e)}