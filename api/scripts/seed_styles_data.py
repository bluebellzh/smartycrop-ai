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
                    task_type="imageInference",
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
                    },
                    cost_per_generation=0.0,
                    max_resolution=2048
                ),
                AIModel(
                    id=uuid.uuid4(),
                    code="kontext_dev",
                    model_id="runware:106@1",
                    name="FLUX.1 Kontext [dev]",
                    provider="runware",
                    task_type="imageInference",
                    supports_styles=["one-line", "watercolor", "oil-painting"],
                    is_premium=False,
                    is_active=True,
                    default_parameters={
                        "steps": 30,
                        "CFGScale": 5.0,
                        "strength": 0.65,
                        "outputQuality": 85,
                        "outputFormat": "PNG"
                    },
                    cost_per_generation=0.0,
                    max_resolution=2048
                ),
                AIModel(
                    id=uuid.uuid4(),
                    code="kontext_pro",
                    model_id="bfl:3@1",
                    name="FLUX.1 Kontext [pro]",
                    provider="runware",
                    task_type="imageInference",
                    supports_styles=["one-line", "watercolor", "oil-painting", "sketch", "anime", "portrait", "professional"],
                    is_premium=True,
                    is_active=True,
                    default_parameters={
                        "strength": 0.75,
                        "outputQuality": 95,
                        "outputFormat": "PNG"
                    },
                    cost_per_generation=0.0,
                    max_resolution=2048
                ),
                AIModel(
                    id=uuid.uuid4(),
                    code="seededit_3",
                    model_id="bytedance:4@1",
                    name="SeedEdit 3.0",
                    provider="runware",
                    task_type="imageInference",
                    supports_styles=["one-line", "watercolor", "oil-painting", "sketch", "anime", "portrait", "professional"],
                    is_premium=False,
                    is_active=True,
                    default_parameters={
                        "taskType": "imageInference",
                        "CFGScale": 5.5,
                        "outputQuality": 85,
                        "outputFormat": "JPEG",
                        "numberResults": 1,
                        "outputType": ["dataURI", "URL"],
                        "includeCost": True,
                        "advancedFeatures": {
                            "guidanceEndStepPercentage": 75
                        }
                    },
                    cost_per_generation=0.0,
                    max_resolution=1024
                ),
                AIModel(
                    id=uuid.uuid4(),
                    code="google_gemini_flash",
                    model_id="google:4@1",
                    name="Google Gemini Flash Image 2.5",
                    provider="runware",
                    task_type="imageInference",
                    supports_styles=["one-line", "watercolor", "oil-painting", "sketch", "anime", "portrait", "professional", "hairstyle", "realestate"],
                    supports_negative_prompt=True,  # Google's model supports negative prompts
                    is_premium=True,
                    is_active=True,
                    default_parameters={
                        "taskType": "imageInference",
                        "numberResults": 1,
                        "outputType": ["dataURI", "URL"],
                        "outputFormat": "JPEG",
                        "outputQuality": 85,
                        "includeCost": True,
                        "CFGScale": 5.5,
                        "supportsNegativePrompt": True
                    },
                    cost_per_generation=0.0,
                    max_resolution=2048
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
                            default_model="kontext_dev",
                            default_prompt="continuous single line drawing, minimalist style, simple clean lines, artistic sketch",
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
                            default_model="kontext_pro",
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
                            default_model="kontext_dev",
                            default_prompt="keep the same people, make it clean vector art style, flat colors, smooth outlines, clean background, neutral pastel backdrop, warm and cheerful mood.",
                            preview_image_url="/api/v1/styles/templates/one-line/detailed/preview",
                            thumbnail_image_url="/api/v1/styles/templates/one-line/detailed/thumbnail",
                            is_active=True,
                            display_order=3,
                            usage_count=0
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
                            default_model="seededit_3",
                            default_prompt="keep the same object, minimal watercolor illustration, strong clean black ink outlines, defined contour lines around face and fur, soft watercolor brush fills inside the outlines, clean white background, bright and clean style",
                            preview_image_url="/api/v1/styles/templates/watercolor/soft/preview",
                            thumbnail_image_url="/api/v1/styles/templates/watercolor/soft/thumbnail",
                            is_active=True,
                            display_order=1,
                            usage_count=0
                        ),
                        StyleTemplate(
                            code="vibrant",
                            name="Vibrant",
                            description="Bold, saturated colors",
                            default_model="seededit_3",
                            default_prompt="keep the same object, digital watercolor portrait, hand-drawn ink outlines with soft watercolor brush strokes, textured paper background, detailed fur and expressive eyes, warm and playful style, cute and artistic illustration, vibrant but gentle colors",
                            preview_image_url="/api/v1/styles/templates/watercolor/vibrant/preview",
                            thumbnail_image_url="/api/v1/styles/templates/watercolor/vibrant/thumbnail",
                            is_active=True,
                            display_order=2,
                            usage_count=0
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
                            display_order=3,
                            usage_count=0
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
                            default_model="seededit_3",
                            default_prompt="keep the same object, minimal oil painting illustration, strong clean black ink outlines, defined contour lines around face and fur, soft oil brush fills inside the outlines, clean white background, bright and clean style",
                            preview_image_url="/api/v1/styles/templates/oil-painting/impressionist/preview",
                            thumbnail_image_url="/api/v1/styles/templates/oil-painting/impressionist/thumbnail",
                            is_active=True,
                            display_order=1,
                            usage_count=0
                        ),
                    ]
                },
                {
                    "style": Style(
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
                    ),
                    "templates": [
                        StyleTemplate(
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
                },
                {
                    "style": Style(
                        id=uuid.uuid4(),
                        code="realestate",
                        name="Real Estate Enhancement",
                        description="Professional photo editing for property listings",
                        gradient="linear-gradient(135deg, #3b82f6 0%, #8b5cf6 100%)",
                        icon="🏡",
                        generation_cost=2,
                        hd_download_cost=2,
                        is_active=True,
                        display_order=5
                    ),
                    "templates": [
                        StyleTemplate(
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
            print(f"  - {len(models)} AI models (flux_dev, kontext_dev, kontext_pro, seededit_3, google_gemini_flash)")
            print(f"  - {len(styles_data)} styles (one-line, watercolor, oil-painting, professional, realestate)")
            print(f"  - {sum(len(s['templates']) for s in styles_data)} templates")
            
        except Exception as e:
            print(f"❌ Error seeding data: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(seed_styles_data())