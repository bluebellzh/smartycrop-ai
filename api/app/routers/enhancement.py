"""
Image Enhancement API Router
Endpoints for HD generation, upscaling, and photo restoration
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.database import User
from app.core.auth import get_current_user
from app.services.image_enhancement_service import ImageEnhancementService
from app.services.user_style_storage import UserStyleStorageService
from pydantic import BaseModel
from typing import Optional, Literal
import logging

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/enhancement",
    tags=["Enhancement"]
)


class HDGenerationRequest(BaseModel):
    prompt: str
    width: int = 2048
    height: int = 2048
    model: str = "bytedance:4@1"
    style_code: Optional[str] = None
    template_code: Optional[str] = None


class UpscaleRequest(BaseModel):
    upscale_factor: int = 4
    output_format: Literal["PNG", "JPEG", "WEBP"] = "PNG"


class RestorationRequest(BaseModel):
    restoration_type: Literal["old_photo", "clarity", "damage", "color"] = "clarity"
    strength: float = 0.5
    upscale: bool = True
    model: str = "bytedance:4@1"


@router.post("/generate-hd")
async def generate_hd_image(
    request: HDGenerationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate HD resolution images (up to 2048x2048)"""
    try:
        logger.info(f"User {current_user.id} requesting HD generation: {request.width}x{request.height}")
        
        # Check user credits/subscription
        if current_user.points_balance < 5:  # HD generation costs more points
            raise HTTPException(
                status_code=403,
                detail="Insufficient points for HD generation (requires 5 points)"
            )
        
        # Generate HD image
        result = await ImageEnhancementService.generate_hd_image(
            prompt=request.prompt,
            width=request.width,
            height=request.height,
            model=request.model,
            style_params={
                "style_code": request.style_code,
                "template_code": request.template_code
            } if request.style_code else None
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        # Store the generated image
        storage = UserStyleStorageService()
        image_key = await storage.upload_result_image(
            user_id=str(current_user.id),
            job_id=f"hd-{current_user.id}",
            image_data=result.image_data,
            is_watermarked=False
        )
        
        # Deduct points
        current_user.points_balance -= 5
        await db.commit()
        
        return {
            "success": True,
            "image_key": image_key,
            "dimensions": result.dimensions,
            "cost": result.cost,
            "points_used": 5
        }
        
    except Exception as e:
        logger.error(f"HD generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upscale")
async def upscale_image(
    file: UploadFile = File(...),
    upscale_factor: int = Form(4),
    output_format: str = Form("PNG"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upscale an image by 2-4x (max output 4096x4096)"""
    try:
        logger.info(f"User {current_user.id} requesting upscaling: {upscale_factor}x")
        
        # Check user credits
        points_required = upscale_factor  # 2 points for 2x, 3 for 3x, 4 for 4x
        if current_user.points_balance < points_required:
            raise HTTPException(
                status_code=403,
                detail=f"Insufficient points for {upscale_factor}x upscaling (requires {points_required} points)"
            )
        
        # Read uploaded file
        image_data = await file.read()
        logger.info(f"Received image data size: {len(image_data)} bytes for upscaling")
        
        # Upscale the image
        result = await ImageEnhancementService.upscale_image(
            image_data=image_data,
            upscale_factor=upscale_factor,
            output_format=output_format
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        # Store the upscaled image with unique job ID
        import uuid
        unique_job_id = f"upscale-{current_user.id}-{str(uuid.uuid4())[:8]}"
        storage = UserStyleStorageService()
        image_key = await storage.upload_result_image(
            user_id=str(current_user.id),
            job_id=unique_job_id,
            image_data=result.image_data,
            is_watermarked=False
        )
        
        # Deduct points
        current_user.points_balance -= points_required
        await db.commit()
        
        return {
            "success": True,
            "image_key": image_key,
            "dimensions": result.dimensions,
            "cost": result.cost,
            "points_used": points_required
        }
        
    except Exception as e:
        logger.error(f"Upscaling error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/restore")
async def restore_photo(
    file: UploadFile = File(...),
    restoration_type: str = Form("clarity"),
    strength: float = Form(0.5),
    upscale: bool = Form(True),
    model: str = Form("bytedance:4@1"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Restore and enhance old or damaged photos"""
    try:
        logger.info(f"User {current_user.id} requesting photo restoration: {restoration_type}")
        
        # Check user credits
        points_required = 3 if not upscale else 5  # More points if upscaling
        if current_user.points_balance < points_required:
            raise HTTPException(
                status_code=403,
                detail=f"Insufficient points for restoration (requires {points_required} points)"
            )
        
        # Read uploaded file
        image_data = await file.read()
        
        # Restore the photo
        result = await ImageEnhancementService.restore_photo(
            image_data=image_data,
            restoration_type=restoration_type,
            strength=strength,
            upscale=upscale,
            model=model
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        # Store the restored image
        storage = UserStyleStorageService()
        image_key = await storage.upload_result_image(
            user_id=str(current_user.id),
            job_id=f"restore-{current_user.id}",
            image_data=result.image_data,
            is_watermarked=False
        )
        
        # Deduct points
        current_user.points_balance -= points_required
        await db.commit()
        
        return {
            "success": True,
            "image_key": image_key,
            "dimensions": result.dimensions,
            "restoration_type": restoration_type,
            "cost": result.cost,
            "points_used": points_required
        }
        
    except Exception as e:
        logger.error(f"Photo restoration error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/enhance-style-hd")
async def enhance_style_to_hd(
    file: UploadFile = File(...),
    style_code: str = Form(...),
    template_code: Optional[str] = Form(None),
    target_width: int = Form(2048),
    target_height: int = Form(2048),
    model: str = Form("bytedance:4@1"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate HD version of image with specific style"""
    try:
        logger.info(f"User {current_user.id} requesting HD style enhancement: {style_code}")
        
        # Check user credits
        if current_user.points_balance < 5:
            raise HTTPException(
                status_code=403,
                detail="Insufficient points for HD style enhancement (requires 5 points)"
            )
        
        # Read uploaded file
        image_data = await file.read()
        
        # Generate HD styled version
        result = await ImageEnhancementService.enhance_with_style(
            image_data=image_data,
            style_code=style_code,
            template_code=template_code,
            target_width=target_width,
            target_height=target_height,
            model=model
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        # Store the enhanced image
        storage = UserStyleStorageService()
        image_key = await storage.upload_result_image(
            user_id=str(current_user.id),
            job_id=f"enhance-style-{current_user.id}",
            image_data=result.image_data,
            is_watermarked=False
        )
        
        # Deduct points
        current_user.points_balance -= 5
        await db.commit()
        
        return {
            "success": True,
            "image_key": image_key,
            "dimensions": result.dimensions,
            "style": style_code,
            "template": template_code,
            "cost": result.cost,
            "points_used": 5
        }
        
    except Exception as e:
        logger.error(f"HD style enhancement error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/capabilities")
async def get_enhancement_capabilities(
    current_user: User = Depends(get_current_user)
):
    """Get available enhancement capabilities and pricing"""
    
    return {
        "hd_generation": {
            "max_resolution": "2048x2048",
            "supported_models": ["bytedance:4@1", "flux_dev"],
            "points_cost": 5
        },
        "upscaling": {
            "max_factor": 4,
            "max_output": "4096x4096",
            "formats": ["PNG", "JPEG", "WEBP"],
            "points_cost": {
                "2x": 2,
                "3x": 3,
                "4x": 4
            }
        },
        "restoration": {
            "types": ["old_photo", "clarity", "damage", "color"],
            "strength_range": [0.1, 1.0],
            "points_cost": {
                "basic": 3,
                "with_upscale": 5
            }
        },
        "style_enhancement": {
            "available_styles": [
                "watercolor", "oil-painting", "one-line",
                "pencil-sketch", "digital-art", "anime",
                "photorealistic", "abstract"
            ],
            "max_resolution": "2048x2048",
            "points_cost": 5
        },
        "user_balance": current_user.points_balance
    }