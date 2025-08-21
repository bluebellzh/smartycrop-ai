#!/usr/bin/env python3
"""
Add the realistic template to the oil-painting style
"""
import asyncio
import sys
import os
import uuid
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select
from app.models.database import Style, StyleTemplate

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def add_realistic_template():
    """Add realistic template to oil-painting style"""
    
    async with AsyncSession(engine) as db:
        try:
            # Find the oil-painting style
            result = await db.execute(
                select(Style).where(Style.code == "oil-painting")
            )
            style = result.scalar_one_or_none()
            
            if not style:
                print("❌ Oil-painting style not found!")
                return
            
            # Check if realistic template already exists
            result = await db.execute(
                select(StyleTemplate)
                .where(StyleTemplate.style_id == style.id)
                .where(StyleTemplate.code == "realistic")
            )
            existing = result.scalar_one_or_none()
            
            if existing:
                print("ℹ️  Realistic template already exists, updating...")
                existing.name = "Realistic"
                existing.description = "Detailed, lifelike rendering"
                existing.default_prompt = "oil painting, realistic style, detailed rendering, lifelike textures, classical art"
                existing.default_model = "kontext_pro"
                existing.display_order = 2
                existing.is_active = True
                existing.preview_image_url = "/api/v1/styles/templates/oil-painting/realistic/preview"
                existing.thumbnail_image_url = "/api/v1/styles/templates/oil-painting/realistic/thumbnail"
            else:
                print("✅ Adding new realistic template...")
                realistic_template = StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=style.id,
                    code="realistic",
                    name="Realistic",
                    description="Detailed, lifelike rendering",
                    default_model="kontext_pro",
                    default_prompt="oil painting, realistic style, detailed rendering, lifelike textures, classical art",
                    preview_image_url="/api/v1/styles/templates/oil-painting/realistic/preview",
                    thumbnail_image_url="/api/v1/styles/templates/oil-painting/realistic/thumbnail",
                    is_active=True,
                    display_order=2,
                    usage_count=0
                )
                db.add(realistic_template)
            
            await db.commit()
            print("✅ Successfully added/updated realistic template!")
            
        except Exception as e:
            print(f"❌ Error adding realistic template: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(add_realistic_template())