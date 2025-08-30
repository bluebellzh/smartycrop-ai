#!/usr/bin/env python3
"""
Add professional style to the database
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load .env file before importing app modules
from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select
from app.models.database import Style, StyleTemplate, AIModel
import uuid
from datetime import datetime

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def add_professional_style():
    """Add professional style to database"""
    
    async with AsyncSession(engine) as db:
        try:
            # Check if professional style already exists
            result = await db.execute(select(Style).where(Style.code == "professional"))
            existing_style = result.scalar_one_or_none()
            
            if existing_style:
                print("Professional style already exists, skipping")
                return
            
            # First, update AI models to support professional style
            # Update kontext_pro
            result = await db.execute(select(AIModel).where(AIModel.code == "kontext_pro"))
            kontext_pro = result.scalar_one_or_none()
            if kontext_pro:
                if "professional" not in kontext_pro.supports_styles:
                    kontext_pro.supports_styles.append("professional")
                    print("✅ Updated kontext_pro to support professional style")
            
            # Update seededit_3
            result = await db.execute(select(AIModel).where(AIModel.code == "seededit_3"))
            seededit_3 = result.scalar_one_or_none()
            if seededit_3:
                if "professional" not in seededit_3.supports_styles:
                    seededit_3.supports_styles.append("professional")
                    print("✅ Updated seededit_3 to support professional style")
            
            # Create Professional Style
            professional_style = Style(
                id=uuid.uuid4(),
                code="professional",
                name="Professional",
                description="Professional headshots for LinkedIn and business use",
                gradient="linear-gradient(135deg, #4a5568 0%, #2d3748 100%)",
                icon="💼",
                generation_cost=2,
                hd_download_cost=2,
                is_active=True,
                display_order=4
            )
            db.add(professional_style)
            
            # Create templates
            templates = [
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=professional_style.id,
                    code="male",
                    name="Professional Male",
                    description="Professional male business portrait",
                    default_model="kontext_pro",
                    default_prompt="professional corporate headshot portrait, upper body, natural smile, looking directly at camera, elegant business attire, clean and minimal background, soft natural lighting, sharp focus, suitable for Linkedin and company website, subtle depth of field.",
                    preview_image_url="/api/v1/styles/templates/professional/male/preview",
                    thumbnail_image_url="/api/v1/styles/templates/professional/male/thumbnail",
                    is_active=True,
                    display_order=1,
                    usage_count=0
                ),
                StyleTemplate(
                    id=uuid.uuid4(),
                    style_id=professional_style.id,
                    code="female",
                    name="Professional Female",
                    description="Professional female business portrait",
                    default_model="kontext_pro",
                    default_prompt="professional corporate headshot portrait, upper body, natural smile, looking directly at camera, light grey coloured feminine business attire, clean and minimal background, soft natural lighting, sharp focus, suitable for Linkedin and company website, subtle depth of field.",
                    preview_image_url="/api/v1/styles/templates/professional/female/preview",
                    thumbnail_image_url="/api/v1/styles/templates/professional/female/thumbnail",
                    is_active=True,
                    display_order=2,
                    usage_count=0
                )
            ]
            
            for template in templates:
                db.add(template)
            
            # Commit all changes
            await db.commit()
            print("✅ Successfully added professional style:")
            print(f"  - Style: Professional (LinkedIn & Business)")
            print(f"  - Templates: Male, Female")
            print(f"  - Default Model: kontext_pro")
            
        except Exception as e:
            print(f"❌ Error adding professional style: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(add_professional_style())