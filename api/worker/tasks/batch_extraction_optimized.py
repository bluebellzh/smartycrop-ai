"""
Optimized batch extraction worker using Runware's native batch API
"""
import asyncio
import time
import json
from typing import Dict, Any, List, Optional, Tuple
import structlog
from celery import Task
import traceback
from datetime import datetime

from sqlalchemy import select, and_
from worker.celery_app import celery_app
from app.models.database import BatchJob, BatchJobItem, ExtractionJob, User
from app.models.schemas import JobStatus
from app.services.storage import get_storage_service
from app.services.runware_batch_service import get_runware_batch_service
from app.core.redis import get_redis
from app.core.sync_database import get_sync_db
from app.core.config import get_settings
from app.services.batch_service import BatchService

logger = structlog.get_logger()
settings = get_settings()


class OptimizedBatchExtractionTask(Task):
    """
    Optimized Celery task for batch extraction using Runware batch API
    """
    
    autoretry_for = (Exception,)
    retry_kwargs = {'max_retries': 3, 'countdown': 5}
    retry_backoff = True
    retry_jitter = True
    
    def __init__(self):
        super().__init__()
        self.storage_service = None
        self.runware_batch_service = None
        self.batch_service = None
        self.redis_client = None
    
    def _init_services(self):
        """Initialize services if not already done"""
        if not self.storage_service:
            self.storage_service = get_storage_service()
        if not self.runware_batch_service:
            self.runware_batch_service = get_runware_batch_service()
        if not self.batch_service:
            self.batch_service = BatchService()
    
    async def _get_redis(self):
        """Get Redis client for progress updates"""
        if not self.redis_client:
            self.redis_client = await get_redis()
        return self.redis_client


@celery_app.task(
    base=OptimizedBatchExtractionTask,
    name='batch.process_optimized',
    queue='batch_processing',
    time_limit=600,  # 10 minutes for batch
    soft_time_limit=540  # 9 minutes soft limit
)
def process_batch_optimized(batch_id: str, mode: str = "portrait") -> Dict[str, Any]:
    """
    Process entire batch using Runware's batch API for portrait/object extraction
    
    Args:
        batch_id: Batch job ID
        mode: Extraction mode (portrait, object)
    
    Returns:
        Batch processing result
    """
    start_time = time.time()
    result = {
        "batch_id": batch_id,
        "mode": mode,
        "status": "failed",
        "processed": 0,
        "successful": 0,
        "failed": 0,
        "error": None,
        "processing_time": 0
    }
    
    try:
        # Run async processing in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            async_result = loop.run_until_complete(
                _process_batch_optimized_async(batch_id, mode)
            )
            result.update(async_result)
        finally:
            loop.close()
        
    except Exception as e:
        logger.error(
            "Optimized batch processing failed",
            batch_id=batch_id,
            mode=mode,
            error=str(e),
            traceback=traceback.format_exc()
        )
        result["error"] = str(e)
    
    finally:
        result["processing_time"] = time.time() - start_time
        
    return result


async def _process_batch_optimized_async(batch_id: str, mode: str) -> Dict[str, Any]:
    """
    Async implementation of optimized batch processing
    """
    from app.core.database import AsyncSessionLocal
    from app.core.redis import get_redis
    from sqlalchemy import select, and_
    from uuid import UUID
    
    async with AsyncSessionLocal() as db:
        try:
            # Initialize services
            storage_service = get_storage_service()
            runware_batch_service = get_runware_batch_service()
            batch_service = BatchService()
            
            # Try to get Redis, but continue if not available
            try:
                redis_client = await get_redis()
                redis_is_async = True
            except RuntimeError:
                # Redis not initialized in worker context, use sync version
                from app.core.sync_redis import get_sync_redis
                redis_client = get_sync_redis()
                redis_is_async = False
            
            # Helper function for redis publish
            async def publish_redis(channel: str, data: str):
                if redis_is_async:
                    await publish_redis(channel, data)
                else:
                    redis_client.publish(channel, data)
            
            # Get batch job
            result = await db.execute(
                select(BatchJob).where(BatchJob.id == UUID(batch_id))
            )
            batch_job = result.scalar_one_or_none()
            if not batch_job:
                raise ValueError(f"Batch {batch_id} not found")
            
            # Get all pending/queued items in batch
            items_result = await db.execute(
                select(BatchJobItem).where(
                    and_(
                        BatchJobItem.batch_id == UUID(batch_id),
                        BatchJobItem.status.in_(["pending", "queued", "failed"])
                    )
                )
            )
            items = items_result.scalars().all()
            
            if not items:
                return {
                    "status": "completed",
                    "processed": 0,
                    "successful": 0,
                    "failed": 0,
                    "message": "No items to process"
                }
            
            logger.info(f"Processing {len(items)} items in batch {batch_id}")
            
            # Calculate optimal batch size based on priority
            if batch_job.user_id:
                user_result = await db.execute(
                    select(User).where(User.id == batch_job.user_id)
                )
                user = user_result.scalar_one_or_none()
                # Check if user has premium subscription
                priority = "high" if user and hasattr(user, 'subscription_tier') and user.subscription_tier == "premium" else "normal"
            else:
                user = None
                priority = "normal"
            
            optimal_batch_size = runware_batch_service.calculate_optimal_batch_size(
                len(items), priority
            )
            
            logger.info(
                f"Using batch size {optimal_batch_size} for {len(items)} items",
                priority=priority
            )
            
            # Process in chunks
            processed = 0
            successful = 0
            failed = 0
            
            for chunk_start in range(0, len(items), optimal_batch_size):
                chunk_end = min(chunk_start + optimal_batch_size, len(items))
                chunk_items = items[chunk_start:chunk_end]
                
                logger.info(
                    f"Processing chunk {chunk_start//optimal_batch_size + 1}",
                    size=len(chunk_items),
                    batch_id=batch_id
                )
                
                # Prepare images for batch processing
                images_to_process = []
                item_mapping = {}  # Map job_id to item
                
                for item in chunk_items:
                    job = await db.get(ExtractionJob, item.job_id)
                    if not job:
                        logger.error(f"Job {item.job_id} not found")
                        continue
                    
                    # Download image
                    if job.image_key:
                        image_data = await storage_service.download_file(job.image_key)
                    elif job.image_url:
                        # Download from URL
                        import httpx
                        async with httpx.AsyncClient() as client:
                            response = await client.get(job.image_url)
                            image_data = response.content
                    else:
                        logger.error(f"No image source for job {job.id}")
                        continue
                    
                    images_to_process.append((str(job.id), image_data))
                    item_mapping[str(job.id)] = item
                
                if not images_to_process:
                    logger.warning("No valid images in chunk")
                    continue
                
                # Update items to processing status
                for item in chunk_items:
                    item.status = "processing"
                    item.started_at = datetime.utcnow()
                await db.commit()
                
                # Publish batch progress update
                # Check if redis_client is async or sync
                progress_data = json.dumps({
                    "event": "chunk_processing",
                    "chunk": chunk_start // optimal_batch_size + 1,
                    "total_chunks": (len(items) + optimal_batch_size - 1) // optimal_batch_size,
                    "chunk_size": len(chunk_items),
                    "timestamp": time.time()
                })
                
                if asyncio.iscoroutinefunction(redis_client.publish):
                    await publish_redis(f"batch:{batch_id}:progress", progress_data)
                else:
                    redis_client.publish(f"batch:{batch_id}:progress", progress_data)
                
                # Process chunk based on mode
                if mode in ["style", "style_generation", "style_transformation"]:
                    # Style generation mode (e.g., real estate enhancement)
                    metadata = batch_job.job_metadata or {}
                    
                    # Model and prompts must be explicitly provided by the caller
                    model_override = metadata.get("model_override")
                    if not model_override:
                        raise ValueError(f"Style mode requires 'model_override' in metadata for batch {batch_id}")
                    
                    positive_prompt = metadata.get("positive_prompt", "")
                    if not positive_prompt:
                        logger.warning(f"No positive_prompt provided for style generation in batch {batch_id}")
                    
                    negative_prompt = metadata.get("negative_prompt", "")
                    
                    # Prepare images for style generation
                    style_images = []
                    for image_id, image_data in images_to_process:
                        params = {}
                        if negative_prompt:
                            params["negativePrompt"] = negative_prompt
                        style_images.append((image_id, image_data, model_override, positive_prompt, params))
                    
                    logger.info(
                        f"Processing style generation with model {model_override}",
                        batch_id=batch_id,
                        prompt_length=len(positive_prompt)
                    )
                    
                    # Use Runware's style generation API
                    batch_results = await runware_batch_service.process_style_generation_batch(
                        style_images
                    )
                elif mode in ["portrait", "portrait_removal", "object", "object_segmentation"]:
                    # Use Runware batch background removal
                    batch_results = await runware_batch_service.process_background_removal_batch(
                        images_to_process
                    )
                else:
                    # For icon mode, use local extraction (already optimized)
                    batch_results = await _process_icon_extraction_batch(
                        images_to_process, storage_service
                    )
                
                # Process results
                for result in batch_results:
                    job_id = result.task_id
                    item = item_mapping.get(job_id)
                    
                    if not item:
                        logger.error(f"No item found for job {job_id}")
                        continue
                    
                    processed += 1
                    
                    if result.success and result.image_data:
                        # Save processed image
                        result_key = f"batch/{batch_id}/{job_id}_processed.png"
                        await storage_service.upload_data(
                            data=result.image_data,
                            key=result_key,
                            content_type="image/png"
                        )
                        
                        # Update job with result
                        job = await db.get(ExtractionJob, job_id)
                        if job:
                            job.status = JobStatus.COMPLETED.value
                            job.completed_at = datetime.utcnow()
                            # Store the direct storage URL
                            base_url = settings.api_base_url or "http://localhost:8000"
                            job.result_url = f"{base_url}/api/v1/storage/local/{result_key}"
                            job.processing_time = result.processing_time
                            
                            # Store cost if available
                            if result.cost > 0:
                                job.processing_cost = result.cost
                        
                        # Update item status
                        item.status = "completed"
                        item.completed_at = datetime.utcnow()
                        item.result_url = job.result_url if job else f"{base_url}/api/v1/storage/local/{result_key}"
                        
                        successful += 1
                        
                        # Publish individual completion
                        await publish_redis(
                            f"batch:{batch_id}:progress",
                            json.dumps({
                                "event": "item_completed",
                                "job_id": job_id,
                                "progress": (processed / len(items)) * 100,
                                "timestamp": time.time()
                            })
                        )
                    else:
                        # Handle failure
                        job = await db.get(ExtractionJob, job_id)
                        if job:
                            job.status = JobStatus.FAILED.value
                            job.error_message = result.error or "Processing failed"
                        
                        item.status = "failed"
                        item.error_message = result.error
                        
                        failed += 1
                        
                        # Publish failure
                        await publish_redis(
                            f"batch:{batch_id}:progress",
                            json.dumps({
                                "event": "item_failed",
                                "job_id": job_id,
                                "error": result.error,
                                "progress": (processed / len(items)) * 100,
                                "timestamp": time.time()
                            })
                        )
                
                # Commit chunk results
                await db.commit()
                
                # Update batch job statistics
                batch_job.completed_jobs = successful
                batch_job.failed_jobs = failed
                # Calculate progress (don't set on model as column doesn't exist)
                progress = (processed / batch_job.total_jobs) * 100 if batch_job.total_jobs > 0 else 0
                
                # Calculate and update points used based on reserved points
                # Points were already reserved, so we calculate how many were actually used
                if batch_job.total_jobs > 0:
                    points_per_image = batch_job.points_reserved / batch_job.total_jobs
                    batch_job.points_used = successful * points_per_image
                else:
                    batch_job.points_used = 0
                
                if processed >= batch_job.total_jobs:
                    batch_job.status = "completed" if failed == 0 else "failed"
                    batch_job.completed_at = datetime.utcnow()
                    
                    # Refund unused points for failed items
                    points_to_refund = batch_job.points_reserved - batch_job.points_used
                    if points_to_refund > 0:
                        from app.models.database import PointsTransaction
                        user_result = await db.execute(
                            select(User).where(User.id == batch_job.user_id)
                        )
                        user = user_result.scalar_one_or_none()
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
                                description=f"Refunded {points_to_refund:.2f} points for {failed} failed items in batch",
                                metadata={
                                    "batch_id": str(batch_id),
                                    "failed_items": failed,
                                    "completed_items": successful
                                }
                            )
                            db.add(refund_transaction)
                            
                            logger.info(
                                "Refunded points for failed batch items",
                                batch_id=batch_id,
                                points_refunded=points_to_refund,
                                user_id=str(user.id)
                            )
                
                await db.commit()
                
                # Publish chunk completion
                await publish_redis(
                    f"batch:{batch_id}:progress",
                    json.dumps({
                        "event": "chunk_completed",
                        "chunk": chunk_start // optimal_batch_size + 1,
                        "successful": successful,
                        "failed": failed,
                        "progress": progress,
                        "timestamp": time.time()
                    })
                )
            
            # Final status update
            final_status = "completed" if failed == 0 else "failed"
            
            return {
                "status": final_status,
                "processed": processed,
                "successful": successful,
                "failed": failed,
                "batch_size_used": optimal_batch_size
            }
            
        except Exception as e:
            logger.error(
                "Batch processing error",
                batch_id=batch_id,
                error=str(e),
                traceback=traceback.format_exc()
            )
            
            # Update batch job as failed
            result = await db.execute(
                select(BatchJob).where(BatchJob.id == UUID(batch_id))
            )
            batch_job = result.scalar_one_or_none()
            if batch_job:
                batch_job.status = "failed"
                batch_job.error_message = str(e)
                await db.commit()
            
            raise


async def _process_icon_extraction_batch(
    images: List[Tuple[str, bytes]], 
    storage_service
) -> List:
    """
    Process icon extraction using local AI models (already optimized)
    Uses OptimizedIconExtractor for real AI-powered background removal
    """
    from app.services.optimized_icon_extractor import OptimizedIconExtractor
    from app.services.runware_batch_service import BatchResult
    from PIL import Image
    import io
    import time
    
    # Initialize the icon extractor with balanced quality by default
    extractor = OptimizedIconExtractor()
    results = []
    
    for job_id, image_data in images:
        try:
            start_time = time.time()
            
            # Convert bytes to PIL Image
            image = Image.open(io.BytesIO(image_data))
            
            # Process with OptimizedIconExtractor
            # For icon mode, we extract multiple icons from a grid
            # Using default options for simplicity (can be customized later)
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
            
            # For batch processing, we'll return the full processed image
            # The extraction_result contains individual icons, but for compatibility
            # with the batch system, we'll return the processed full image
            if extraction_result.get('icons'):
                # Get the first icon as the main result (or combine them)
                # For now, returning the original with transparency applied
                output = io.BytesIO()
                
                # If we have extracted icons, create a composite or return first
                icons = extraction_result.get('icons', [])
                if icons and len(icons) > 0:
                    first_icon = icons[0]
                    if 'image' in first_icon:
                        # Save the processed icon image
                        first_icon['image'].save(output, format='PNG')
                        result_data = output.getvalue()
                    else:
                        # Fallback to original image
                        image.save(output, format='PNG')
                        result_data = output.getvalue()
                else:
                    # No icons extracted, return original
                    image.save(output, format='PNG')
                    result_data = output.getvalue()
                
                processing_time = time.time() - start_time
                
                results.append(BatchResult(
                    task_id=job_id,
                    success=True,
                    image_data=result_data,
                    processing_time=processing_time
                ))
            else:
                # No icons extracted
                results.append(BatchResult(
                    task_id=job_id,
                    success=False,
                    error="No icons could be extracted from the image"
                ))
                
        except Exception as e:
            logger.error(f"Icon extraction failed for job {job_id}: {str(e)}")
            results.append(BatchResult(
                task_id=job_id,
                success=False,
                error=str(e)
            ))
    
    return results


@celery_app.task(
    base=OptimizedBatchExtractionTask,
    name='batch.process_with_style',
    queue='batch_processing',
    time_limit=900,  # 15 minutes for two-phase
    soft_time_limit=840  # 14 minutes soft limit
)
def process_batch_with_style(
    batch_id: str,
    style_model: str,
    style_prompt: str,
    style_params: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Process batch with background removal and style generation (two-phase pipeline)
    
    Args:
        batch_id: Batch job ID
        style_model: Model to use for style generation
        style_prompt: Prompt for style generation
        style_params: Additional style parameters
    
    Returns:
        Processing result
    """
    start_time = time.time()
    
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            result = loop.run_until_complete(
                _process_batch_with_style_async(
                    batch_id, style_model, style_prompt, style_params
                )
            )
            return result
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(
            "Two-phase batch processing failed",
            batch_id=batch_id,
            error=str(e),
            traceback=traceback.format_exc()
        )
        return {
            "batch_id": batch_id,
            "status": "failed",
            "error": str(e),
            "processing_time": time.time() - start_time
        }


async def _process_batch_with_style_async(
    batch_id: str,
    style_model: str,
    style_prompt: str,
    style_params: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Async implementation of two-phase pipeline
    """
    with next(get_sync_db()) as db:
        try:
            # Initialize services
            storage_service = get_storage_service()
            runware_batch_service = get_runware_batch_service()
            redis_client = await get_redis()
            
            # Get batch job and items
            batch_job = await db.get(BatchJob, batch_id)
            if not batch_job:
                raise ValueError(f"Batch {batch_id} not found")
            
            items = await db.execute(
                select(BatchJobItem).where(
                    BatchJobItem.batch_id == batch_id
                )
            )
            items = items.scalars().all()
            
            # Prepare images
            images_to_process = []
            for item in items:
                job = await db.get(ExtractionJob, item.job_id)
                if job and job.image_key:
                    image_data = await storage_service.download_file(job.image_key)
                    images_to_process.append((str(job.id), image_data))
            
            # Calculate batch size
            optimal_batch_size = runware_batch_service.calculate_optimal_batch_size(
                len(images_to_process), "normal"
            )
            
            processed = 0
            successful = 0
            failed = 0
            
            # Process in chunks with two-phase pipeline
            for chunk_start in range(0, len(images_to_process), optimal_batch_size):
                chunk_end = min(chunk_start + optimal_batch_size, len(images_to_process))
                chunk_images = images_to_process[chunk_start:chunk_end]
                
                # Publish phase 1 start
                await publish_redis(
                    f"batch:{batch_id}:progress",
                    json.dumps({
                        "event": "phase1_start",
                        "phase": "background_removal",
                        "chunk": chunk_start // optimal_batch_size + 1,
                        "timestamp": time.time()
                    })
                )
                
                # Run two-phase pipeline
                results = await runware_batch_service.process_two_phase_pipeline(
                    chunk_images,
                    style_model,
                    style_prompt,
                    style_params or {}
                )
                
                # Process results
                for result in results:
                    processed += 1
                    if result.success:
                        successful += 1
                        
                        # Save styled image
                        result_key = f"batch/{batch_id}/{result.task_id}_styled.png"
                        await storage_service.upload_data(
                            data=result.image_data,
                            key=result_key,
                            content_type="image/png"
                        )
                        
                        # Update job
                        job = await db.get(ExtractionJob, result.task_id)
                        if job:
                            job.status = JobStatus.COMPLETED.value
                            # Store the direct storage URL
                            base_url = settings.api_base_url or "http://localhost:8000"
                            job.result_url = f"{base_url}/api/v1/storage/local/{result_key}"
                            job.completed_at = datetime.utcnow()
                    else:
                        failed += 1
                
                # Update progress
                batch_job.completed_jobs = successful
                batch_job.failed_jobs = failed
                # Calculate progress (don't set on model as column doesn't exist)
                progress = (processed / len(images_to_process)) * 100 if len(images_to_process) > 0 else 0
                await db.commit()
                
                # Publish phase completion
                await publish_redis(
                    f"batch:{batch_id}:progress",
                    json.dumps({
                        "event": "chunk_styled",
                        "successful": successful,
                        "failed": failed,
                        "progress": progress,
                        "timestamp": time.time()
                    })
                )
            
            # Final update
            batch_job.status = "completed" if failed == 0 else "failed"
            batch_job.completed_at = datetime.utcnow()
            await db.commit()
            
            return {
                "batch_id": batch_id,
                "status": batch_job.status,
                "processed": processed,
                "successful": successful,
                "failed": failed
            }
            
        except Exception as e:
            logger.error(f"Two-phase pipeline error: {e}")
            raise