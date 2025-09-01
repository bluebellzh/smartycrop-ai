"""
Batch style generation endpoints using Runware's optimized batch API
"""
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, UploadFile, File, Form
from typing import List, Optional, Dict, Any
import structlog
import json

from app.models.schemas import BatchStatusResponse
from app.core.auth import get_current_user
from app.core.dependencies import get_db
from app.services.batch_service import BatchService, get_batch_service
from app.core.exceptions import InsufficientPointsError

logger = structlog.get_logger()
router = APIRouter(prefix="/batch-styles")


@router.post("/generate")
async def create_batch_style_generation(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    style_model: str = Form(...),
    style_prompt: str = Form(...),
    remove_background: bool = Form(False),
    strength: Optional[float] = Form(0.8),
    webhook_url: Optional[str] = Form(None),
    user=Depends(get_current_user),
    db=Depends(get_db),
    batch_service: BatchService = Depends(get_batch_service),
):
    """
    Generate styles for multiple images using Runware's batch API
    
    - Supports direct style generation or two-phase (background removal + style)
    - Automatically uses optimal batch sizes for performance
    - Real-time progress tracking available
    """
    try:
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
        
        # Validate files
        for file in files:
            if not file.content_type or not file.content_type.startswith("image/"):
                raise HTTPException(
                    status_code=400,
                    detail=f"File {file.filename} is not an image"
                )
            
            if file.size > 50 * 1024 * 1024:  # 50MB limit
                raise HTTPException(
                    status_code=400,
                    detail=f"File {file.filename} exceeds 50MB limit"
                )
        
        # Prepare file data
        file_data = []
        for file in files:
            content = await file.read()
            await file.seek(0)
            
            file_data.append({
                "file": file,
                "filename": file.filename,
                "content_type": file.content_type,
                "size": len(content)
            })
        
        # Determine mode based on background removal requirement
        mode = "style_with_bg_removal" if remove_background else "style_generation"
        
        # Create batch job
        batch = await batch_service.create_batch(
            db=db,
            user=user,
            files=file_data,
            mode=mode,
            webhook_url=webhook_url
        )
        
        # Prepare style configuration
        style_config = {
            "model": style_model,
            "prompt": style_prompt,
            "params": {
                "strength": strength
            }
        }
        
        # Queue batch with style configuration
        background_tasks.add_task(
            batch_service.queue_batch_jobs,
            db,
            str(batch.id),
            False,  # not failed_only
            style_config
        )
        
        return {
            "batch_id": str(batch.id),
            "status": "queued",
            "total_images": len(files),
            "mode": mode,
            "style_model": style_model,
            "estimated_time": len(files) * (4 if remove_background else 2),  # seconds
            "message": f"Batch style generation started for {len(files)} images"
        }
        
    except InsufficientPointsError as e:
        raise HTTPException(status_code=402, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to create batch style generation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-from-batch/{batch_id}")
async def apply_style_to_existing_batch(
    batch_id: str,
    style_model: str = Form(...),
    style_prompt: str = Form(...),
    strength: Optional[float] = Form(0.8),
    user=Depends(get_current_user),
    db=Depends(get_db),
    batch_service: BatchService = Depends(get_batch_service),
):
    """
    Apply style generation to an existing batch that has completed background removal
    
    Useful for applying different styles to the same set of images
    """
    try:
        # Get batch status
        batch_status = await batch_service.get_batch_status(db, batch_id, user)
        
        if batch_status.status != "completed":
            raise HTTPException(
                status_code=400,
                detail="Batch must be completed before applying styles"
            )
        
        if batch_status.mode != "portrait" and batch_status.mode != "object":
            raise HTTPException(
                status_code=400,
                detail="Style generation only available for portrait/object extraction batches"
            )
        
        # Create new batch for style generation
        style_batch = await batch_service.create_style_batch_from_existing(
            db=db,
            user=user,
            source_batch_id=batch_id,
            style_model=style_model,
            style_prompt=style_prompt,
            params={"strength": strength}
        )
        
        return {
            "batch_id": str(style_batch.id),
            "source_batch_id": batch_id,
            "status": "queued",
            "total_images": style_batch.total_jobs,
            "style_model": style_model,
            "message": f"Style generation started for {style_batch.total_jobs} images"
        }
        
    except Exception as e:
        logger.error(f"Failed to apply style to batch: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models")
async def get_available_style_models(
    user=Depends(get_current_user)
):
    """
    Get list of available style models from Runware
    """
    # This would be populated from your database or configuration
    models = [
        {
            "id": "stabilityai:1@1",
            "name": "Stable Diffusion XL",
            "description": "High quality general purpose model",
            "supports_background_removal": True
        },
        {
            "id": "bytedance:4@1",
            "name": "SeedEdit",
            "description": "Advanced editing with seed preservation",
            "supports_background_removal": False
        },
        {
            "id": "prompthero:1@1",
            "name": "OpenJourney",
            "description": "Artistic style generation",
            "supports_background_removal": True
        }
    ]
    
    return {"models": models}


@router.get("/batch/{batch_id}/preview")
async def get_batch_preview(
    batch_id: str,
    limit: int = 4,
    user=Depends(get_current_user),
    db=Depends(get_db),
    batch_service: BatchService = Depends(get_batch_service),
):
    """
    Get preview images from a style generation batch
    
    Returns up to 'limit' completed images for preview
    """
    try:
        # Get batch with completed items
        preview_urls = await batch_service.get_batch_preview_urls(
            db, batch_id, user, limit
        )
        
        return {
            "batch_id": batch_id,
            "preview_count": len(preview_urls),
            "preview_urls": preview_urls
        }
        
    except Exception as e:
        logger.error(f"Failed to get batch preview: {e}")
        raise HTTPException(status_code=500, detail=str(e))