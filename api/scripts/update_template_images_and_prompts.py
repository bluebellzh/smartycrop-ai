#!/usr/bin/env python3
"""
Script to update template images and prompts for styles.

This script allows you to:
1. Upload preview images for each template
2. Update the prompts used for style generation
"""
import asyncio
import sys
import os
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select
from app.models.database import Style, StyleTemplate
from app.services.template_storage_service import TemplateStorageService

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

# Define your template updates here
TEMPLATE_UPDATES = {
    "one-line": {
        "minimal": {
            "prompt": "continuous single line drawing, minimalist style, simple clean lines, artistic sketch",
            "image_path": "/path/to/minimal-preview.jpg",  # Update with actual path
            "default_model": "flux_dev"  # Optional: specify default AI model
        },
        "outline": {
            "prompt": "keep the same people, minimalist line art, simple black outlines, flat solid colours for clothing, clean white background, soft shadows, elegant and warm atmosphere",
            "image_path": "/path/to/outline-preview.jpg",  # Update with actual path
            "default_model": "flux_dev"
        },
        "detailed": {
            "prompt": "keep the same people, make it clean vector art style, flat colors, smooth outlines, clean background, neutral pastel backdrop, warm and cheerful mood.",
            "image_path": "/path/to/detailed-preview.jpg",  # Update with actual path
            "default_model": "flux_dev"
        }
    },
    "watercolor": {
        "soft": {
            "prompt": "keep the same object, minimal watercolor illustration, strong clean black ink outlines, defined contour lines around face and fur, soft watercolor brush fills inside the outlines, clean white background, bright and clean style",
            "image_path": "/path/to/soft-preview.jpg",  # Update with actual path
            "default_model": "flux_dev"
        },
        "vibrant": {
            "prompt": "keep the same object, digital watercolor portrait, hand-drawn ink outlines with soft watercolor brush strokes, textured paper background, detailed fur and expressive eyes, warm and playful style, cute and artistic illustration, vibrant but gentle colors",
            "image_path": "/path/to/vibrant-preview.jpg",  # Update with actual path
            "default_model": "flux_dev"
        },
        "portrait": {
            "prompt": "keep the same object, digital watercolor portrait, hand-drawn ink outlines with soft watercolor brush strokes, textured paper background, detailed hair and expressive eyes, bright and clean style, soft shadows, elegant and warm atmosphere",
            "image_path": "/path/to/vibrant-preview.jpg",  # Update with actual path
            "default_model": "flux_dev"
        }
    },
    "oil-painting": {
        "impressionist": {
            "prompt": "keep the same object, minimal oil painting illustration, strong clean black ink outlines, defined contour lines around face and fur, soft oil brush fills inside the outlines, clean white background, bright and clean style",
            "image_path": "/path/to/impressionist-preview.jpg",  # Update with actual path
            "default_model": "flux_dev"
        },
        "realistic": {
            "prompt": "oil painting, realistic style, detailed rendering, lifelike textures, classical art",
            "image_path": "/path/to/realistic-preview.jpg",  # Update with actual path
            "default_model": "kontext_pro"  # Premium model for realistic style
        }
    }
}

async def update_template(db: AsyncSession, style_code: str, template_code: str, updates: dict):
    """Update a single template with new prompt and/or image"""
    
    # Find the template
    result = await db.execute(
        select(StyleTemplate)
        .join(Style)
        .where(Style.code == style_code)
        .where(StyleTemplate.code == template_code)
    )
    template = result.scalar_one_or_none()
    
    if not template:
        print(f"❌ Template not found: {style_code}/{template_code}")
        return False
    
    # Update prompt if provided
    if "prompt" in updates:
        template.default_prompt = updates["prompt"]
        print(f"✅ Updated prompt for {style_code}/{template_code}")
    
    # Update default model if provided
    if "default_model" in updates:
        template.default_model = updates["default_model"]
        print(f"✅ Updated default model for {style_code}/{template_code} to {updates['default_model']}")
    
    # Update image if provided and exists
    if "image_path" in updates:
        image_path = Path(updates["image_path"])
        if image_path.exists():
            # Read image data
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            # Save to storage
            preview_url, thumbnail_url = await TemplateStorageService.save_template_preview(
                style_code, template_code, image_data
            )
            
            # Update database URLs
            template.preview_image_url = f"/api/v1/styles/templates/{style_code}/{template_code}/preview"
            template.thumbnail_image_url = f"/api/v1/styles/templates/{style_code}/{template_code}/thumbnail"
            
            print(f"✅ Updated images for {style_code}/{template_code}")
        else:
            print(f"⚠️  Image not found: {updates['image_path']}")
    
    return True

async def main():
    """Main update function"""
    
    async with AsyncSession(engine) as db:
        try:
            print("🎨 Updating Style Templates")
            print("=" * 50)
            
            # Process each style and template
            for style_code, templates in TEMPLATE_UPDATES.items():
                print(f"\n📁 Style: {style_code}")
                
                for template_code, updates in templates.items():
                    await update_template(db, style_code, template_code, updates)
            
            # Commit all changes
            await db.commit()
            print("\n" + "=" * 50)
            print("✅ All updates completed successfully!")
            
        except Exception as e:
            print(f"\n❌ Error updating templates: {str(e)}")
            await db.rollback()
            raise

async def show_current_prompts():
    """Display current prompts for all templates"""
    
    async with AsyncSession(engine) as db:
        result = await db.execute(
            select(Style, StyleTemplate)
            .join(StyleTemplate)
            .order_by(Style.display_order, StyleTemplate.display_order)
        )
        
        print("\n📝 Current Template Prompts:")
        print("=" * 80)
        
        current_style = None
        for style, template in result:
            if style.code != current_style:
                current_style = style.code
                print(f"\n🎨 {style.name} ({style.code}):")
            
            print(f"  📌 {template.name} ({template.code}):")
            print(f"     Model: {template.default_model}")
            print(f"     Prompt: {template.default_prompt}")
            if template.preview_image_url:
                print(f"     Image: ✅ {template.preview_image_url}")
            else:
                print(f"     Image: ❌ No preview image")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Update style templates")
    parser.add_argument("--show", action="store_true", help="Show current prompts")
    parser.add_argument("--update", action="store_true", help="Update prompts and images")
    
    args = parser.parse_args()
    
    if args.show:
        asyncio.run(show_current_prompts())
    elif args.update:
        asyncio.run(main())
    else:
        # Default: show current state
        asyncio.run(show_current_prompts())
        print("\n💡 To update templates, edit the TEMPLATE_UPDATES dict in this file")
        print("   Then run: python update_template_images_and_prompts.py --update")