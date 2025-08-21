#!/usr/bin/env python3
"""
Update all template prompts to match the latest specifications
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

# Template updates matching the user's request
TEMPLATE_UPDATES = {
    "one-line": {
        "minimal": {
            "prompt": "continuous single line drawing, minimalist style, simple clean lines, artistic sketch",
            "default_model": "flux_dev"
        },
        "outline": {
            "prompt": "keep the same people, minimalist line art, simple black outlines, flat solid colours for clothing, clean white background, soft shadows, elegant and warm atmosphere",
            "default_model": "flux_dev"
        },
        "detailed": {
            "prompt": "keep the same people, make it clean vector art style, flat colors, smooth outlines, clean background, neutral pastel backdrop, warm and cheerful mood.",
            "default_model": "flux_dev"
        }
    },
    "watercolor": {
        "soft": {
            "prompt": "keep the same object, minimal watercolor illustration, strong clean black ink outlines, defined contour lines around face and fur, soft watercolor brush fills inside the outlines, clean white background, bright and clean style",
            "default_model": "flux_dev"
        },
        "vibrant": {
            "prompt": "keep the same object, digital watercolor portrait, hand-drawn ink outlines with soft watercolor brush strokes, textured paper background, detailed fur and expressive eyes, warm and playful style, cute and artistic illustration, vibrant but gentle colors",
            "default_model": "flux_dev"
        }
    },
    "oil-painting": {
        "impressionist": {
            "prompt": "keep the same object, minimal oil painting illustration, strong clean black ink outlines, defined contour lines around face and fur, soft oil brush fills inside the outlines, clean white background, bright and clean style",
            "default_model": "flux_dev"
        },
        "realistic": {
            "prompt": "oil painting, realistic style, detailed rendering, lifelike textures, classical art",
            "default_model": "kontext_pro"
        }
    }
}

async def update_all_templates():
    """Update all templates with new prompts and models"""
    
    async with AsyncSession(engine) as db:
        try:
            print("🎨 Updating All Style Templates")
            print("=" * 50)
            
            updated_count = 0
            
            for style_code, templates in TEMPLATE_UPDATES.items():
                # Find the style
                result = await db.execute(
                    select(Style).where(Style.code == style_code)
                )
                style = result.scalar_one_or_none()
                
                if not style:
                    print(f"⚠️  Style not found: {style_code}")
                    continue
                
                print(f"\n📁 Style: {style.name} ({style_code})")
                
                for template_code, updates in templates.items():
                    # Find the template
                    result = await db.execute(
                        select(StyleTemplate)
                        .where(StyleTemplate.style_id == style.id)
                        .where(StyleTemplate.code == template_code)
                    )
                    template = result.scalar_one_or_none()
                    
                    if not template:
                        print(f"  ❌ Template not found: {template_code}")
                        continue
                    
                    # Update fields
                    changed = False
                    
                    if "prompt" in updates and template.default_prompt != updates["prompt"]:
                        template.default_prompt = updates["prompt"]
                        changed = True
                        print(f"  ✅ Updated prompt for {template_code}")
                    
                    if "default_model" in updates and template.default_model != updates["default_model"]:
                        template.default_model = updates["default_model"]
                        changed = True
                        print(f"  ✅ Updated model for {template_code} to {updates['default_model']}")
                    
                    if changed:
                        updated_count += 1
                    else:
                        print(f"  ℹ️  No changes needed for {template_code}")
            
            # Commit all changes
            await db.commit()
            print("\n" + "=" * 50)
            print(f"✅ Successfully updated {updated_count} templates!")
            
        except Exception as e:
            print(f"\n❌ Error updating templates: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(update_all_templates())