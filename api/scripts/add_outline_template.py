#!/usr/bin/env python3
"""
Add the new outline template to the one-line style
"""
import asyncio
import sys
import os
import uuid
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select, update
from app.models.database import Style, StyleTemplate

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def add_outline_template():
    """Add outline template to one-line style"""
    
    async with AsyncSession(engine) as db:
        try:
            # Find the one-line style
            result = await db.execute(
                select(Style).where(Style.code == "one-line")
            )
            style = result.scalar_one_or_none()
            
            if not style:
                print("❌ One-line style not found!")
                return
            
            # Check if outline template already exists
            result = await db.execute(
                select(StyleTemplate)
                .where(StyleTemplate.style_id == style.id)
                .where(StyleTemplate.code == "outline")
            )
            existing = result.scalar_one_or_none()
            
            if existing:
                print("ℹ️  Outline template already exists, updating...")
                existing.name = "Outline"
                existing.description = "Clean outlines with flat colors"
                existing.default_prompt = "keep the same people, minimalist line art, simple black outlines, flat solid colours for clothing, clean white background, soft shadows, elegant and warm atmosphere"
                existing.display_order = 2
                existing.is_active = True
            else:
                print("✅ Adding new outline template...")
                outline_template = StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=style.id,
                    code="outline",
                    name="Outline",
                    description="Clean outlines with flat colors",
                    default_model="flux_dev",
                    default_prompt="keep the same people, minimalist line art, simple black outlines, flat solid colours for clothing, clean white background, soft shadows, elegant and warm atmosphere",
                    preview_image_url="/api/v1/styles/templates/one-line/outline/preview",
                    thumbnail_image_url="/api/v1/styles/templates/one-line/outline/thumbnail",
                    is_active=True,
                    display_order=2,
                    usage_count=0
                )
                db.add(outline_template)
            
            # Update detailed template display order to 3
            result = await db.execute(
                select(StyleTemplate)
                .where(StyleTemplate.style_id == style.id)
                .where(StyleTemplate.code == "detailed")
            )
            detailed = result.scalar_one_or_none()
            
            if detailed:
                detailed.display_order = 3
                print("✅ Updated detailed template display order to 3")
            
            await db.commit()
            print("✅ Successfully added/updated outline template!")
            
        except Exception as e:
            print(f"❌ Error adding outline template: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(add_outline_template())