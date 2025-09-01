"""
Synchronous batch extraction task implementation
"""
import json
import time
import traceback
from typing import Dict, Any
from datetime import datetime
import requests

from celery import Task
from app.core.sync_database import get_sync_db
from app.core.sync_redis import get_sync_redis
from app.models.database import BatchJobItem, ExtractionJob, BatchJob
from app.services.storage import get_storage_service
from worker.celery_app import celery_app
import structlog

logger = structlog.get_logger()


class BatchExtractionTask(Task):
    """Base task class for batch extraction with proper error handling"""
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        """Handle task failure"""
        batch_id = args[0] if args else None
        job_id = args[1] if len(args) > 1 else None
        
        logger.error(
            "Batch extraction task failed",
            task_id=task_id,
            batch_id=batch_id,
            job_id=job_id,
            error=str(exc),
            traceback=str(einfo)
        )
        
        # Update batch item status to failed
        if batch_id and job_id:
            with next(get_sync_db()) as db:
                batch_item = db.query(BatchJobItem).filter(
                    BatchJobItem.batch_id == batch_id,
                    BatchJobItem.job_id == job_id
                ).first()
                
                if batch_item:
                    batch_item.status = "failed"
                    batch_item.error_message = str(exc)
                    batch_item.completed_at = datetime.utcnow()
                    db.commit()


@celery_app.task(
    base=BatchExtractionTask,
    name='batch.process_item',
    bind=True,
    max_retries=3,
    default_retry_delay=60
)
def process_batch_item(self, batch_id: str, job_id: str) -> Dict[str, Any]:
    """
    Process a single batch item (synchronous version)
    """
    start_time = time.time()
    result = {
        "batch_id": batch_id,
        "job_id": job_id,
        "status": "pending",
        "result_url": None,
        "error": None,
        "processing_time": 0
    }
    
    with next(get_sync_db()) as db:
        try:
            # Get services
            storage_service = get_storage_service()
            redis_client = get_sync_redis()
            
            # Get the extraction job
            job = db.query(ExtractionJob).filter(
                ExtractionJob.id == job_id
            ).first()
            
            if not job:
                raise ValueError(f"Job {job_id} not found")
            
            # Get batch item
            batch_item = db.query(BatchJobItem).filter(
                BatchJobItem.batch_id == batch_id,
                BatchJobItem.job_id == job_id
            ).first()
            
            if not batch_item:
                raise ValueError(f"Batch item not found: batch_id={batch_id}, job_id={job_id}")
            
            # Update status to processing
            batch_item.status = "processing"
            batch_item.started_at = datetime.utcnow()
            job.status = "processing"
            job.started_at = datetime.utcnow()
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
            
            # Get the image data
            image_key = job.image_key or job.original_file_key
            if not image_key:
                raise ValueError("No image key found for job")
            
            # Download the image from storage
            logger.info(f"Downloading image from storage: {image_key}")
            
            # Use asyncio to run the async download in sync context
            import asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                image_data = loop.run_until_complete(
                    storage_service.download_file(image_key)
                )
            finally:
                loop.close()
            
            if not image_data:
                raise ValueError(f"Failed to download image: {image_key}")
            
            # Process the image based on mode
            mode = str(job.mode).split('.')[-1].lower() if job.mode else "icon_extraction"
            
            # For now, we'll do a simple mock processing
            # In production, this would call the actual AI processing
            logger.info(f"Processing image with mode: {mode}")
            
            # Mock processing - in real implementation, call the actual extractor
            processing_time = 2.0  # Simulate processing time
            time.sleep(processing_time)
            
            # For testing, just use the original image as the result
            result_data = image_data
            
            # Upload the result
            result_key = f"batch/{batch_id}/results/{job_id}.png"
            
            # Upload result using asyncio
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result_url = loop.run_until_complete(
                    storage_service.upload_file_content(
                        result_data,
                        result_key,
                        "image/png"
                    )
                )
            finally:
                loop.close()
            
            # Update job and batch item status
            job.status = "completed"
            job.completed_at = datetime.utcnow()
            job.processed_file_key = result_key
            job.processing_time_ms = int(processing_time * 1000)
            
            batch_item.status = "completed"
            batch_item.completed_at = datetime.utcnow()
            batch_item.result_url = result_url or result_key
            batch_item.processing_time = processing_time
            
            # Update batch completed count
            batch = db.query(BatchJob).filter(
                BatchJob.id == batch_id
            ).first()
            
            if batch:
                batch.completed_jobs = db.query(BatchJobItem).filter(
                    BatchJobItem.batch_id == batch_id,
                    BatchJobItem.status == "completed"
                ).count()
                
                batch.failed_jobs = db.query(BatchJobItem).filter(
                    BatchJobItem.batch_id == batch_id,
                    BatchJobItem.status == "failed"
                ).count()
                
                # Check if batch is complete
                if batch.completed_jobs + batch.failed_jobs >= batch.total_jobs:
                    batch.status = "completed"
                    batch.completed_at = datetime.utcnow()
            
            db.commit()
            
            # Publish completion event
            redis_client.publish(
                f"batch:{batch_id}:progress",
                json.dumps({
                    "event": "completed",
                    "job_id": job_id,
                    "result_url": result_url or result_key,
                    "timestamp": time.time()
                })
            )
            
            logger.info(
                "Batch item processed successfully",
                batch_id=batch_id,
                job_id=job_id,
                processing_time=processing_time
            )
            
            result.update({
                "status": "completed",
                "result_url": result_url or result_key,
                "processing_time": processing_time
            })
            
        except Exception as e:
            # Handle error
            error_msg = str(e)
            logger.error(
                "Batch item processing failed",
                batch_id=batch_id,
                job_id=job_id,
                error=error_msg,
                traceback=traceback.format_exc()
            )
            
            # Update status to failed
            if 'batch_item' in locals():
                batch_item.status = "failed"
                batch_item.error_message = error_msg
                batch_item.completed_at = datetime.utcnow()
            
            if 'job' in locals():
                job.status = "failed"
                job.error_message = error_msg
                job.completed_at = datetime.utcnow()
            
            # Update batch failed count
            batch = db.query(BatchJob).filter(
                BatchJob.id == batch_id
            ).first()
            
            if batch:
                batch.failed_jobs = db.query(BatchJobItem).filter(
                    BatchJobItem.batch_id == batch_id,
                    BatchJobItem.status == "failed"
                ).count()
            
            db.commit()
            
            # Publish failure event
            if 'redis_client' in locals():
                redis_client.publish(
                    f"batch:{batch_id}:progress",
                    json.dumps({
                        "event": "failed",
                        "job_id": job_id,
                        "error": error_msg,
                        "timestamp": time.time()
                    })
                )
            
            result.update({
                "status": "failed",
                "error": error_msg
            })
            
            # Retry the task if retries are available
            if self.request.retries < self.max_retries:
                raise self.retry(exc=e, countdown=60)
        
        finally:
            result["processing_time"] = time.time() - start_time
    
    return result