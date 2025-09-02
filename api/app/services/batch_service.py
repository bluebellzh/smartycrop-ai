"""
Enhanced Batch Processing Service with Real Database Operations
"""
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any, Tuple
from enum import Enum
import uuid
import structlog
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, joinedload
from sqlalchemy import select, update, and_, func, desc, Integer
import asyncio
import json

from app.models.database import (
    BatchJob, BatchJobItem, ExtractionJob, ExtractionMode, User, 
    PointsTransaction, BatchAnalytics, QueueMetrics
)
from app.models.schemas import (
    ExtractionRequest, BatchStatusResponse, JobStatusResponse,
    JobStatus, TransactionType
)
from app.core.exceptions import JobNotFoundError, InsufficientPointsError
from app.core.pricing_config import PricingConfig
from app.core.redis import get_redis
from app.services.storage import get_storage_service
from app.core.config import get_settings
from celery import Celery

settings = get_settings()

logger = structlog.get_logger()

# Initialize Celery app for sending tasks
celery_app = Celery(
    "icon_extractor",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)


class BatchPriority(Enum):
    """Batch processing priority levels"""
    LOW = 0
    NORMAL = 1
    HIGH = 2
    URGENT = 3


class BatchService:
    """
    Enhanced service for managing batch extraction jobs with real database operations
    """

    def __init__(self):
        self.pricing_config = PricingConfig()
        self.storage_service = get_storage_service()
        self.redis_client = None
        logger.info("BatchService initialized with database support")

    async def _get_redis(self):
        """Get Redis client for pub/sub and caching"""
        if not self.redis_client:
            self.redis_client = await get_redis()
        return self.redis_client

    def _calculate_priority(self, user: Optional[User]) -> int:
        """Calculate batch priority based on user tier and points"""
        if not user:
            return BatchPriority.LOW.value
        
        # Premium users get higher priority
        if hasattr(user, 'subscription_status') and user.subscription_status == "active":
            return BatchPriority.HIGH.value
        elif user.points_balance > 100:
            return BatchPriority.NORMAL.value
        else:
            return BatchPriority.LOW.value
    
    def _map_mode_to_extraction_mode(self, mode: str) -> ExtractionMode:
        """Map mode string to ExtractionMode enum"""
        mode_mapping = {
            "icon": ExtractionMode.ICON_EXTRACTION,
            "icon_extraction": ExtractionMode.ICON_EXTRACTION,
            "portrait": ExtractionMode.PORTRAIT_REMOVAL,
            "portrait_removal": ExtractionMode.PORTRAIT_REMOVAL,
            "object": ExtractionMode.OBJECT_SEGMENTATION,
            "object_segmentation": ExtractionMode.OBJECT_SEGMENTATION,
            "style_generation": ExtractionMode.STYLE_TRANSFORMATION,
            "style_transformation": ExtractionMode.STYLE_TRANSFORMATION,
            "style": ExtractionMode.STYLE_TRANSFORMATION,
        }
        
        # Raise an error if mode is not recognized instead of returning a default
        if mode not in mode_mapping:
            logger.warning(f"Unknown mode '{mode}', defaulting to ICON_EXTRACTION")
            return ExtractionMode.ICON_EXTRACTION
            
        return mode_mapping[mode]

    async def validate_points(
        self, 
        db: AsyncSession, 
        user: User, 
        num_images: int,
        mode: str = "icon"
    ) -> Tuple[bool, int, str]:
        """
        Validate user has enough points for batch processing
        
        Returns:
            Tuple of (is_valid, points_needed, error_message)
        """
        points_per_image = self.pricing_config.get_points_for_operation("extraction")
        total_points_needed = num_images * points_per_image
        
        if user.points_balance < total_points_needed:
            return (
                False, 
                total_points_needed,
                f"Insufficient points. Need {total_points_needed} points, but you have {user.points_balance}"
            )
        
        return True, total_points_needed, ""

    async def create_batch(
        self,
        db: AsyncSession,
        user: User,
        files: List[Dict[str, Any]],
        mode: str = "icon",
        webhook_url: Optional[str] = None,
        api_key_id: Optional[str] = None
    ) -> BatchJob:
        """
        Create a new batch job with points validation and reservation
        """
        try:
            # Validate points
            is_valid, points_needed, error_msg = await self.validate_points(
                db, user, len(files), mode
            )
            
            if not is_valid:
                raise InsufficientPointsError(error_msg)
            
            # Create batch job
            batch = BatchJob(
                id=uuid.uuid4(),
                user_id=user.id,
                api_key_id=api_key_id,
                status=JobStatus.PENDING,
                total_jobs=len(files),
                completed_jobs=0,
                failed_jobs=0,
                priority=self._calculate_priority(user),
                points_reserved=points_needed,
                points_used=0,
                mode=mode,
                webhook_url=webhook_url,
                metadata={
                    "user_email": user.email,
                    "file_count": len(files),
                    "estimated_completion_time": len(files) * 2  # 2 seconds per image estimate
                }
            )
            
            db.add(batch)
            
            # Reserve points (deduct from user balance)
            balance_before = user.points_balance
            user.points_balance -= points_needed
            balance_after = user.points_balance
            
            # Create points transaction for reservation
            transaction = PointsTransaction(
                user_id=user.id,
                amount=-points_needed,
                type="usage",  # Using 'usage' type for batch processing
                balance_before=balance_before,
                balance_after=balance_after,
                description=f"Reserved {points_needed} points for batch {batch.id}",
                metadata={
                    "batch_id": str(batch.id),
                    "image_count": len(files)
                }
            )
            db.add(transaction)
            
            # Create individual extraction jobs and batch items
            for idx, file_data in enumerate(files):
                # Upload file to storage
                file_key = await self.storage_service.upload_file(
                    file=file_data["file"],
                    prefix=f"batch/{batch.id}",
                    content_type=file_data.get("content_type", "image/png")
                )
                
                # Generate full URL for the uploaded file
                from app.core.config import get_settings
                settings = get_settings()
                base_url = settings.api_base_url or "http://localhost:8000"
                original_url = f"{base_url}/api/v1/storage/local/{file_key}"
                
                # Create extraction job
                job = ExtractionJob(
                    id=uuid.uuid4(),
                    user_id=user.id,
                    api_key_id=api_key_id,
                    status=JobStatus.PENDING,
                    original_file_key=file_key,
                    image_key=file_key,  # Set image_key to satisfy the check_source constraint
                    mode=self._map_mode_to_extraction_mode(mode),
                    metadata={
                        "batch_id": str(batch.id),
                        "sequence": idx,
                        "filename": file_data.get("filename", f"image_{idx}")
                    }
                )
                db.add(job)
                
                # Create batch item association
                batch_item = BatchJobItem(
                    batch_id=batch.id,
                    job_id=job.id,
                    sequence=idx,
                    status="pending",
                    original_url=original_url  # Store the full URL
                )
                db.add(batch_item)
            
            # Create analytics entry
            analytics = BatchAnalytics(
                user_id=user.id,
                batch_id=batch.id,
                total_images=len(files),
                points_spent=points_needed
            )
            db.add(analytics)
            
            await db.commit()
            
            # Publish batch creation event
            redis = await self._get_redis()
            await redis.publish(
                f"batch:{batch.id}:status",
                json.dumps({
                    "event": "created",
                    "batch_id": str(batch.id),
                    "total_jobs": batch.total_jobs,
                    "timestamp": datetime.utcnow().isoformat()
                })
            )
            
            logger.info(
                "Batch job created",
                batch_id=str(batch.id),
                user_id=str(user.id),
                total_jobs=len(files),
                points_reserved=points_needed
            )
            
            return batch
            
        except Exception as e:
            await db.rollback()
            logger.error("Failed to create batch job", error=str(e))
            raise

    async def queue_batch_jobs(
        self, 
        db: AsyncSession,
        batch_id: str, 
        failed_only: bool = False,
        style_config: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Queue batch jobs for processing with Celery
        Uses optimized batch processing for portrait/object modes
        """
        # Get batch with items
        result = await db.execute(
            select(BatchJob)
            .options(selectinload(BatchJob.items))
            .where(BatchJob.id == batch_id)
        )
        batch = result.scalar_one_or_none()
        
        if not batch:
            raise JobNotFoundError(f"Batch {batch_id} not found")
        
        # Update batch status to processing
        batch.status = JobStatus.PROCESSING
        batch.processing_started_at = datetime.utcnow()
        
        # Check if we should use optimized batch processing
        # Now includes icon mode for batch processing with local AI models
        use_batch_api = (
            settings.runware_enable_batch_api and 
            batch.total_jobs >= settings.runware_min_batch_size
        )
        
        if use_batch_api:
            # Use optimized batch processing for all modes (icon uses local AI, portrait/object use Runware)
            logger.info(
                "Using optimized batch processing",
                batch_id=str(batch.id),
                mode=batch.mode,
                total_jobs=batch.total_jobs
            )
            
            if style_config:
                # Two-phase pipeline with style generation
                task = celery_app.send_task(
                    "batch.process_with_style",  # Use the actual task name
                    args=[
                        str(batch.id),
                        style_config.get("model"),
                        style_config.get("prompt"),
                        style_config.get("params", {})
                    ],
                    priority=batch.priority,
                    queue="celery"  # Use the celery queue
                )
            else:
                # Single-phase batch processing
                task = celery_app.send_task(
                    "batch.process_optimized",  # Use the actual task name
                    args=[str(batch.id), batch.mode],
                    priority=batch.priority,
                    queue="celery"  # Use the celery queue
                )
            
            # Update all items as queued
            for item in batch.items:
                if not failed_only or item.status == "failed":
                    item.status = "queued"
                    item.started_at = datetime.utcnow()
            
            await db.commit()
            
            logger.info(
                "Queued optimized batch task",
                batch_id=str(batch.id),
                task_id=task.id,
                use_style=bool(style_config)
            )
            
            return batch.total_jobs
        
        else:
            # Fall back to individual processing for small batches
            items_to_queue = []
            for item in batch.items:
                if failed_only and item.status != "failed":
                    continue
                if not failed_only and item.status not in ["pending", "failed"]:
                    continue
                items_to_queue.append(item)
            
            # Queue tasks with priority
            queued_count = 0
            for item in items_to_queue:
                # Queue Celery task
                task = celery_app.send_task(
                    "batch.process_item",  # Use the actual task name
                    args=[str(batch.id), str(item.job_id)],
                    priority=batch.priority,
                    queue="celery"  # Use the celery queue which the worker is listening to
                )
                
                # Update item status
                item.status = "queued"
                item.started_at = datetime.utcnow()
                queued_count += 1
                
                logger.info(
                    "Queued batch item",
                    batch_id=str(batch.id),
                    job_id=str(item.job_id),
                    task_id=task.id
                )
            
            await db.commit()
            
            # Update queue metrics
            await self._update_queue_metrics(db)
            
            return queued_count

    async def get_batch_status(
        self, 
        db: AsyncSession, 
        batch_id: str, 
        user_id: Optional[str] = None
    ) -> BatchStatusResponse:
        """
        Get detailed batch job status with real-time progress
        """
        # Get batch with all related data
        query = select(BatchJob).options(
            selectinload(BatchJob.items).selectinload(BatchJobItem.job),
            selectinload(BatchJob.user)
        ).where(BatchJob.id == batch_id)
        
        if user_id:
            query = query.where(BatchJob.user_id == user_id)
        
        result = await db.execute(query)
        batch = result.scalar_one_or_none()
        
        if not batch:
            raise JobNotFoundError(f"Batch {batch_id} not found")
        
        # Calculate progress
        completed = sum(1 for item in batch.items if item.status == "completed")
        failed = sum(1 for item in batch.items if item.status == "failed")
        processing = sum(1 for item in batch.items if item.status == "processing")
        queued = sum(1 for item in batch.items if item.status == "queued")
        pending = sum(1 for item in batch.items if item.status == "pending")
        
        # Build job statuses
        job_statuses = []
        for item in sorted(batch.items, key=lambda x: x.sequence):
            progress = 0
            if item.status == "completed":
                progress = 100
            elif item.status == "processing":
                progress = 50
            elif item.status == "queued":
                progress = 10
            
            job_statuses.append(JobStatusResponse(
                job_id=str(item.job_id),
                status=item.status,
                progress=progress,
                created_at=item.job.created_at if item.job else None,
                updated_at=item.completed_at or item.started_at,
                error_message=item.error_message,
                result_url=item.result_url,
                original_url=item.original_url
            ))
        
        # Calculate overall status (convert to string for API response)
        if completed == batch.total_jobs:
            overall_status = JobStatus.COMPLETED.value
        elif failed == batch.total_jobs:
            overall_status = JobStatus.FAILED.value
        elif processing > 0 or queued > 0 or completed > 0:
            # If any jobs are processing, queued, or some are completed, batch is processing
            overall_status = JobStatus.PROCESSING.value
        elif pending > 0:
            # If all jobs are still pending, batch is pending
            overall_status = JobStatus.PENDING.value
        else:
            # Convert batch.status to string if it's an enum
            overall_status = batch.status.value if hasattr(batch.status, 'value') else str(batch.status)
        
        # Calculate ETA
        estimated_completion = None
        if batch.processing_started_at and completed > 0:
            avg_time = (datetime.utcnow() - batch.processing_started_at).total_seconds() / max(completed, 1)
            remaining = batch.total_jobs - completed
            estimated_seconds = remaining * avg_time
            estimated_completion = datetime.utcnow() + timedelta(seconds=estimated_seconds)
        
        return BatchStatusResponse(
            batch_id=str(batch.id),
            total_jobs=batch.total_jobs,
            completed_jobs=completed,
            failed_jobs=failed,
            processing_jobs=processing,
            status=overall_status,
            progress=round((completed / batch.total_jobs) * 100, 2) if batch.total_jobs > 0 else 0,
            created_at=batch.created_at,
            updated_at=batch.updated_at,
            estimated_completion=estimated_completion,
            points_used=batch.points_used,
            points_reserved=batch.points_reserved,
            jobs=job_statuses
        )

    async def update_batch_item_status(
        self,
        db: AsyncSession,
        batch_id: str,
        job_id: str,
        status: str,
        result_url: Optional[str] = None,
        error_message: Optional[str] = None
    ):
        """
        Update the status of a batch item and handle points
        """
        # Get batch item
        result = await db.execute(
            select(BatchJobItem)
            .where(and_(
                BatchJobItem.batch_id == batch_id,
                BatchJobItem.job_id == job_id
            ))
        )
        item = result.scalar_one_or_none()
        
        if not item:
            raise JobNotFoundError(f"Batch item not found")
        
        # Update item status
        item.status = status
        item.completed_at = datetime.utcnow()
        
        if item.started_at:
            item.processing_time = (item.completed_at - item.started_at).total_seconds()
        
        if result_url:
            item.result_url = result_url
        if error_message:
            item.error_message = error_message
        
        # Get batch
        result = await db.execute(
            select(BatchJob).where(BatchJob.id == batch_id)
        )
        batch = result.scalar_one()
        
        # Update batch counters
        if status == "completed":
            batch.completed_jobs += 1
            # Deduct points for successful processing
            points_per_image = self.pricing_config.get_points_for_operation("extraction")
            batch.points_used += points_per_image
        elif status == "failed":
            batch.failed_jobs += 1
        
        # Check if batch is complete
        if batch.completed_jobs + batch.failed_jobs >= batch.total_jobs:
            batch.status = JobStatus.COMPLETED
            batch.completed_at = datetime.utcnow()
            
            if batch.processing_started_at:
                batch.average_processing_time = (
                    batch.completed_at - batch.processing_started_at
                ).total_seconds() / batch.total_jobs
            
            # Refund unused points
            points_to_refund = batch.points_reserved - batch.points_used
            if points_to_refund > 0:
                # Get user and refund points
                result = await db.execute(
                    select(User).where(User.id == batch.user_id)
                )
                user = result.scalar_one()
                user.points_balance += points_to_refund
                
                # Create refund transaction
                transaction = PointsTransaction(
                    user_id=user.id,
                    amount=points_to_refund,
                    type="refund",
                    description=f"Refunded {points_to_refund} points for failed items in batch {batch.id}",
                    metadata={
                        "batch_id": str(batch.id),
                        "failed_items": batch.failed_jobs
                    }
                )
                db.add(transaction)
            
            # Update analytics
            result = await db.execute(
                select(BatchAnalytics).where(BatchAnalytics.batch_id == batch_id)
            )
            analytics = result.scalar_one_or_none()
            if analytics:
                analytics.successful_images = batch.completed_jobs
                analytics.failed_images = batch.failed_jobs
                analytics.completed_at = batch.completed_at
                analytics.total_processing_time = batch.average_processing_time * batch.total_jobs
                analytics.average_processing_time = batch.average_processing_time
                analytics.points_spent = batch.points_used
        
        await db.commit()
        
        # Publish status update
        redis = await self._get_redis()
        await redis.publish(
            f"batch:{batch_id}:status",
            json.dumps({
                "event": "item_updated",
                "batch_id": str(batch_id),
                "job_id": str(job_id),
                "status": status,
                "completed": batch.completed_jobs,
                "failed": batch.failed_jobs,
                "total": batch.total_jobs,
                "timestamp": datetime.utcnow().isoformat()
            })
        )

    async def get_batch_summary(
        self, 
        db: AsyncSession, 
        batch_id: str,
        user_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get comprehensive batch processing summary with analytics
        """
        # Get batch with analytics
        query = select(BatchJob, BatchAnalytics).join(
            BatchAnalytics, BatchAnalytics.batch_id == BatchJob.id
        ).where(BatchJob.id == batch_id)
        
        if user_id:
            query = query.where(BatchJob.user_id == user_id)
        
        result = await db.execute(query)
        batch, analytics = result.first()
        
        if not batch:
            raise JobNotFoundError(f"Batch {batch_id} not found")
        
        # Get detailed item statistics
        result = await db.execute(
            select(
                func.count(BatchJobItem.job_id).label("total"),
                func.sum(func.cast(BatchJobItem.status == "completed", Integer)).label("completed"),
                func.sum(func.cast(BatchJobItem.status == "failed", Integer)).label("failed"),
                func.avg(BatchJobItem.processing_time).label("avg_time"),
                func.min(BatchJobItem.processing_time).label("min_time"),
                func.max(BatchJobItem.processing_time).label("max_time")
            ).where(BatchJobItem.batch_id == batch_id)
        )
        stats = result.first()
        
        return {
            "batch_id": str(batch.id),
            "status": batch.status.value,
            "mode": batch.mode,
            "created_at": batch.created_at.isoformat(),
            "completed_at": batch.completed_at.isoformat() if batch.completed_at else None,
            "statistics": {
                "total_images": batch.total_jobs,
                "successful": stats.completed or 0,
                "failed": stats.failed or 0,
                "success_rate": round((stats.completed or 0) / batch.total_jobs * 100, 2) if batch.total_jobs > 0 else 0
            },
            "performance": {
                "total_processing_time": analytics.total_processing_time,
                "average_time_per_image": stats.avg_time or 0,
                "min_processing_time": stats.min_time or 0,
                "max_processing_time": stats.max_time or 0
            },
            "cost": {
                "points_reserved": batch.points_reserved,
                "points_used": batch.points_used,
                "points_refunded": batch.points_reserved - batch.points_used
            }
        }

    async def create_style_batch_from_existing(
        self,
        db: AsyncSession,
        user: User,
        source_batch_id: str,
        style_model: str,
        style_prompt: str,
        params: Dict[str, Any] = None
    ) -> BatchJob:
        """
        Create a new batch for style generation from existing batch results
        """
        try:
            # Get source batch
            source_batch = await db.get(BatchJob, source_batch_id)
            if not source_batch or source_batch.user_id != user.id:
                raise JobNotFoundError(f"Source batch {source_batch_id} not found")
            
            # Get completed items from source batch
            result = await db.execute(
                select(BatchJobItem)
                .where(and_(
                    BatchJobItem.batch_id == source_batch_id,
                    BatchJobItem.status == "completed"
                ))
            )
            completed_items = result.scalars().all()
            
            if not completed_items:
                raise ValueError("No completed items in source batch")
            
            # Calculate points needed for style generation
            points_per_image = self.pricing_config.get_points_for_operation("style_generation")
            total_points_needed = len(completed_items) * points_per_image
            
            # Validate points
            if user.points_balance < total_points_needed:
                raise InsufficientPointsError(
                    f"Need {total_points_needed} points, but you have {user.points_balance}"
                )
            
            # Create new batch for style generation
            style_batch = BatchJob(
                id=uuid.uuid4(),
                user_id=user.id,
                status=JobStatus.PENDING,
                total_jobs=len(completed_items),
                completed_jobs=0,
                failed_jobs=0,
                priority=self._calculate_priority(user),
                points_reserved=total_points_needed,
                points_used=0,
                mode="style_generation",
                metadata={
                    "source_batch_id": str(source_batch_id),
                    "style_model": style_model,
                    "style_prompt": style_prompt,
                    "style_params": params or {}
                }
            )
            
            db.add(style_batch)
            
            # Reserve points
            user.points_balance -= total_points_needed
            
            # Create style generation jobs
            for idx, item in enumerate(completed_items):
                # Create new extraction job for style generation
                style_job = ExtractionJob(
                    id=uuid.uuid4(),
                    user_id=user.id,
                    status=JobStatus.PENDING,
                    original_file_key=item.result_url,  # Use result from previous batch
                    image_key=item.result_url,  # Set image_key to satisfy the check_source constraint
                    mode=self._map_mode_to_extraction_mode("style_generation"),
                    metadata={
                        "batch_id": str(style_batch.id),
                        "source_job_id": str(item.job_id),
                        "style_model": style_model,
                        "style_prompt": style_prompt
                    }
                )
                db.add(style_job)
                
                # Create batch item
                batch_item = BatchJobItem(
                    batch_id=style_batch.id,
                    job_id=style_job.id,
                    sequence=idx,
                    status="pending",
                    original_url=item.result_url
                )
                db.add(batch_item)
            
            await db.commit()
            
            # Queue for processing with style config
            await self.queue_batch_jobs(
                db, 
                str(style_batch.id),
                False,
                {
                    "model": style_model,
                    "prompt": style_prompt,
                    "params": params or {}
                }
            )
            
            return style_batch
            
        except Exception as e:
            await db.rollback()
            logger.error(f"Failed to create style batch: {e}")
            raise
    
    async def get_batch_preview_urls(
        self,
        db: AsyncSession,
        batch_id: str,
        user: User,
        limit: int = 4
    ) -> List[str]:
        """
        Get preview URLs for completed items in a batch
        """
        # Verify batch belongs to user
        batch = await db.get(BatchJob, batch_id)
        if not batch or batch.user_id != user.id:
            raise JobNotFoundError(f"Batch {batch_id} not found")
        
        # Get completed items
        result = await db.execute(
            select(BatchJobItem)
            .where(and_(
                BatchJobItem.batch_id == batch_id,
                BatchJobItem.status == "completed"
            ))
            .limit(limit)
        )
        items = result.scalars().all()
        
        # Generate preview URLs
        preview_urls = []
        for item in items:
            if item.result_url:
                # Generate presigned URL if using S3
                if item.result_url.startswith("s3://"):
                    url = await self.storage_service.generate_presigned_url(
                        item.result_url.replace("s3://", "")
                    )
                    preview_urls.append(url)
                else:
                    preview_urls.append(item.result_url)
        
        return preview_urls
    
    async def retry_failed_jobs(
        self, 
        db: AsyncSession, 
        batch_id: str,
        user_id: Optional[str] = None
    ) -> int:
        """
        Retry failed jobs in a batch with points validation
        """
        # Get batch
        query = select(BatchJob).where(BatchJob.id == batch_id)
        if user_id:
            query = query.where(BatchJob.user_id == user_id)
        
        result = await db.execute(query)
        batch = result.scalar_one_or_none()
        
        if not batch:
            raise JobNotFoundError(f"Batch {batch_id} not found")
        
        # Count failed items
        result = await db.execute(
            select(func.count(BatchJobItem.job_id))
            .where(and_(
                BatchJobItem.batch_id == batch_id,
                BatchJobItem.status == "failed"
            ))
        )
        failed_count = result.scalar()
        
        if failed_count == 0:
            return 0
        
        # Check if user has enough points for retry
        points_needed = failed_count * self.pricing_config.get_points_for_operation("extraction")
        
        result = await db.execute(
            select(User).where(User.id == batch.user_id)
        )
        user = result.scalar_one()
        
        if user.points_balance < points_needed:
            raise InsufficientPointsError(
                f"Need {points_needed} points to retry {failed_count} failed items"
            )
        
        # Reserve additional points
        user.points_balance -= points_needed
        batch.points_reserved += points_needed
        
        # Reset failed items
        result = await db.execute(
            select(BatchJobItem)
            .where(and_(
                BatchJobItem.batch_id == batch_id,
                BatchJobItem.status == "failed"
            ))
        )
        failed_items = result.scalars().all()
        
        for item in failed_items:
            item.status = "pending"
            item.error_message = None
            item.started_at = None
            item.completed_at = None
            item.processing_time = None
        
        # Update batch status
        batch.status = JobStatus.PROCESSING
        batch.failed_jobs = 0
        
        await db.commit()
        
        # Queue the retried jobs
        await self.queue_batch_jobs(db, batch_id, failed_only=True)
        
        return failed_count

    async def cancel_batch(
        self, 
        db: AsyncSession, 
        batch_id: str,
        user_id: Optional[str] = None
    ) -> int:
        """
        Cancel pending jobs in a batch and refund points
        """
        # Get batch
        query = select(BatchJob).where(BatchJob.id == batch_id)
        if user_id:
            query = query.where(BatchJob.user_id == user_id)
        
        result = await db.execute(query)
        batch = result.scalar_one_or_none()
        
        if not batch:
            raise JobNotFoundError(f"Batch {batch_id} not found")
        
        # Cancel pending items
        result = await db.execute(
            update(BatchJobItem)
            .where(and_(
                BatchJobItem.batch_id == batch_id,
                BatchJobItem.status.in_(["pending", "queued"])
            ))
            .values(
                status="cancelled",
                completed_at=datetime.utcnow(),
                error_message="Cancelled by user"
            )
            .returning(BatchJobItem.job_id)
        )
        cancelled_ids = [row[0] for row in result.fetchall()]
        cancelled_count = len(cancelled_ids)
        
        if cancelled_count > 0:
            # Update batch status
            batch.status = JobStatus.CANCELLED
            batch.completed_at = datetime.utcnow()
            
            # Refund points for cancelled items
            points_to_refund = cancelled_count * self.pricing_config.get_points_for_operation("extraction")
            
            result = await db.execute(
                select(User).where(User.id == batch.user_id)
            )
            user = result.scalar_one()
            user.points_balance += points_to_refund
            
            # Create refund transaction
            transaction = PointsTransaction(
                user_id=user.id,
                amount=points_to_refund,
                transaction_type=TransactionType.BATCH_REFUND,
                description=f"Refunded {points_to_refund} points for cancelled batch {batch.id}",
                metadata={
                    "batch_id": str(batch.id),
                    "cancelled_items": cancelled_count
                }
            )
            db.add(transaction)
        
        await db.commit()
        
        return cancelled_count

    async def _update_queue_metrics(self, db: AsyncSession):
        """
        Update queue metrics for monitoring
        """
        try:
            # Get queue statistics
            redis = await self._get_redis()
            
            # Count pending and processing batches
            result = await db.execute(
                select(
                    func.sum(func.cast(BatchJob.status == JobStatus.PENDING, Integer)).label("pending"),
                    func.sum(func.cast(BatchJob.status == JobStatus.PROCESSING, Integer)).label("processing")
                )
            )
            stats = result.first()
            
            # Get worker info from Redis (if available)
            active_workers = 0
            queue_depth = 0
            
            try:
                # This would come from Celery inspection
                active_workers = await redis.get("celery:active_workers") or 0
                queue_depth = await redis.llen("celery:queue:batch_processing") or 0
            except Exception:
                pass
            
            # Calculate throughput
            result = await db.execute(
                select(func.count(BatchJobItem.job_id))
                .where(and_(
                    BatchJobItem.status == "completed",
                    BatchJobItem.completed_at >= datetime.utcnow() - timedelta(minutes=1)
                ))
            )
            throughput = result.scalar() or 0
            
            # Create metrics entry
            metrics = QueueMetrics(
                queue_depth=queue_depth,
                active_workers=active_workers,
                pending_batches=stats.pending or 0,
                processing_batches=stats.processing or 0,
                throughput_per_minute=throughput,
                average_wait_time=0,  # Would calculate from actual queue data
                success_rate=0.99  # Would calculate from recent completions
            )
            db.add(metrics)
            await db.commit()
            
        except Exception as e:
            logger.error("Failed to update queue metrics", error=str(e))

    async def get_user_batch_history(
        self,
        db: AsyncSession,
        user_id: str,
        limit: int = 10,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        Get user's batch processing history for dashboard
        """
        result = await db.execute(
            select(BatchJob, BatchAnalytics)
            .join(BatchAnalytics, BatchAnalytics.batch_id == BatchJob.id)
            .where(BatchJob.user_id == user_id)
            .order_by(desc(BatchJob.created_at))
            .limit(limit)
            .offset(offset)
        )
        
        history = []
        for batch, analytics in result:
            history.append({
                "batch_id": str(batch.id),
                "created_at": batch.created_at.isoformat(),
                "status": batch.status.value,
                "total_images": batch.total_jobs,
                "completed": batch.completed_jobs,
                "failed": batch.failed_jobs,
                "points_used": analytics.points_spent,
                "processing_time": analytics.total_processing_time,
                "mode": batch.mode
            })
        
        return history


def get_batch_service() -> BatchService:
    """Dependency function to get BatchService instance"""
    return BatchService()