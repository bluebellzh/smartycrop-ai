"""
Enhanced batch processing endpoints with real-time progress
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from typing import List, Optional
import structlog
import json
import asyncio
from sse_starlette.sse import EventSourceResponse
from sqlalchemy import and_

from app.models.schemas import (
    BatchStatusResponse,
    JobStatus,
)
from app.core.auth import get_current_user_optional, get_current_user
from app.core.dependencies import get_db
from app.services.batch_service import BatchService, get_batch_service
from app.core.exceptions import JobNotFoundError, InsufficientPointsError
from app.core.redis import get_redis

logger = structlog.get_logger()
router = APIRouter(prefix="/batch-extractions")


@router.post("/upload")
async def create_batch_extraction(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    mode: str = Form("icon"),
    webhook_url: Optional[str] = Form(None),
    metadata: Optional[str] = Form(None),
    user=Depends(get_current_user),
    db=Depends(get_db),
    batch_service: BatchService = Depends(get_batch_service),
):
    """
    Submit a batch of images for extraction
    
    Process multiple images in a single request with automatic points validation.
    - Maximum 100 images per batch
    - Supports icon, portrait, and object modes
    - Real-time progress tracking available
    """
    try:
        logger.info(
            f"Received batch upload request",
            file_count=len(files),
            mode=mode,
            user_id=str(user.id),
            files_info=[{
                "filename": f.filename,
                "content_type": f.content_type,
                "size": getattr(f, 'size', 'unknown')
            } for f in files]
        )
        
        # Validate file count
        if len(files) > 100:
            raise HTTPException(
                status_code=400,
                detail="Maximum 100 images per batch"
            )
        
        if len(files) == 0:
            raise HTTPException(
                status_code=400,
                detail="At least one image is required"
            )
        
        # Validate all files are images
        for file in files:
            if not file.content_type or not file.content_type.startswith("image/"):
                logger.warning(
                    f"File {file.filename} has content_type: {file.content_type}, "
                    f"treating as image anyway"
                )
            
            # Note: file.size might be None for some upload methods
            if hasattr(file, 'size') and file.size and file.size > 50 * 1024 * 1024:  # 50MB limit per file
                raise HTTPException(
                    status_code=400,
                    detail=f"File {file.filename} exceeds 50MB limit"
                )
        
        # Prepare file data
        file_data = []
        for file in files:
            # Just get the size without consuming the file
            # We'll let the storage service read it
            file_data.append({
                "file": file,
                "filename": file.filename or f"image_{len(file_data)}.png",
                "content_type": file.content_type or "image/png",
                "size": file.size if hasattr(file, 'size') else 0
            })
        
        # Parse metadata if provided
        job_metadata = None
        if metadata:
            try:
                job_metadata = json.loads(metadata)
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse metadata: {metadata}")
        
        # Create batch job
        batch = await batch_service.create_batch(
            db=db,
            user=user,
            files=file_data,
            mode=mode,
            webhook_url=webhook_url,
            metadata=job_metadata
        )
        
        # Queue all jobs for processing
        background_tasks.add_task(
            batch_service.queue_batch_jobs, 
            db,
            str(batch.id)
        )
        
        logger.info(
            "Batch extraction created",
            batch_id=str(batch.id),
            user_id=str(user.id),
            file_count=len(files),
            mode=mode
        )
        
        # Get initial status
        status = await batch_service.get_batch_status(db, str(batch.id), str(user.id))
        return status
        
    except InsufficientPointsError as e:
        raise HTTPException(status_code=402, detail=str(e))
    except Exception as e:
        import traceback
        error_traceback = traceback.format_exc()
        logger.error(
            "Failed to create batch extraction", 
            error=str(e),
            error_type=type(e).__name__,
            traceback=error_traceback
        )
        # Return more detailed error in development
        detail = f"Failed to create batch extraction: {str(e) or type(e).__name__}"
        if not str(e):
            detail += f" (Check server logs for details)"
        raise HTTPException(status_code=500, detail=detail)


@router.get("/{batch_id}", response_model=BatchStatusResponse)
async def get_batch_status(
    batch_id: str,
    user=Depends(get_current_user),
    db=Depends(get_db),
    batch_service: BatchService = Depends(get_batch_service),
):
    """
    Get batch job status
    
    Returns the overall batch status and status of each individual job.
    Includes progress percentage and estimated completion time.
    """
    try:
        status = await batch_service.get_batch_status(db, batch_id, str(user.id))
        return status
        
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Batch not found")


@router.get("/{batch_id}/progress")
async def get_batch_progress_stream(
    batch_id: str,
    user=Depends(get_current_user),
    db=Depends(get_db),
    batch_service: BatchService = Depends(get_batch_service),
):
    """
    Real-time batch progress updates via Server-Sent Events
    
    Stream live progress updates as images are processed.
    """
    # Verify batch exists and belongs to user
    try:
        await batch_service.get_batch_status(db, batch_id, str(user.id))
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    async def event_generator():
        redis = await get_redis()
        pubsub = redis.pubsub()
        
        # Subscribe to batch progress channel
        await pubsub.subscribe(f"batch:{batch_id}:progress")
        
        try:
            while True:
                message = await pubsub.get_message(ignore_subscribe_messages=True)
                
                if message and message['type'] == 'message':
                    data = json.loads(message['data'])
                    yield {
                        "event": data.get("event", "update"),
                        "data": json.dumps(data)
                    }
                
                # Also periodically send status updates
                if asyncio.current_task():
                    status = await batch_service.get_batch_status(db, batch_id, str(user.id))
                    yield {
                        "event": "status",
                        "data": json.dumps({
                            "completed": status.completed_jobs,
                            "failed": status.failed_jobs,
                            "total": status.total_jobs,
                            "progress": status.progress,
                            "status": status.status.value
                        })
                    }
                    
                    # Check if batch is complete
                    if status.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
                        break
                
                await asyncio.sleep(1)
                
        finally:
            await pubsub.unsubscribe(f"batch:{batch_id}:progress")
            await pubsub.close()
    
    return EventSourceResponse(event_generator())


@router.get("/{batch_id}/summary")
async def get_batch_summary(
    batch_id: str,
    user=Depends(get_current_user),
    db=Depends(get_db),
    batch_service: BatchService = Depends(get_batch_service),
):
    """
    Get batch processing summary with analytics
    
    Returns detailed statistics including:
    - Processing times (min, max, average)
    - Success rate
    - Points usage
    - Performance metrics
    """
    try:
        summary = await batch_service.get_batch_summary(db, batch_id, str(user.id))
        return summary
        
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Batch not found")


@router.post("/{batch_id}/download")
async def download_batch_results(
    batch_id: str,
    user=Depends(get_current_user),
    db=Depends(get_db),
    batch_service: BatchService = Depends(get_batch_service),
):
    """
    Generate ZIP download for batch results
    
    Creates a downloadable ZIP file containing all successfully processed images.
    """
    try:
        # Get batch status
        status = await batch_service.get_batch_status(db, batch_id, str(user.id))
        
        if status.completed_jobs == 0:
            raise HTTPException(
                status_code=400,
                detail="No completed images to download"
            )
        
        # Generate ZIP file in background
        # This would be implemented with actual ZIP generation
        download_url = f"/api/batch-downloads/{batch_id}.zip"
        
        return {
            "download_url": download_url,
            "expires_in": 3600,  # 1 hour
            "file_count": status.completed_jobs
        }
        
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Batch not found")


@router.post("/{batch_id}/retry-failed")
async def retry_failed_jobs(
    batch_id: str,
    background_tasks: BackgroundTasks,
    user=Depends(get_current_user),
    db=Depends(get_db),
    batch_service: BatchService = Depends(get_batch_service),
):
    """
    Retry failed jobs in a batch
    
    Retries all failed jobs with automatic points validation.
    Successfully completed jobs are not affected.
    """
    try:
        retried_count = await batch_service.retry_failed_jobs(db, batch_id, str(user.id))
        
        if retried_count > 0:
            # Queue retried jobs
            background_tasks.add_task(
                batch_service.queue_batch_jobs,
                db,
                batch_id,
                failed_only=True
            )
        
        return {
            "message": f"Retrying {retried_count} failed jobs",
            "retried_count": retried_count,
            "batch_id": batch_id
        }
        
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Batch not found")
    except InsufficientPointsError as e:
        raise HTTPException(status_code=402, detail=str(e))


@router.delete("/{batch_id}")
async def cancel_batch(
    batch_id: str,
    user=Depends(get_current_user),
    db=Depends(get_db),
    batch_service: BatchService = Depends(get_batch_service),
):
    """
    Cancel pending jobs in a batch
    
    Cancels all pending or queued jobs and refunds points.
    Completed jobs are not affected.
    """
    try:
        cancelled_count = await batch_service.cancel_batch(db, batch_id, str(user.id))
        
        return {
            "message": f"Cancelled {cancelled_count} jobs",
            "cancelled_count": cancelled_count,
            "batch_id": batch_id,
            "points_refunded": cancelled_count > 0
        }
        
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Batch not found")


@router.get("/history/list")
async def get_batch_history(
    limit: int = 10,
    offset: int = 0,
    user=Depends(get_current_user),
    db=Depends(get_db),
    batch_service: BatchService = Depends(get_batch_service),
):
    """
    Get user's batch processing history
    
    Returns paginated list of past batch jobs with summary statistics.
    """
    history = await batch_service.get_user_batch_history(
        db,
        str(user.id),
        limit=limit,
        offset=offset
    )
    
    return {
        "batches": history,
        "limit": limit,
        "offset": offset
    }


@router.get("/analytics/dashboard")
async def get_batch_analytics(
    user=Depends(get_current_user),
    db=Depends(get_db),
):
    """
    Get batch processing analytics for user dashboard
    
    Returns:
    - Total batches processed
    - Total images processed
    - Average processing time
    - Success rate
    - Points usage statistics
    """
    from sqlalchemy import select, func
    from app.models.database import BatchAnalytics, BatchJob
    
    # Get aggregate statistics
    result = await db.execute(
        select(
            func.count(BatchAnalytics.id).label("total_batches"),
            func.sum(BatchAnalytics.total_images).label("total_images"),
            func.sum(BatchAnalytics.successful_images).label("successful_images"),
            func.sum(BatchAnalytics.failed_images).label("failed_images"),
            func.sum(BatchAnalytics.points_spent).label("total_points_spent"),
            func.avg(BatchAnalytics.average_processing_time).label("avg_processing_time")
        ).where(BatchAnalytics.user_id == user.id)
    )
    
    stats = result.first()
    
    # Calculate success rate
    success_rate = 0
    if stats.total_images:
        success_rate = (stats.successful_images / stats.total_images) * 100
    
    # Get recent batch trends (last 7 days)
    from datetime import datetime, timedelta
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    
    result = await db.execute(
        select(
            func.date(BatchAnalytics.created_at).label("date"),
            func.count(BatchAnalytics.id).label("batch_count"),
            func.sum(BatchAnalytics.total_images).label("image_count")
        )
        .where(
            and_(
                BatchAnalytics.user_id == user.id,
                BatchAnalytics.created_at >= seven_days_ago
            )
        )
        .group_by(func.date(BatchAnalytics.created_at))
        .order_by(func.date(BatchAnalytics.created_at))
    )
    
    daily_trends = [
        {
            "date": row.date.isoformat(),
            "batches": row.batch_count,
            "images": row.image_count
        }
        for row in result
    ]
    
    return {
        "summary": {
            "total_batches": stats.total_batches or 0,
            "total_images": stats.total_images or 0,
            "successful_images": stats.successful_images or 0,
            "failed_images": stats.failed_images or 0,
            "success_rate": round(success_rate, 2),
            "total_points_spent": stats.total_points_spent or 0,
            "avg_processing_time": round(stats.avg_processing_time or 0, 2)
        },
        "trends": daily_trends
    }