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
                # Spring Morning
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="spring-morning",
                    name="Spring Morning",
                    description="Fresh spring morning with blooming flowers",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, beautiful spring morning, crystal clear blue sky with soft white clouds, bright morning sunlight, fresh spring atmosphere, blooming flowers in garden, cherry blossoms or spring flowers, vibrant green lawn, fresh cut grass, colorful flower beds, tulips and daffodils, morning dew on grass, clean crisp air feeling, well-maintained property, attractive curb appeal, professional composition, high quality image",
                    negative_prompt="overcast sky, gray clouds, stormy weather, dull sky, dark shadows, poor lighting, dead plants, brown grass, bare patches, autumn leaves, winter scene, evening lighting, cluttered yard, messy landscaping, cars in driveway, trash cans visible, amateur photo, poor quality",
                    preview_image_url="/api/v1/styles/templates/realestate/spring-morning/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/spring-morning/thumbnail",
                    is_active=True,
                    display_order=2,
                    usage_count=0
                ),
                # Spring Evening
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="spring-evening",
                    name="Spring Evening",
                    description="Romantic spring twilight with warm lights",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, beautiful spring evening, stunning twilight sky with pink and purple sunset colors, warm golden hour lighting, exterior lights warmly glowing, landscape lighting activated, blooming spring flowers, cherry blossoms visible, fresh green lawn, colorful flower beds illuminated, romantic evening atmosphere, luxury home presentation, dramatic sky with wispy clouds, professional twilight photography, high-end real estate image",
                    negative_prompt="harsh daylight, midday sun, overcast sky, dark night, no lights on, dead plants, brown grass, autumn scene, winter elements, morning lighting, cluttered yard, cars visible, trash cans, poor composition, amateur photo, blown out windows",
                    preview_image_url="/api/v1/styles/templates/realestate/spring-evening/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/spring-evening/thumbnail",
                    is_active=True,
                    display_order=3,
                    usage_count=0
                ),
                # Summer Morning
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="summer-morning",
                    name="Summer Morning",
                    description="Bright summer morning with lush greenery",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, gorgeous summer morning, brilliant blue sky with fluffy white clouds, bright morning sunshine, lush green lawn perfectly manicured, abundant green foliage, full leafy trees, vibrant summer flowers, colorful garden in full bloom, fresh and inviting atmosphere, sparkling clean property, excellent curb appeal, professional composition, magazine quality image",
                    negative_prompt="overcast sky, rain, storms, dull colors, brown grass, dead plants, bare trees, autumn colors, winter scene, evening lighting, shadows too harsh, cluttered yard, vehicles in view, garbage bins visible, poor maintenance, amateur photography",
                    preview_image_url="/api/v1/styles/templates/realestate/summer-morning/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/summer-morning/thumbnail",
                    is_active=True,
                    display_order=4,
                    usage_count=0
                ),
                # Summer Evening
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="summer-evening",
                    name="Summer Evening",
                    description="Golden summer twilight with warm ambiance",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, spectacular summer evening, beautiful twilight sky with orange and pink sunset, golden hour warm lighting, all exterior and landscape lights glowing warmly, lush summer vegetation, full green trees and bushes, manicured lawn, pool lights if applicable, outdoor living spaces illuminated, luxury evening presentation, dramatic clouds with sunset colors, high-end twilight photography, magazine worthy composition",
                    negative_prompt="harsh midday sun, morning light, completely dark night, overcast gray sky, no lights activated, dead vegetation, brown lawn, bare branches, winter elements, cluttered spaces, cars in frame, trash visible, poor lighting balance, amateur photo quality",
                    preview_image_url="/api/v1/styles/templates/realestate/summer-evening/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/summer-evening/thumbnail",
                    is_active=True,
                    display_order=5,
                    usage_count=0
                ),
                # Autumn Morning
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="autumn-morning",
                    name="Autumn Morning",
                    description="Crisp fall morning with colorful foliage",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, beautiful autumn morning, clear blue sky with white clouds, bright morning light, spectacular fall foliage, trees with red orange and yellow leaves, some colorful leaves on well-maintained lawn, autumn flowers like mums and asters, crisp clean atmosphere, cozy and inviting property, excellent maintenance despite season, professional composition, high quality image",
                    negative_prompt="overcast dull sky, rain, fog, too many leaves on ground, unkempt lawn, bare branches, dead plants, winter snow, spring flowers, evening lighting, messy yard, vehicles visible, trash cans in view, poor property maintenance, amateur photo",
                    preview_image_url="/api/v1/styles/templates/realestate/autumn-morning/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/autumn-morning/thumbnail",
                    is_active=True,
                    display_order=6,
                    usage_count=0
                ),
                # Winter Morning
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=realestate_style.id,
                    code="winter-morning",
                    name="Winter Morning",
                    description="Pristine winter morning with fresh snow",
                    default_model="flux_dev",
                    default_prompt="professional real estate exterior photography, pristine winter morning, crystal clear blue sky with white clouds, bright winter sunlight, fresh clean snow on roof and landscape, evergreen trees and winter interest plants, well-maintained property despite winter, cleared walkways and driveway, sparkling snow in sunlight, cozy and inviting home, smoke from chimney if applicable, professional winter photography, high quality composition",
                    negative_prompt="gray overcast sky, blizzard, heavy snowfall, dirty snow, unshoveled paths, dead plants visible, autumn leaves, spring flowers, evening lighting, unkempt property, vehicles stuck in snow, trash cans visible, poor winter maintenance, amateur photo quality",
                    preview_image_url="/api/v1/styles/templates/realestate/winter-morning/preview",
                    thumbnail_image_url="/api/v1/styles/templates/realestate/winter-morning/thumbnail",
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
            print("✅ Successfully added real estate style with 8 templates (Picture Essential + 6 Seasonal + Indoor Enhancement)")
            
        except Exception as e:
            print(f"❌ Error adding real estate style: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(add_realestate_style())