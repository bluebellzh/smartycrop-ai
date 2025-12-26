"""
Real Estate Image Enhancement Router

Provides a simplified interface for real estate photo editing using
the existing batch processing infrastructure with Google's Gemini model.
Templates and prompts are fetched from the database.

Supports combining multiple templates for outdoor enhancement with
seasonal and time-of-day variations.
"""

from typing import List, Optional, Dict, Any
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


async def get_combined_prompts(db, style_id: str, features: Dict[str, Any]) -> tuple[str, str]:
    """
    Combine prompts from multiple templates based on selected features.
    
    Args:
        db: Database session
        style_id: Real estate style ID
        features: Dictionary of selected features from frontend
        
    Returns:
        Tuple of (positive_prompt, negative_prompt)
    """
    positive_parts = []
    negative_parts = []
    
    # Get all templates for the style
    all_templates_query = await db.execute(
        select(StyleTemplate).where(
            StyleTemplate.style_id == style_id,
            StyleTemplate.is_active == True
        )
    )
    templates = {t.code: t for t in all_templates_query.scalars().all()}
    
    category = features.get('category')
    
    if category == 'outdoor':
        # Base outdoor template (use picture-essential as base)
        base_template = templates.get('picture-essential')
        if base_template and base_template.default_prompt:
            positive_parts.append(base_template.default_prompt)
        if base_template and hasattr(base_template, 'negative_prompt') and base_template.negative_prompt:
            negative_parts.append(base_template.negative_prompt)
            
        # Add seasonal enhancement
        season = features.get('season')
        if season and season in templates:
            season_template = templates[season]
            if season_template.default_prompt:
                # Extract seasonal elements from the prompt
                seasonal_keywords = extract_seasonal_elements(season_template.default_prompt)
                positive_parts.append(seasonal_keywords)
            if hasattr(season_template, 'negative_prompt') and season_template.negative_prompt:
                seasonal_negative = extract_seasonal_elements(season_template.negative_prompt)
                negative_parts.append(seasonal_negative)
        
        # Add time of day enhancement
        time_of_day = features.get('timeOfDay')
        if time_of_day and time_of_day in templates:
            time_template = templates[time_of_day]
            if time_template.default_prompt:
                time_keywords = extract_time_elements(time_template.default_prompt)
                positive_parts.append(time_keywords)
            if hasattr(time_template, 'negative_prompt') and time_template.negative_prompt:
                time_negative = extract_time_elements(time_template.negative_prompt)
                negative_parts.append(time_negative)
        
        # Add enhancement features
        enhancements = features.get('enhancements', [])
        if 'lawn_enhancement' in enhancements:
            positive_parts.append("lush green lawn perfectly manicured, vibrant healthy grass")
        if 'sky_enhancement' in enhancements:
            positive_parts.append("crystal clear blue sky with fluffy white clouds")
        if 'object_removal' in enhancements:
            negative_parts.append("cars in driveway, trash cans visible, clutter, unwanted objects")
    
    elif category == 'indoor':
        # Use indoor enhancement template
        indoor_template = templates.get('indoor-enhancement')
        if indoor_template and indoor_template.default_prompt:
            positive_parts.append(indoor_template.default_prompt)
        if indoor_template and hasattr(indoor_template, 'negative_prompt') and indoor_template.negative_prompt:
            negative_parts.append(indoor_template.negative_prompt)
    
    elif category == 'essential':
        # Use picture essential template
        essential_template = templates.get('picture-essential')
        if essential_template and essential_template.default_prompt:
            positive_parts.append(essential_template.default_prompt)
        if essential_template and hasattr(essential_template, 'negative_prompt') and essential_template.negative_prompt:
            negative_parts.append(essential_template.negative_prompt)
    
    # Combine all parts
    positive_prompt = ", ".join(filter(None, positive_parts))
    negative_prompt = ", ".join(filter(None, negative_parts))
    
    # 🔍 LOG PROMPT COMBINATION DETAILS
    logger.info("🔀 PROMPT COMBINATION")
    logger.info(f"📝 Positive parts ({len(positive_parts)}): {positive_parts}")
    logger.info(f"❌ Negative parts ({len(negative_parts)}): {negative_parts}")
    logger.info(f"✅ Combined positive: {positive_prompt}")
    logger.info(f"❌ Combined negative: {negative_prompt}")
    
    return positive_prompt, negative_prompt


def extract_seasonal_elements(prompt: str) -> str:
    """
    Extract seasonal-specific elements from a template prompt.
    """
    seasonal_keywords = []
    
    # Extract key seasonal elements (simplified approach)
    if "spring" in prompt.lower():
        seasonal_keywords.extend(["blooming flowers", "cherry blossoms", "fresh spring atmosphere", "vibrant green lawn"])
    elif "summer" in prompt.lower():
        seasonal_keywords.extend(["lush green foliage", "full leafy trees", "abundant greenery", "summer flowers"])
    elif "autumn" in prompt.lower() or "fall" in prompt.lower():
        seasonal_keywords.extend(["fall foliage", "vibrant red orange yellow leaves", "autumn colors", "golden atmosphere"])
    elif "winter" in prompt.lower():
        seasonal_keywords.extend(["fresh clean snow", "snow-covered trees", "winter atmosphere", "pristine winter scene"])
    
    return ", ".join(seasonal_keywords)


def extract_time_elements(prompt: str) -> str:
    """
    Extract time-of-day specific elements from a template prompt.
    """
    time_keywords = []
    
    if "morning" in prompt.lower():
        time_keywords.extend(["bright morning sunlight", "soft morning shadows", "fresh morning atmosphere"])
    elif "evening" in prompt.lower() or "twilight" in prompt.lower():
        time_keywords.extend(["dramatic twilight sky", "warm lighting", "golden hour", "exterior lights glowing"])
    
    return ", ".join(time_keywords)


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
    Process real estate images with selected template and optional feature combinations.
    
    This endpoint wraps the existing batch processing infrastructure,
    using AI models with prompts from database templates. Supports combining
    multiple templates for outdoor enhancement (season + time of day + enhancements).
    
    Fixed pricing: 2 points per image regardless of template or features selected.
    
    Args:
        files: List of image files to process
        template: Template code (required: picture-essential, season codes, time codes, or indoor-enhancement)
        features: Optional JSON string with combined feature selections for outdoor category
        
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
            # List available templates for better error message
            available_templates = await db.execute(
                select(StyleTemplate.code).where(
                    StyleTemplate.style_id == style.id,
                    StyleTemplate.is_active == True
                )
            )
            available_codes = [t.code for t in available_templates.scalars().all()]
            
            raise HTTPException(
                status_code=400,
                detail=f"Invalid template '{template}'. Available templates: {', '.join(available_codes)}"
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
        
        # Parse features if provided
        combined_features = None
        if features:
            try:
                combined_features = json.loads(features)
                logger.info(f"Parsed features: {combined_features}")
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse features JSON: {features}")
        
        # Get combined prompts if features are specified
        positive_prompt = template_obj.default_prompt
        negative_prompt = getattr(template_obj, 'negative_prompt', None)
        
        if combined_features and combined_features.get('category') == 'outdoor':
            # Use combined prompts for outdoor category with multiple selections
            try:
                combined_positive, combined_negative = await get_combined_prompts(
                    db, style.id, combined_features
                )
                if combined_positive:
                    positive_prompt = combined_positive
                if combined_negative:
                    negative_prompt = combined_negative
                logger.info(f"Using combined prompts for outdoor enhancement")
            except Exception as e:
                logger.warning(f"Failed to combine prompts, using template default: {e}")
        
        # 🔍 LOG COMBINED PROMPTS DETAILS
        logger.info("=" * 80)
        logger.info("🏡 REAL ESTATE BATCH PROCESSING")
        logger.info("=" * 80)
        logger.info(f"📁 Files: {len(files)} images")
        logger.info(f"🎯 Template: {template} ({template_obj.name})")
        logger.info(f"🤖 Model: {template_obj.default_model}")
        logger.info(f"🎨 Features: {combined_features}")
        logger.info(f"💰 Cost: {points_per_image} points per image")
        logger.info("-" * 40 + " PROMPTS " + "-" * 40)
        logger.info(f"✅ POSITIVE PROMPT: {positive_prompt}")
        logger.info(f"❌ NEGATIVE PROMPT: {negative_prompt or 'None'}")
        logger.info("=" * 80)
        
        # Prepare metadata with prompts
        metadata = {
            "positive_prompt": positive_prompt,
            "cost_per_image": points_per_image,
            "template": template,
            "template_name": template_obj.name,
            "combined_features": combined_features
        }
        
        # Add model override if a specific model is configured
        if model:
            metadata["model_override"] = model.model_id
        
        # Only add negative prompt if the model supports it
        # Check if the fields exist (for backwards compatibility)
        if model:
            supports_negative = getattr(model, 'supports_negative_prompt', False)
            if supports_negative and negative_prompt:
                metadata["negative_prompt"] = negative_prompt
        elif negative_prompt:
            # If no model is specified but we have a negative prompt,
            # include it and let the processing service decide
            metadata["negative_prompt"] = negative_prompt
        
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