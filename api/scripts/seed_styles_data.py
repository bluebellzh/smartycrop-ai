#!/usr/bin/env python3
"""
Seed initial data for styles, templates, and AI models
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load .env file before importing app modules
from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import text, select, func
from app.models.database import Style, StyleTemplate, AIModel
import uuid
from datetime import datetime

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def seed_styles_data():
    """Seed initial styles, templates, and models"""
    
    async with AsyncSession(engine) as db:
        try:
            # Check if data already exists
            result = await db.execute(select(func.count()).select_from(Style))
            existing_count = result.scalar()
            if existing_count and existing_count > 0:
                print("Styles data already exists, skipping seed")
                return
            
            # Create AI Models
            models = [
                AIModel(
                    id=uuid.uuid4(),
                    code="flux_dev",
                    model_id="civitai:133005@348913",
                    name="Flux Dev",
                    provider="runware",
                    supports_styles=["one-line", "watercolor", "oil-painting", "sketch", "anime"],
                    is_premium=False,
                    is_active=True,
                    default_parameters={
                        "steps": 30,
                        "guidanceScale": 7.0,
                        "strength": 0.7,
                        "outputQuality": 90,
                        "outputFormat": "PNG",
                        "width": 1024,
                        "height": 1024
                    }
                ),
                AIModel(
                    id=uuid.uuid4(),
                    code="kontext_dev",
                    model_id="runware:106@1",
                    name="FLUX.1 Kontext [dev]",
                    provider="runware",
                    supports_styles=["one-line", "watercolor", "oil-painting"],
                    is_premium=False,
                    is_active=True,
                    default_parameters={
                        "steps": 25,
                        "CFGScale": 5.0,
                        "strength": 0.65,
                        "outputQuality": 85,
                        "outputFormat": "PNG"
                    }
                ),
                AIModel(
                    id=uuid.uuid4(),
                    code="kontext_pro",
                    model_id="bfl:3@1",
                    name="FLUX.1 Kontext [pro]",
                    provider="runware",
                    supports_styles=["one-line", "watercolor", "oil-painting", "sketch", "anime", "portrait"],
                    is_premium=True,
                    is_active=True,
                    default_parameters={
                        "steps": 40,
                        "CFGScale": 7.5,
                        "strength": 0.75,
                        "outputQuality": 95,
                        "outputFormat": "PNG"
                    }
                )
            ]
            
            for model in models:
                db.add(model)
            
            # Create Styles with Templates
            styles_data = [
                {
                    "style": Style(
                        id=uuid.uuid4(),
                        code="one-line",
                        name="One-Line Drawing",
                        description="Continuous single line art style",
                        gradient="linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
                        icon="✏️",
                        generation_cost=2,
                        hd_download_cost=2,
                        is_active=True,
                        display_order=1
                    ),
                    "templates": [
                        StyleTemplate(
                            code="minimal",
                            name="Minimal",
                            description="Simple, clean lines",
                            default_model="flux_dev",
                            default_prompt="continuous single line drawing, minimalist style, simple clean lines",
                            preview_image_url="/api/v1/styles/templates/one-line/minimal/preview",
                            thumbnail_image_url="/api/v1/styles/templates/one-line/minimal/thumbnail",
                            is_active=True,
                            display_order=1,
                            usage_count=0
                        ),
                        StyleTemplate(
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
                        ),
                        StyleTemplate(
                            code="detailed",
                            name="Detailed",
                            description="Complex line patterns",
                            default_model="flux_dev",
                            default_prompt="continuous single line drawing, detailed intricate patterns, complex line work",
                            preview_image_url="/api/v1/styles/templates/one-line/detailed/preview",
                            thumbnail_image_url="/api/v1/styles/templates/one-line/detailed/thumbnail",
                            is_active=True,
                            display_order=3
                        )
                    ]
                },
                {
                    "style": Style(
                        id=uuid.uuid4(),
                        code="watercolor",
                        name="Watercolor Painting",
                        description="Soft, flowing watercolor art",
                        gradient="linear-gradient(135deg, #fa709a 0%, #fee140 100%)",
                        icon="🎨",
                        generation_cost=2,
                        hd_download_cost=2,
                        is_active=True,
                        display_order=2
                    ),
                    "templates": [
                        StyleTemplate(
                            code="soft",
                            name="Soft Wash",
                            description="Light, dreamy colors",
                            default_model="flux_dev",
                            default_prompt="watercolor painting, soft wash technique, light dreamy colors, gentle blending",
                            preview_image_url="/api/v1/styles/templates/watercolor/soft/preview",
                            thumbnail_image_url="/api/v1/styles/templates/watercolor/soft/thumbnail",
                            is_active=True,
                            display_order=1
                        ),
                        StyleTemplate(
                            code="vibrant",
                            name="Vibrant",
                            description="Bold, saturated colors",
                            default_model="flux_dev",
                            default_prompt="watercolor painting, vibrant bold colors, high saturation, dynamic brushwork",
                            preview_image_url="/api/v1/styles/templates/watercolor/vibrant/preview",
                            thumbnail_image_url="/api/v1/styles/templates/watercolor/vibrant/thumbnail",
                            is_active=True,
                            display_order=2
                        ),
                        StyleTemplate(
                            code="portrait",
                            name="Portrait",
                            description="Watercolor portrait style",
                            default_model="seededit_3",
                            default_prompt="keep the same object, digital watercolor portrait, hand-drawn ink outlines with soft watercolor brush strokes, textured paper background, detailed hair and expressive eyes, bright and clean style, soft shadows, elegant and warm atmosphere",
                            preview_image_url="/api/v1/styles/templates/watercolor/portrait/preview",
                            thumbnail_image_url="/api/v1/styles/templates/watercolor/portrait/thumbnail",
                            is_active=True,
                            display_order=3
                        )
                    ]
                },
                {
                    "style": Style(
                        id=uuid.uuid4(),
                        code="oil-painting",
                        name="Oil Painting",
                        description="Classic oil painting style",
                        gradient="linear-gradient(135deg, #f093fb 0%, #f5576c 100%)",
                        icon="🖼️",
                        generation_cost=2,
                        hd_download_cost=2,
                        is_active=True,
                        display_order=3
                    ),
                    "templates": [
                        StyleTemplate(
                            code="impressionist",
                            name="Impressionist",
                            description="Loose brushwork, light effects",
                            default_model="flux_dev",
                            default_prompt="oil painting, impressionist style, loose brushwork, light and color effects",
                            preview_image_url="/api/v1/styles/templates/oil-painting/impressionist/preview",
                            thumbnail_image_url="/api/v1/styles/templates/oil-painting/impressionist/thumbnail",
                            is_active=True,
                            display_order=1
                        ),
                        StyleTemplate(
                            code="realistic",
                            name="Realistic",
                            description="Detailed, lifelike rendering",
                            default_model="kontext_pro",
                            default_prompt="oil painting, realistic style, detailed rendering, lifelike textures",
                            preview_image_url="/api/v1/styles/templates/oil-painting/realistic/preview",
                            thumbnail_image_url="/api/v1/styles/templates/oil-painting/realistic/thumbnail",
                            is_active=True,
                            display_order=2
                        )
                    ]
                }
            ]
            
            # Add styles and templates
            for style_data in styles_data:
                style = style_data["style"]
                db.add(style)
                
                for template in style_data["templates"]:
                    template.id = uuid.uuid4()
                    template.style_id = style.id
                    db.add(template)
            
            # Commit all changes
            await db.commit()
            print("✅ Successfully seeded styles data:")
            print(f"  - {len(models)} AI models")
            print(f"  - {len(styles_data)} styles")
            print(f"  - {sum(len(s['templates']) for s in styles_data)} templates")
            
        except Exception as e:
            print(f"❌ Error seeding data: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(seed_styles_data())