#!/usr/bin/env python3
"""
Update botanical template to portrait template
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select
from app.models.database import Style, StyleTemplate

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def update_to_portrait_template():
    """Update botanical template to portrait template"""
    
    async with AsyncSession(engine) as db:
        try:
            # Find watercolor style
            result = await db.execute(
                select(Style).where(Style.code == "watercolor")
            )
            watercolor_style = result.scalar_one_or_none()
            
            if not watercolor_style:
                print("Watercolor style not found!")
                return
            
            # Find botanical template
            result = await db.execute(
                select(StyleTemplate).where(
                    StyleTemplate.style_id == watercolor_style.id,
                    StyleTemplate.code == "botanical"
                )
            )
            botanical_template = result.scalar_one_or_none()
            
            if not botanical_template:
                print("Botanical template not found!")
                return
            
            # Update to portrait template
            botanical_template.code = "portrait"
            botanical_template.name = "Portrait"
            botanical_template.description = "Watercolor portrait style"
            botanical_template.default_model = "seededit_3"
            botanical_template.default_prompt = "keep the same object, digital watercolor portrait, hand-drawn ink outlines with soft watercolor brush strokes, textured paper background, detailed hair and expressive eyes, bright and clean style, soft shadows, elegant and warm atmosphere"
            botanical_template.preview_image_url = "/api/v1/styles/templates/watercolor/portrait/preview"
            botanical_template.thumbnail_image_url = "/api/v1/styles/templates/watercolor/portrait/thumbnail"
            
            await db.commit()
            print("✅ Successfully updated botanical to portrait template!")
            print("   - Code: portrait")
            print("   - Model: seededit_3")
            print("   - Prompt updated")
            
        except Exception as e:
            print(f"Error updating template: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(update_to_portrait_template())