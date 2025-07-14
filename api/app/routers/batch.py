"""
Batch processing endpoints
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import List
import structlog

from app.models.schemas import (
    BatchExtractionRequest, BatchStatusResponse, 
    JobStatusResponse, JobStatus
)
from app.core.auth import get_current_api_key
from app.core.dependencies import get_db
from app.services.batch import BatchService
from app.core.exceptions import JobNotFoundError

logger = structlog.get_logger()
router = APIRouter(prefix="/batch-extractions")


@router.post("/", response_model=BatchStatusResponse)
async def create_batch_extraction(
    request: BatchExtractionRequest,
    background_tasks: BackgroundTasks,
    api_key = Depends(get_current_api_key),
    db = Depends(get_db),
    batch_service: BatchService = Depends()
):
    """
    Submit a batch of extraction jobs
    
    Process multiple images in a single request. Each job in the batch
    is processed independently, and you can track the overall batch status
    or individual job statuses.
    
    Maximum 100 jobs per batch.
    """
    try:
        # Create batch job
        batch = await batch_service.create_batch(
            db=db,
            api_key_id=api_key.id,
            jobs=request.jobs,
            webhook_url=str(request.webhook_url) if request.webhook_url else None
        )
        
        # Queue all jobs for processing
        background_tasks.add_task(
            batch_service.queue_batch_jobs,
            batch_id=str(batch.id)
        )
        
        logger.info(
            "Batch job created",
            batch_id=str(batch.id),
            total_jobs=batch.total_jobs,
            api_key_id=str(api_key.id)
        )
        
        # Get initial status
        status = await batch_service.get_batch_status(db, str(batch.id), api_key.id)
        return status
        
    except Exception as e:
        logger.error("Failed to create batch job", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create batch job")


@router.get("/{batch_id}", response_model=BatchStatusResponse)
async def get_batch_status(
    batch_id: str,
    api_key = Depends(get_current_api_key),
    db = Depends(get_db),
    batch_service: BatchService = Depends()
):
    """
    Get batch job status
    
    Returns the overall batch status and status of each individual job.
    The batch is considered complete when all jobs have finished processing.
    """
    try:
        status = await batch_service.get_batch_status(db, batch_id, api_key.id)
        return status
        
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Batch not found")


@router.get("/{batch_id}/summary")
async def get_batch_summary(
    batch_id: str,
    api_key = Depends(get_current_api_key),
    db = Depends(get_db),
    batch_service: BatchService = Depends()
):
    """
    Get batch processing summary
    
    Returns aggregated statistics for the batch including total icons extracted,
    processing time, and success rate.
    """
    try:
        summary = await batch_service.get_batch_summary(db, batch_id, api_key.id)
        return summary
        
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Batch not found")


@router.post("/{batch_id}/retry-failed")
async def retry_failed_jobs(
    batch_id: str,
    background_tasks: BackgroundTasks,
    api_key = Depends(get_current_api_key),
    db = Depends(get_db),
    batch_service: BatchService = Depends()
):
    """
    Retry failed jobs in a batch
    
    Retries all failed jobs in the batch. Successfully completed jobs
    are not affected.
    """
    try:
        retried_count = await batch_service.retry_failed_jobs(
            db, batch_id, api_key.id
        )
        
        if retried_count > 0:
            background_tasks.add_task(
                batch_service.queue_batch_jobs,
                batch_id=batch_id,
                failed_only=True
            )
        
        return {
            "message": f"Retrying {retried_count} failed jobs",
            "retried_count": retried_count
        }
        
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Batch not found")


@router.delete("/{batch_id}")
async def cancel_batch(
    batch_id: str,
    api_key = Depends(get_current_api_key),
    db = Depends(get_db),
    batch_service: BatchService = Depends()
):
    """
    Cancel all pending jobs in a batch
    
    Cancels all pending or processing jobs in the batch.
    Completed jobs are not affected.
    """
    try:
        cancelled_count = await batch_service.cancel_batch(db, batch_id, api_key.id)
        
        return {
            "message": f"Cancelled {cancelled_count} jobs",
            "cancelled_count": cancelled_count
        }
        
    except JobNotFoundError:
        raise HTTPException(status_code=404, detail="Batch not found")