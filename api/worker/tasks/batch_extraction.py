"""
Batch extraction worker tasks for parallel processing
"""
import asyncio
import time
from typing import Dict, Any, Optional
import structlog
from celery import Task
import httpx
import io
from PIL import Image
import traceback
import requests
from datetime import datetime

from worker.celery_app import celery_app
from app.models.database import BatchJob, BatchJobItem, ExtractionJob
from app.services.storage import get_storage_service
from app.services.extraction import ExtractionService
from app.core.redis import get_redis
from app.core.sync_database import get_sync_db
from app.services.batch_service import BatchService
import json

logger = structlog.get_logger()


class BatchExtractionTask(Task):
    """
    Custom Celery task class for batch extraction with retry logic
    """
    
    autoretry_for = (Exception,)
    retry_kwargs = {'max_retries': 3, 'countdown': 5}
    retry_backoff = True
    retry_jitter = True
    
    def __init__(self):
        super().__init__()
        self.storage_service = None
        self.extraction_service = None
        self.batch_service = None
        self.redis_client = None
    
    def _init_services(self):
        """Initialize services if not already done"""
        if not self.storage_service:
            self.storage_service = get_storage_service()
        if not self.extraction_service:
            self.extraction_service = ExtractionService()
        if not self.batch_service:
            self.batch_service = BatchService()
    
    async def _get_redis(self):
        """Get Redis client for progress updates"""
        if not self.redis_client:
            self.redis_client = await get_redis()
        return self.redis_client


@celery_app.task(
    base=BatchExtractionTask,
    name='batch.process_item',
    queue='batch_processing',
    time_limit=300,  # 5 minutes hard limit
    soft_time_limit=240  # 4 minutes soft limit
)
def process_batch_item(batch_id: str, job_id: str) -> Dict[str, Any]:
    """
    Process a single item in a batch
    
    Args:
        batch_id: Batch job ID
        job_id: Individual extraction job ID
    
    Returns:
        Processing result dictionary
    """
    start_time = time.time()
    result = {
        "batch_id": batch_id,
        "job_id": job_id,
        "status": "failed",
        "error": None,
        "processing_time": 0
    }
    
    try:
        # Process the batch item synchronously
        sync_result = _process_batch_item_sync(batch_id, job_id)
        result.update(sync_result)
        
    except Exception as e:
        logger.error(
            "Batch item processing failed",
            batch_id=batch_id,
            job_id=job_id,
            error=str(e),
            traceback=traceback.format_exc()
        )
        result["error"] = str(e)
    
    finally:
        result["processing_time"] = time.time() - start_time
        
    return result


def _process_batch_item_sync(batch_id: str, job_id: str) -> Dict[str, Any]:
    """
    Sync implementation of batch item processing
    """
    import requests
    from datetime import datetime
    
    with next(get_sync_db()) as db:
        try:
            # Get services
            storage_service = get_storage_service()
            from app.core.sync_redis import get_sync_redis
            redis_client = get_sync_redis()
            
            # Update status to processing directly in database
            batch_item = db.query(BatchJobItem).filter(
                BatchJobItem.batch_id == batch_id,
                BatchJobItem.job_id == job_id
            ).first()
            
            if not batch_item:
                raise ValueError(f"Batch item not found: batch_id={batch_id}, job_id={job_id}")
            
            batch_item.status = "processing"
            batch_item.started_at = datetime.utcnow()
            db.commit()
            
            # Publish progress update
            redis_client.publish(
                f"batch:{batch_id}:progress",
                json.dumps({
                    "event": "processing",
                    "job_id": job_id,
                    "timestamp": time.time()
                })
            )
            
            # Get job details
            job = db.query(ExtractionJob).filter(ExtractionJob.id == job_id).first()
            if not job:
                raise ValueError(f"Job {job_id} not found")
            
            # Download input image
            input_url = batch_item.original_url or job.input_file_url
            
            # Replace localhost with api service name for Docker networking
            if input_url and 'localhost:8000' in input_url:
                input_url = input_url.replace('localhost:8000', 'api:8000')
            
            response = requests.get(input_url)
            response.raise_for_status()
            image_data = response.content
            
            # Process image based on mode
            mode = job.mode or "icon"
            
            # Convert enum to string if needed
            if hasattr(mode, 'value'):
                mode = mode.value
            
            # Normalize mode string
            mode_str = str(mode).lower()
            if 'icon' in mode_str:
                mode_str = 'icon'
            elif 'portrait' in mode_str:
                mode_str = 'portrait'
            elif 'object' in mode_str:
                mode_str = 'object'
            
            # Run async processing in event loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                if mode_str == "icon":
                    result = loop.run_until_complete(_process_icon_extraction(image_data))
                elif mode_str == "portrait":
                    result = loop.run_until_complete(_process_portrait_removal(image_data))
                elif mode_str == "object":
                    result = loop.run_until_complete(_process_object_segmentation(image_data))
                else:
                    raise ValueError(f"Unknown processing mode: {mode} (normalized: {mode_str})")
            finally:
                loop.close()
            
            # Upload result
            result_key = f"batch/{batch_id}/results/{job_id}.png"
            # Storage service upload is sync
            storage_service.upload_file_from_bytes(
                result["output_data"],
                result_key,
                "image/png"
            )
            
            # Generate the full URL for local storage
            from app.core.config import get_settings
            settings = get_settings()
            base_url = settings.api_base_url or "http://localhost:8000"
            result_url = f"{base_url}/api/v1/storage/local/{result_key}"
            
            # Update job status
            job.status = "completed"
            job.output_file_url = result_url
            job.metadata = {
                **job.metadata,
                "processing_time": result.get("processing_time", 0),
                "model_used": result.get("model", "unknown")
            }
            
            # Generate full URL for the result
            from app.core.config import get_settings
            settings = get_settings()
            base_url = settings.api_base_url or "http://localhost:8000"
            full_result_url = f"{base_url}/api/v1/storage/local/{result_url}"
            
            # Update batch item status
            batch_item.status = "completed"
            batch_item.result_url = full_result_url  # Store the full URL
            batch_item.completed_at = datetime.utcnow()
            batch_item.processing_time = 2.0  # Default processing time
            db.commit()  # Commit the item status update first
            
            # Start a new transaction for batch update
            db.begin()
            
            # Update batch job counters with a fresh query and row lock
            batch_job = db.query(BatchJob).filter_by(id=batch_id).with_for_update().first()
            if batch_job:
                # Count completed items (now includes the current item)
                completed_count = db.query(BatchJobItem).filter_by(
                    batch_id=batch_id, 
                    status="completed"
                ).count()
                failed_count = db.query(BatchJobItem).filter_by(
                    batch_id=batch_id,
                    status="failed"
                ).count()
                
                batch_job.completed_jobs = completed_count
                batch_job.failed_jobs = failed_count
                
                # Calculate points used based on successful completions
                if batch_job.total_jobs > 0:
                    points_per_image = batch_job.points_reserved / batch_job.total_jobs
                    batch_job.points_used = completed_count * points_per_image
                
                # Check if batch is complete
                if (completed_count + failed_count) >= batch_job.total_jobs:
                    if failed_count == 0:
                        batch_job.status = "completed"
                    elif completed_count > 0:
                        batch_job.status = "partial"
                    else:
                        batch_job.status = "failed"
                    batch_job.completed_at = datetime.utcnow()
                    
                    # Refund unused points for failed items
                    points_to_refund = batch_job.points_reserved - batch_job.points_used
                    if points_to_refund > 0:
                        from app.models.database import User, PointsTransaction
                        user = db.query(User).filter_by(id=batch_job.user_id).first()
                        if user:
                            balance_before = user.points_balance
                            user.points_balance += points_to_refund
                            balance_after = user.points_balance
                            
                            # Create refund transaction
                            refund_transaction = PointsTransaction(
                                user_id=user.id,
                                amount=points_to_refund,
                                type="refund",
                                balance_before=balance_before,
                                balance_after=balance_after,
                                description=f"Refunded {points_to_refund:.2f} points for {failed_count} failed items in batch",
                                metadata={
                                    "batch_id": str(batch_id),
                                    "failed_items": failed_count,
                                    "completed_items": completed_count
                                }
                            )
                            db.add(refund_transaction)
                            
                            logger.info(
                                "Refunded points for failed batch items",
                                batch_id=batch_id,
                                points_refunded=points_to_refund,
                                user_id=str(user.id)
                            )
                    
                    logger.info(
                        "Batch processing complete",
                        batch_id=batch_id,
                        status=batch_job.status,
                        completed=completed_count,
                        failed=failed_count,
                        total=batch_job.total_jobs,
                        points_refunded=points_to_refund
                    )
            
            db.commit()
            
            # Calculate progress
            progress = ((batch_job.completed_jobs + batch_job.failed_jobs) / batch_job.total_jobs * 100) if batch_job and batch_job.total_jobs > 0 else 0
            
            # Publish completion with progress
            redis_client.publish(
                f"batch:{batch_id}:progress",
                json.dumps({
                    "event": "completed",
                    "job_id": job_id,
                    "result_url": result_url,
                    "progress": progress,
                    "completed": batch_job.completed_jobs if batch_job else 0,
                    "failed": batch_job.failed_jobs if batch_job else 0,
                    "total": batch_job.total_jobs if batch_job else 0,
                    "timestamp": time.time()
                })
            )
            
            logger.info(
                "Batch item processed successfully",
                batch_id=batch_id,
                job_id=job_id,
                processing_time=result.get("processing_time", 0)
            )
            
            return {
                "status": "completed",
                "result_url": full_result_url,  # Return the full URL
                "processing_time": result.get("processing_time", 0)
            }
            
        except Exception as e:
            # Update status to failed
            batch_item.status = "failed"
            batch_item.error_message = str(e)
            batch_item.completed_at = datetime.utcnow()
            batch_item.processing_time = 0.0
            db.commit()  # Commit the failed item first
            
            # Start a new transaction for batch update
            db.begin()
            
            # Update batch job counters for failure with fresh query and row lock
            batch_job = db.query(BatchJob).filter_by(id=batch_id).with_for_update().first()
            if batch_job:
                # Count completed and failed items (now includes the current failed item)
                completed_count = db.query(BatchJobItem).filter_by(
                    batch_id=batch_id, 
                    status="completed"
                ).count()
                failed_count = db.query(BatchJobItem).filter_by(
                    batch_id=batch_id,
                    status="failed"
                ).count()
                
                batch_job.completed_jobs = completed_count
                batch_job.failed_jobs = failed_count
                
                # Calculate points used based on successful completions
                if batch_job.total_jobs > 0:
                    points_per_image = batch_job.points_reserved / batch_job.total_jobs
                    batch_job.points_used = completed_count * points_per_image
                
                # Check if batch is complete
                if (completed_count + failed_count) >= batch_job.total_jobs:
                    if failed_count == 0:
                        batch_job.status = "completed"
                    elif completed_count > 0:
                        batch_job.status = "partial"
                    else:
                        batch_job.status = "failed"
                    batch_job.completed_at = datetime.utcnow()
                    
                    # Refund unused points for failed items
                    points_to_refund = batch_job.points_reserved - batch_job.points_used
                    if points_to_refund > 0:
                        from app.models.database import User, PointsTransaction
                        user = db.query(User).filter_by(id=batch_job.user_id).first()
                        if user:
                            balance_before = user.points_balance
                            user.points_balance += points_to_refund
                            balance_after = user.points_balance
                            
                            # Create refund transaction
                            refund_transaction = PointsTransaction(
                                user_id=user.id,
                                amount=points_to_refund,
                                type="refund",
                                balance_before=balance_before,
                                balance_after=balance_after,
                                description=f"Refunded {points_to_refund:.2f} points for {failed_count} failed items in batch",
                                metadata={
                                    "batch_id": str(batch_id),
                                    "failed_items": failed_count,
                                    "completed_items": completed_count
                                }
                            )
                            db.add(refund_transaction)
                            
                            logger.info(
                                "Refunded points for failed batch items",
                                batch_id=batch_id,
                                points_refunded=points_to_refund,
                                user_id=str(user.id)
                            )
                    
                    logger.info(
                        "Batch processing complete with failures",
                        batch_id=batch_id,
                        status=batch_job.status,
                        completed=completed_count,
                        failed=failed_count,
                        total=batch_job.total_jobs,
                        points_refunded=points_to_refund
                    )
            
            db.commit()
            
            # Calculate progress
            progress = ((batch_job.completed_jobs + batch_job.failed_jobs) / batch_job.total_jobs * 100) if batch_job and batch_job.total_jobs > 0 else 0
            
            # Publish failure with progress
            redis_client.publish(
                f"batch:{batch_id}:progress",
                json.dumps({
                    "event": "failed",
                    "job_id": job_id,
                    "error": str(e),
                    "progress": progress,
                    "completed": batch_job.completed_jobs if batch_job else 0,
                    "failed": batch_job.failed_jobs if batch_job else 0,
                    "total": batch_job.total_jobs if batch_job else 0,
                    "timestamp": time.time()
                })
            )
            
            raise


async def _process_icon_extraction(image_data: bytes) -> Dict[str, Any]:
    """
    Process icon extraction using local AI models via OptimizedIconExtractor
    """
    from app.services.optimized_icon_extractor import OptimizedIconExtractor
    
    start_time = time.time()
    
    try:
        # Load image
        image = Image.open(io.BytesIO(image_data))
        
        # Initialize the icon extractor
        extractor = OptimizedIconExtractor()
        
        # Process with OptimizedIconExtractor
        options = {
            'quality': 'balanced',
            'grid_rows': 2,
            'grid_cols': 2,
            'mode': 'icon'
        }
        
        # Extract icons using parallel processing
        extraction_result = await extractor.extract_icons_parallel(
            image=image,
            options=options
        )
        
        # Get the processed result
        output_buffer = io.BytesIO()
        
        if extraction_result.get('icons') and len(extraction_result['icons']) > 0:
            # Get the first icon or combine them as needed
            first_icon = extraction_result['icons'][0]
            if 'image' in first_icon:
                first_icon['image'].save(output_buffer, format='PNG')
            else:
                # Fallback to original if no processed image
                if image.mode != 'RGBA':
                    image = image.convert('RGBA')
                image.save(output_buffer, format='PNG')
        else:
            # No icons extracted, return original with RGBA
            if image.mode != 'RGBA':
                image = image.convert('RGBA')
            image.save(output_buffer, format='PNG')
        
        output_data = output_buffer.getvalue()
        
        return {
            "output_data": output_data,
            "processing_time": time.time() - start_time,
            "model": "optimized_icon_extractor"
        }
        
    except Exception as e:
        logger.error(f"Icon extraction failed: {str(e)}")
        # Return original image on error
        image = Image.open(io.BytesIO(image_data))
        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        output_buffer = io.BytesIO()
        image.save(output_buffer, format='PNG')
        
        return {
            "output_data": output_buffer.getvalue(),
            "processing_time": time.time() - start_time,
            "model": "optimized_icon_extractor",
            "error": str(e)
        }


async def _process_portrait_removal(image_data: bytes) -> Dict[str, Any]:
    """
    Process portrait background removal using Runware API
    """
    from app.services.runware_batch_service import RunwareBatchService
    
    start_time = time.time()
    
    try:
        # Use Runware batch service for portrait removal
        runware_service = RunwareBatchService()
        
        # Process single image through Runware
        # The batch service can handle single items too
        results = await runware_service.process_background_removal_batch(
            [("temp_id", image_data)]  # Single item batch
        )
        
        if results and len(results) > 0 and results[0].success:
            output_data = results[0].image_data
            processing_time = results[0].processing_time or (time.time() - start_time)
        else:
            # Fallback to original image on error
            image = Image.open(io.BytesIO(image_data))
            if image.mode != 'RGBA':
                image = image.convert('RGBA')
            output_buffer = io.BytesIO()
            image.save(output_buffer, format='PNG')
            output_data = output_buffer.getvalue()
            processing_time = time.time() - start_time
        
        return {
            "output_data": output_data,
            "processing_time": processing_time,
            "model": "runware_portrait_removal"
        }
        
    except Exception as e:
        logger.error(f"Portrait removal failed: {str(e)}")
        # Return original image on error
        image = Image.open(io.BytesIO(image_data))
        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        output_buffer = io.BytesIO()
        image.save(output_buffer, format='PNG')
        
        return {
            "output_data": output_buffer.getvalue(),
            "processing_time": time.time() - start_time,
            "model": "runware_portrait_removal",
            "error": str(e)
        }


async def _process_object_segmentation(image_data: bytes) -> Dict[str, Any]:
    """
    Process object segmentation and background removal using Runware API
    """
    from app.services.runware_batch_service import RunwareBatchService
    
    start_time = time.time()
    
    try:
        # Use Runware batch service for object segmentation
        runware_service = RunwareBatchService()
        
        # Process single image through Runware
        results = await runware_service.process_background_removal_batch(
            [("temp_id", image_data)]  # Single item batch
        )
        
        if results and len(results) > 0 and results[0].success:
            output_data = results[0].image_data
            processing_time = results[0].processing_time or (time.time() - start_time)
        else:
            # Fallback to original image on error
            image = Image.open(io.BytesIO(image_data))
            if image.mode != 'RGBA':
                image = image.convert('RGBA')
            output_buffer = io.BytesIO()
            image.save(output_buffer, format='PNG')
            output_data = output_buffer.getvalue()
            processing_time = time.time() - start_time
        
        return {
            "output_data": output_data,
            "processing_time": processing_time,
            "model": "runware_object_segmentation"
        }
        
    except Exception as e:
        logger.error(f"Object segmentation failed: {str(e)}")
        # Return original image on error
        image = Image.open(io.BytesIO(image_data))
        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        output_buffer = io.BytesIO()
        image.save(output_buffer, format='PNG')
        
        return {
            "output_data": output_buffer.getvalue(),
            "processing_time": time.time() - start_time,
            "model": "runware_object_segmentation",
            "error": str(e)
        }


@celery_app.task(name='batch.monitor_progress')
def monitor_batch_progress(batch_id: str):
    """
    Monitor batch progress and send updates
    """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        loop.run_until_complete(_monitor_batch_progress_async(batch_id))
    finally:
        loop.close()


async def _monitor_batch_progress_async(batch_id: str):
    """
    Async implementation of batch progress monitoring
    """
    with next(get_sync_db()) as db:
        batch_service = BatchService()
        redis_client = await get_redis()
        
        while True:
            # Get batch status
            status = await batch_service.get_batch_status(db, batch_id)
            
            # Publish status update
            await redis_client.publish(
                f"batch:{batch_id}:status",
                json.dumps({
                    "event": "status_update",
                    "batch_id": batch_id,
                    "completed": status.completed_jobs,
                    "failed": status.failed_jobs,
                    "total": status.total_jobs,
                    "progress": status.progress,
                    "status": status.status.value,
                    "timestamp": time.time()
                })
            )
            
            # Check if batch is complete
            if status.status in ["completed", "failed", "cancelled"]:
                break
            
            # Wait before next check
            await asyncio.sleep(2)


@celery_app.task(name='batch.cleanup_old_results')
def cleanup_old_batch_results():
    """
    Clean up old batch results to save storage
    """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        loop.run_until_complete(_cleanup_old_results_async())
    finally:
        loop.close()


async def _cleanup_old_results_async():
    """
    Async implementation of cleanup
    """
    from datetime import datetime, timedelta
    
    with next(get_sync_db()) as db:
        storage_service = get_storage_service()
        
        # Find batches older than 7 days
        cutoff_date = datetime.utcnow() - timedelta(days=7)
        
        old_batches = await db.execute(
            select(BatchJob).where(
                and_(
                    BatchJob.completed_at < cutoff_date,
                    BatchJob.status == "completed"
                )
            )
        )
        
        for batch in old_batches.scalars():
            # Delete result files from storage
            try:
                await storage_service.delete_prefix(f"batch/{batch.id}/results/")
                
                # Mark batch as cleaned
                batch.metadata = {
                    **batch.metadata,
                    "results_cleaned": True,
                    "cleaned_at": datetime.utcnow().isoformat()
                }
                
                logger.info(
                    "Cleaned up batch results",
                    batch_id=str(batch.id),
                    age_days=(datetime.utcnow() - batch.completed_at).days
                )
            except Exception as e:
                logger.error(
                    "Failed to clean batch results",
                    batch_id=str(batch.id),
                    error=str(e)
                )
        
        await db.commit()


# Schedule periodic tasks
from celery.schedules import crontab

celery_app.conf.beat_schedule.update({
    'cleanup-old-batch-results': {
        'task': 'batch.cleanup_old_results',
        'schedule': crontab(hour=2, minute=0),  # Run daily at 2 AM
    },
})