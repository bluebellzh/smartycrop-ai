"""
Stateless processing tasks for Celery
"""
import json
import pickle
from typing import Dict, Any, Optional

import redis.asyncio as redis
from celery import current_task
from celery.exceptions import Retry

from worker.celery_app import celery_app, async_context
from app.core.config import get_settings
from app.core.logging import get_logger
from app.services.stateless_processing import StatelessProcessingService

settings = get_settings()
logger = get_logger(__name__)


@celery_app.task(bind=True, max_retries=3)
def process_stateless_job(
    self,
    job_id: str,
    file_data: bytes,
    mode: str,
    options: Dict[str, Any],
    websocket_updates: bool = True
):
    """
    Process a stateless extraction job
    
    Args:
        job_id: Unique job identifier
        file_data: Raw image data
        mode: Processing mode (icon, portrait, object)
        options: Processing options
        websocket_updates: Whether to send WebSocket updates
    """
    try:
        with async_context() as loop:
            # Create progress callback
            async def progress_callback(progress: int, message: str):
                if websocket_updates:
                    # Send WebSocket update
                    await send_websocket_update(job_id, {
                        "job_id": job_id,
                        "status": "processing",
                        "progress": progress,
                        "stage": message
                    })
                
                # Update Celery task state
                current_task.update_state(
                    state="PROGRESS",
                    meta={
                        "progress": progress,
                        "message": message,
                        "job_id": job_id
                    }
                )
            
            # Process the image
            async with StatelessProcessingService() as service:
                results = await service.process_image(
                    file_data=file_data,
                    mode=mode,
                    options=options,
                    progress_callback=progress_callback
                )
            
            # Store results in Redis cache
            redis_client = redis.from_url(settings.redis_url)
            await redis_client.setex(
                f"results:{job_id}",
                settings.cache_ttl,
                pickle.dumps(results)
            )
            await redis_client.close()
            
            # Send completion notification
            if websocket_updates:
                await send_websocket_update(job_id, {
                    "job_id": job_id,
                    "status": "completed",
                    "progress": 100,
                    "stage": "Processing complete!"
                })
            
            logger.info(f"Completed stateless processing job {job_id}")
            
            return {
                "job_id": job_id,
                "status": "completed",
                "results_cached": True,
                "mode": mode
            }
            
    except Exception as e:
        logger.error(f"Failed to process stateless job {job_id}: {e}")
        
        # Send failure notification
        if websocket_updates:
            loop.run_until_complete(send_websocket_update(job_id, {
                "job_id": job_id,
                "status": "failed",
                "progress": 0,
                "stage": f"Processing failed: {str(e)}"
            }))
        
        # Retry on failure
        if self.request.retries < self.max_retries:
            raise self.retry(exc=e, countdown=60)
        
        # Final failure
        raise e


@celery_app.task(bind=True, max_retries=3)
def apply_background_stateless(
    self,
    job_id: str,
    original_job_id: str,
    background_config: Dict[str, Any]
):
    """
    Apply background to a stateless processing result
    
    Args:
        job_id: New job identifier
        original_job_id: Original job identifier
        background_config: Background configuration
    """
    try:
        with async_context() as loop:
            # Get original results
            redis_client = redis.from_url(settings.redis_url)
            cached_result = await redis_client.get(f"results:{original_job_id}")
            
            if not cached_result:
                raise ValueError(f"Original job results not found: {original_job_id}")
            
            results = pickle.loads(cached_result)
            
            # Apply background to all processed images
            async with StatelessProcessingService() as service:
                new_results = {
                    "mode": results["mode"],
                    "files": {},
                    "metadata": results.get("metadata", {})
                }
                
                for filename, file_data in results.get("files", {}).items():
                    if filename.endswith(".png"):
                        processed_data = await service._apply_background(
                            file_data, background_config
                        )
                        new_results["files"][filename] = processed_data
                
                # Cache new results
                await redis_client.setex(
                    f"results:{job_id}",
                    settings.cache_ttl,
                    pickle.dumps(new_results)
                )
            
            await redis_client.close()
            
            logger.info(f"Applied background to job {original_job_id}, created new job {job_id}")
            
            return {
                "job_id": job_id,
                "original_job_id": original_job_id,
                "status": "completed",
                "background_applied": True
            }
            
    except Exception as e:
        logger.error(f"Failed to apply background for job {job_id}: {e}")
        
        # Retry on failure
        if self.request.retries < self.max_retries:
            raise self.retry(exc=e, countdown=60)
        
        raise e


@celery_app.task
def cleanup_expired_stateless_results():
    """
    Clean up expired results from Redis cache
    
    This task runs periodically to remove expired job results
    """
    try:
        with async_context() as loop:
            redis_client = redis.from_url(settings.redis_url)
            
            # Get all result keys
            pattern = "results:*"
            keys = await redis_client.keys(pattern)
            
            cleaned_count = 0
            for key in keys:
                # Check if key exists and get TTL
                ttl = await redis_client.ttl(key)
                
                # If TTL is -1, the key has no expiration, which shouldn't happen
                # If TTL is -2, the key doesn't exist
                if ttl == -1:
                    # Set expiration for keys without TTL
                    await redis_client.expire(key, settings.cache_ttl)
                    logger.warning(f"Set expiration for key without TTL: {key}")
                elif ttl == -2:
                    # Key doesn't exist, skip
                    continue
                elif ttl <= 0:
                    # Key should be expired but still exists, force delete
                    await redis_client.delete(key)
                    cleaned_count += 1
            
            await redis_client.close()
            
            if cleaned_count > 0:
                logger.info(f"Cleaned up {cleaned_count} expired stateless results")
            
            return {
                "cleaned_count": cleaned_count,
                "total_keys": len(keys)
            }
            
    except Exception as e:
        logger.error(f"Failed to cleanup expired stateless results: {e}")
        raise e


async def send_websocket_update(job_id: str, message: Dict[str, Any]):
    """
    Send WebSocket update for job progress
    
    Args:
        job_id: Job identifier
        message: Message to send
    """
    try:
        # In a real implementation, you'd send to WebSocket connections
        # For now, we'll just log the update
        logger.info(f"WebSocket update for job {job_id}: {message}")
        
        # You could implement actual WebSocket sending here
        # by maintaining a registry of active connections
        
    except Exception as e:
        logger.error(f"Failed to send WebSocket update: {e}")


# Add stateless tasks to Celery app includes
celery_app.conf.include.append("worker.tasks.stateless_processing")

# Update task routes for stateless processing
celery_app.conf.task_routes.update({
    "worker.tasks.stateless_processing.*": {"queue": "stateless"},
})

# Update beat schedule for cleanup
celery_app.conf.beat_schedule.update({
    "cleanup-expired-stateless-results": {
        "task": "worker.tasks.stateless_processing.cleanup_expired_stateless_results",
        "schedule": 600.0,  # Every 10 minutes
    },
})