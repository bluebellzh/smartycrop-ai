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
                    default_model="flux_dev",
                    default_prompt="Bright modern interior photography, real estate photo style, corrected white balance, all curtains fully open, window uncovered, bright natural light streaming in, all lights turned on,evenly lit, HDR effect, enhanced clarity, soft shadows, sharp details, high resolution, realistic colors, no yellow tint, airy and inviting atmosphere, straight vertical lines, corrected perspective, architectural accuracy, professional composition, no distortion, perfect geometry",
                    negative_prompt="overexposed windows, dark shadows, poor lighting, blown highlights, underexposed areas, yellow tint, orange cast, color cast, unnatural colors, poor white balance, tilted walls, lens distortion, curved lines, fisheye effect, crooked angles, dark corners, harsh shadows, gloomy, poorly lit, blurry, soft focus, low quality, pixelated, unclear, amateur photo, poor quality, bad composition",
                    preview_image_url="/api/v1/styles/templates/realestate/picture-essential/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/picture-essential/thumbnail",
                    is_active=True,
                    display_order=1,
                    usage_count=0
                ),
                # SEASONAL TEMPLATES
                # Spring Season
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="spring-season",
                    name="Spring Season",
                    description="Fresh spring with blooming flowers",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, beautiful spring season, crystal clear blue sky with soft white clouds, fresh spring atmosphere, blooming flowers everywhere, cherry blossoms, spring flowers in full bloom, vibrant green lawn, fresh cut grass, colorful flower beds, tulips, daffodils, azaleas, flowering trees, garden in spring glory, well-maintained property, attractive curb appeal, professional composition, high quality image",
                    negative_prompt="overcast sky, gray clouds, stormy weather, dull sky, dead plants, brown grass, bare patches, autumn leaves, winter scene, cluttered yard, messy landscaping, cars in driveway, trash cans visible, amateur photo, poor quality",
                    preview_image_url="/api/v1/styles/templates/realestate/spring-season/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/spring-season/thumbnail",
                    is_active=True,
                    display_order=2,
                    usage_count=0
                ),
                # Summer Season
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="summer-season",
                    name="Summer Season",
                    description="Lush summer with vibrant greenery",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, gorgeous summer season, brilliant blue sky with fluffy white clouds, lush green lawn perfectly manicured, abundant green foliage, full leafy trees providing shade, vibrant summer flowers, roses, hydrangeas, colorful garden in full bloom, pool area if applicable, outdoor living spaces, fresh and inviting atmosphere, sparkling clean property, excellent curb appeal, professional composition, magazine quality image",
                    negative_prompt="overcast sky, rain, storms, dull colors, brown grass, dead plants, bare trees, autumn colors, winter scene, shadows too dark, cluttered yard, vehicles in view, garbage bins visible, poor maintenance, amateur photography",
                    preview_image_url="/api/v1/styles/templates/realestate/summer-season/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/summer-season/thumbnail",
                    is_active=True,
                    display_order=3,
                    usage_count=0
                ),
                # Autumn Season
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="autumn-season",
                    name="Autumn Season",
                    description="Colorful fall foliage display",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, beautiful autumn season, clear blue sky with white clouds, spectacular fall foliage, trees with vibrant red orange and yellow leaves, golden autumn colors, some decorative leaves on well-maintained lawn, autumn flowers like mums and asters, pumpkins or fall decorations if appropriate, crisp clean atmosphere, cozy and inviting property, excellent maintenance, professional composition, high quality image",
                    negative_prompt="overcast dull sky, rain, fog, too many leaves on ground, unkempt lawn, bare branches, dead plants, winter snow, spring flowers, messy yard, vehicles visible, trash cans in view, poor property maintenance, amateur photo",
                    preview_image_url="/api/v1/styles/templates/realestate/autumn-season/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/autumn-season/thumbnail",
                    is_active=True,
                    display_order=4,
                    usage_count=0
                ),
                # Winter Season
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="winter-season",
                    name="Winter Season",
                    description="Pristine winter with fresh snow",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, pristine winter season, crystal clear blue sky with white clouds, fresh clean snow on roof and landscape, beautiful snow-covered trees, evergreen trees and winter interest plants, well-maintained property despite winter, cleared walkways and driveway, sparkling snow, cozy and inviting home, holiday decorations if appropriate, smoke from chimney if applicable, professional winter photography, high quality composition",
                    negative_prompt="gray overcast sky, blizzard, heavy snowfall, dirty snow, unshoveled paths, dead plants visible, autumn leaves, spring flowers, unkempt property, vehicles stuck in snow, trash cans visible, poor winter maintenance, amateur photo quality",
                    preview_image_url="/api/v1/styles/templates/realestate/winter-season/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/winter-season/thumbnail",
                    is_active=True,
                    display_order=5,
                    usage_count=0
                ),
                # TIME OF DAY TEMPLATES
                # Morning Light
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="morning-light",
                    name="Morning Light",
                    description="Bright morning with perfect lighting",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, beautiful bright morning, crystal clear blue sky with soft white clouds, perfect morning sunlight, bright natural lighting, morning golden hour, soft morning shadows, fresh morning atmosphere, dew on grass, crisp clean air feeling, property bathed in morning light, well-lit facade, excellent visibility, professional composition, high quality daytime photography",
                    negative_prompt="evening light, sunset, twilight, overcast sky, gray clouds, dark shadows, poor lighting, harsh midday sun, night time, dusk, cluttered yard, cars in driveway, trash cans visible, amateur photo, poor quality",
                    preview_image_url="/api/v1/styles/templates/realestate/morning-light/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/morning-light/thumbnail",
                    is_active=True,
                    display_order=6,
                    usage_count=0
                ),
                # Evening Twilight
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="evening-twilight",
                    name="Evening Twilight",
                    description="Dramatic twilight with warm lights",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, spectacular evening twilight, beautiful sunset sky with pink purple and orange colors, dramatic clouds with sunset glow, golden hour warm lighting, all exterior lights warmly glowing, landscape lighting activated, pathway lights illuminated, pool lights if applicable, warm windows glowing from interior, luxury twilight presentation, professional blue hour photography, high-end real estate twilight shot, magazine quality composition",
                    negative_prompt="harsh daylight, morning sun, midday light, completely dark night, overcast gray sky, no lights on, lights not activated, dark windows, poor lighting balance, cluttered yard, cars visible, trash cans, amateur photo, blown out windows",
                    preview_image_url="/api/v1/styles/templates/realestate/evening-twilight/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/evening-twilight/thumbnail",
                    is_active=True,
                    display_order=7,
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
                    display_order=8,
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
            print("✅ Successfully added real estate style with 8 templates:")
            print("   - Picture Essential (MLS corrections)")
            print("   - 4 Seasonal: Spring, Summer, Autumn, Winter")
            print("   - 2 Time of Day: Morning Light, Evening Twilight")  
            print("   - Indoor Enhancement (virtual staging)")
            
        except Exception as e:
            print(f"❌ Error adding real estate style: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(add_realestate_style())