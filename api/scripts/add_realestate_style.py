#!/usr/bin/env python3
"""
Add real estate style and templates to database
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select
from app.models.database import Style, StyleTemplate, AIModel
import uuid
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def add_realestate_style():
    """Add real estate style and templates"""
    
    async with AsyncSession(engine) as db:
        try:
            # Check if real estate style already exists
            result = await db.execute(select(Style).where(Style.code == "realestate"))
            existing_style = result.scalar_one_or_none()
            
            if existing_style:
                print("Real estate style already exists, updating templates...")
                realestate_style = existing_style
                
                # Delete existing templates to replace them
                from sqlalchemy import delete
                await db.execute(
                    delete(StyleTemplate).where(StyleTemplate.style_id == realestate_style.id)
                )
            else:
                # Create real estate style
                realestate_style = Style(
                    id=uuid.uuid4(),
                    code="realestate",
                    name="Real Estate Enhancement",
                    description="Professional photo editing for property listings",
                    gradient="linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%)",
                    icon="🏡",
                    generation_cost=2,
                    hd_download_cost=2,
                    is_active=True,
                    display_order=5,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                db.add(realestate_style)
            
            # Create templates for real estate
            templates = [
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="picture-essential",
                    name="Picture Essential",
                    description="Professional corrections for MLS listings",
                    default_model="google_gemini_flash",
                    default_prompt="professional real estate photography, HDR balanced exposure, clear window views, bright interior, well-lit room, architectural photography, color corrected, neutral white balance, natural colors, bright and inviting, accurate colors, balanced lighting, straight vertical lines, corrected perspective, architectural accuracy, professional composition, no distortion, perfect geometry, bright and airy room, optimized lighting, open shadows, welcoming space, natural light, well-exposed, sharp architectural details, enhanced clarity, professional quality, high resolution, crisp and clear, enhanced sharpness",
                    negative_prompt="overexposed windows, dark shadows, poor lighting, blown highlights, underexposed areas, yellow tint, orange cast, color cast, unnatural colors, poor white balance, tilted walls, lens distortion, curved lines, fisheye effect, crooked angles, dark corners, harsh shadows, gloomy, poorly lit, blurry, soft focus, low quality, pixelated, unclear, amateur photo, poor quality, bad composition",
                    preview_image_url="/api/v1/styles/templates/realestate/picture-essential/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/picture-essential/thumbnail",
                    is_active=True,
                    display_order=1,
                    usage_count=0
                ),
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="outdoor-enhancement",
                    name="Outdoor Enhancement",
                    description="Perfect for curb appeal and exteriors",
                    default_model="google_gemini_flash",
                    default_prompt="professional real estate photography, high quality, well-composed, beautiful blue sky with white clouds, sunny day, perfect weather, attractive exterior, clear blue sky, golden hour lighting, twilight ambiance, warm exterior lights on, luxury evening photography, dramatic dusk sky, sunset glow, evening mood, clean and uncluttered space, professional staging, no personal items, pristine condition, tidy environment, remove distractions, lush green lawn, manicured grass, beautiful landscaping, healthy garden, vibrant plants, perfect yard, green grass",
                    negative_prompt="amateur photo, poor quality, bad composition, overcast sky, gray clouds, stormy weather, dull sky, cloudy, harsh daylight, midday sun, no atmosphere, flat lighting, clutter, personal belongings, cars in driveway, trash cans, messy, brown grass, dead lawn, bare patches, wilted plants, poor landscaping",
                    preview_image_url="/api/v1/styles/templates/realestate/outdoor-enhancement/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/outdoor-enhancement/thumbnail",
                    is_active=True,
                    display_order=2,
                    usage_count=0
                ),
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="indoor-enhancement",
                    name="Indoor Enhancement",
                    description="Transform empty spaces into homes",
                    default_model="google_gemini_flash",
                    default_prompt="professional real estate photography, high quality, well-composed, professionally staged room, modern furniture, tasteful decor, inviting living space, well-designed interior, furnished room, stylish furniture",
                    negative_prompt="amateur photo, poor quality, bad composition, empty room, no furniture, vacant space, unfurnished",
                    preview_image_url="/api/v1/styles/templates/realestate/indoor-enhancement/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/indoor-enhancement/thumbnail",
                    is_active=True,
                    display_order=3,
                    usage_count=0
                )
            ]
            
            for template in templates:
                db.add(template)
            
            # Also update the Google model to support real estate style if not already
            google_model = await db.execute(
                select(AIModel).where(AIModel.code == "google_gemini_flash")
            )
            google_model = google_model.scalar_one_or_none()
            
            if google_model:
                current_styles = google_model.supports_styles or []
                if "realestate" not in current_styles:
                    current_styles.append("realestate")
                    google_model.supports_styles = current_styles
                    google_model.supports_negative_prompt = True
            
            await db.commit()
            print("✅ Successfully added real estate style with 3 templates")
            
        except Exception as e:
            print(f"❌ Error adding real estate style: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(add_realestate_style())