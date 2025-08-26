#!/usr/bin/env python3
"""
Add a new watercolor template to existing style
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
import uuid

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def add_botanical_template():
    """Add botanical template to watercolor style"""
    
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
            
            # Check if botanical template already exists
            result = await db.execute(
                select(StyleTemplate).where(
                    StyleTemplate.style_id == watercolor_style.id,
                    StyleTemplate.code == "botanical"
                )
            )
            existing = result.scalar_one_or_none()
            
            if existing:
                print("Botanical template already exists!")
                return
            
            # Add new botanical template
            botanical_template = StyleTemplate(
                id=uuid.uuid4(),
                style_id=watercolor_style.id,
                code="botanical",
                name="Botanical",
                description="Nature-inspired with floral elements",
                default_model="flux_dev",
                default_prompt="watercolor botanical illustration, delicate floral elements, natural organic shapes, soft translucent layers, botanical art style",
                preview_image_url="/api/v1/styles/templates/watercolor/botanical/preview",
                thumbnail_image_url="/api/v1/styles/templates/watercolor/botanical/thumbnail",
                is_active=True,
                display_order=3,
                usage_count=0
            )
            
            db.add(botanical_template)
            await db.commit()
            print("✅ Successfully added botanical template to watercolor style!")
            
        except Exception as e:
            print(f"Error adding template: {e}")
            await db.rollback()

if __name__ == "__main__":
    asyncio.run(add_botanical_template())