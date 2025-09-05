"""
Real Estate Image Enhancement Router

Provides a simplified interface for real estate photo editing using
the existing batch processing infrastructure with Google's Gemini model.
Templates and prompts are fetched from the database.
"""

from typing import List, Optional
import json
import logging
from fastapi import APIRouter, Depends, File, Form, UploadFile, HTTPException, Request
from fastapi.responses import JSONResponse
import httpx
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.auth import get_current_user
from app.models.database import User, Style, StyleTemplate, AIModel
from app.core.config import get_settings
from app.core.dependencies import get_db
from app.core.pricing_config import pricing_config

router = APIRouter(tags=["Real Estate"])
logger = logging.getLogger(__name__)
settings = get_settings()


@router.post("/api/v1/realestate/batch")
async def process_real_estate_batch(
    request: Request,
    files: List[UploadFile] = File(...),
    template: str = Form(...),
    features: Optional[str] = Form(None),  # Optional features field from frontend
    current_user: User = Depends(get_current_user),
    db=Depends(get_db)
):
    """
    Process real estate images with selected template.
    
    This endpoint wraps the existing batch processing infrastructure,
    using Google's Gemini model with prompts from database templates.
    
    Fixed pricing: 2 points per image regardless of template selected.
    
    Args:
        files: List of image files to process
        template: Template code (required: picture-essential, outdoor-enhancement, or indoor-enhancement)
        
    Returns:
        Batch job information including batch_id for status polling
    """
    try:
        # Get the real estate style and template from database
        style = await db.execute(
            select(Style).where(Style.code == "realestate")
        )
        style = style.scalar_one_or_none()
        
        if not style:
            raise HTTPException(
                status_code=500,
                detail="Real estate style not found in database. Please run seed data."
            )
        
        # Get the specific template
        template_query = await db.execute(
            select(StyleTemplate).where(
                StyleTemplate.style_id == style.id,
                StyleTemplate.code == template
            )
        )
        template_obj = template_query.scalar_one_or_none()
        
        if not template_obj:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid template '{template}'. Must be one of: picture-essential, outdoor-enhancement, indoor-enhancement"
            )
        
        # Get the model specified in the template
        model = None
        if template_obj.default_model:
            model_query = await db.execute(
                select(AIModel).where(AIModel.code == template_obj.default_model)
            )
            model = model_query.scalar_one_or_none()
            
            if not model:
                raise HTTPException(
                    status_code=500,
                    detail=f"Model '{template_obj.default_model}' specified in template not found in database"
                )
        
        # Validate files
        if not files:
            raise HTTPException(status_code=400, detail="No files provided")
        
        if len(files) > 100:
            raise HTTPException(status_code=400, detail="Maximum 100 images per batch")
        
        # Check user points using configuration
        points_per_image = pricing_config.realestate_enhancement_cost
        total_cost = len(files) * points_per_image
        if current_user.points_balance < total_cost:
            raise HTTPException(
                status_code=402,
                detail=f"Insufficient points. Need {total_cost}, have {current_user.points_balance}"
            )
        
        # Prepare metadata with prompts from database
        metadata = {
            "positive_prompt": template_obj.default_prompt,
            "cost_per_image": points_per_image,
            "template": template,
            "template_name": template_obj.name
        }
        
        # Add model override if a specific model is configured
        if model:
            metadata["model_override"] = model.model_id
        
        # Only add negative prompt if the model supports it
        # Check if the fields exist (for backwards compatibility)
        if model:
            supports_negative = getattr(model, 'supports_negative_prompt', False)
            negative_prompt = getattr(template_obj, 'negative_prompt', None)
            if supports_negative and negative_prompt:
                metadata["negative_prompt"] = negative_prompt
        elif template_obj.negative_prompt:
            # If no model is specified but template has negative prompt,
            # include it and let the processing service decide
            metadata["negative_prompt"] = template_obj.negative_prompt
        
        # Forward to the existing batch endpoint with custom parameters
        import io
        
        # Forward the request to the existing batch endpoint
        async with httpx.AsyncClient() as client:
            # Build the internal URL
            batch_url = f"http://localhost:8000/api/v1/batch-extractions/upload"
            
            # Forward the request with authentication
            headers = {
                "Authorization": request.headers.get("Authorization", "")
            }
            
            # Prepare files for multipart upload
            files_data = []
            for file in files:
                file_content = await file.read()
                files_data.append(('files', (file.filename, file_content, file.content_type)))
            
            response = await client.post(
                batch_url,
                files=files_data,
                data={
                    'mode': 'style',  # Use style mode for real estate enhancement
                    'metadata': json.dumps(metadata)
                },
                headers=headers,
                timeout=30.0
            )
            
            if response.status_code != 200:
                error_detail = response.json().get('detail', 'Batch processing failed')
                raise HTTPException(status_code=response.status_code, detail=error_detail)
            
            batch_data = response.json()
            
            return {
                "batch_id": batch_data.get("batch_id"),
                "status": batch_data.get("status"),
                "total_jobs": batch_data.get("total_jobs"),
                "points_reserved": total_cost,
                "message": f"Processing {len(files)} images with {template_obj.name} template"
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Real estate batch processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/v1/realestate/templates")
async def get_templates(db=Depends(get_db)):
    """
    Get available templates for real estate photo enhancement from database.
    """
    try:
        # Get the real estate style with its templates
        style_query = await db.execute(
            select(Style)
            .options(selectinload(Style.templates))
            .where(Style.code == "realestate")
        )
        style = style_query.scalar_one_or_none()
        
        if not style:
            return {
                "templates": {},
                "pricing": {
                    "per_image": pricing_config.realestate_enhancement_cost,
                    "currency": "points",
                    "note": "All features included in base price"
                },
                "error": "Real estate style not configured. Please run seed data."
            }
        
        templates = {}
        for template in style.templates:
            if template.is_active:
                templates[template.code] = {
                    "name": template.name,
                    "description": template.description,
                    "model": template.default_model,
                    "has_negative_prompt": bool(getattr(template, 'negative_prompt', None)),
                    "preview_url": template.preview_image_url,
                    "thumbnail_url": template.thumbnail_image_url
                }
        
        return {
            "templates": templates,
            "pricing": {
                "per_image": style.generation_cost,
                "currency": "points",
                "note": "All features included in base price"
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get templates: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/api/v1/realestate/models")
async def get_supported_models(db=Depends(get_db)):
    """
    Get AI models that support real estate style.
    """
    try:
        # Get all active models and filter in Python
        # (JSONB contains is having issues with the current setup)
        models_query = await db.execute(
            select(AIModel).where(
                AIModel.is_active == True
            )
        )
        all_models = models_query.scalars().all()
        
        # Filter models that support realestate style
        models = [m for m in all_models if m.supports_styles and "realestate" in m.supports_styles]
        
        result = {}
        for model in models:
            result[model.code] = {
                "name": model.name,
                "model_id": model.model_id,
                "supports_negative_prompt": model.supports_negative_prompt,
                "is_premium": model.is_premium,
                "max_resolution": model.max_resolution
            }
        
        return {"models": result}
        
    except Exception as e:
        logger.error(f"Failed to get models: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))