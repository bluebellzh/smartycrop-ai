#!/usr/bin/env python3
"""
Set default AI model for specific templates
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

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpq://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

# Templates that would benefit from SeedEdit 3.0's capabilities
TEMPLATES_TO_UPDATE = [
    ("watercolor", "soft"),      # Watercolor soft - great for style transfer
    ("watercolor", "vibrant"),   # Watercolor vibrant - benefits from color control
    ("one-line", "outline"),     # One-line outline - good for edge preservation
]

async def set_template_default_models():
    """Set SeedEdit 3.0 as default model for specific templates"""
    
    async with AsyncSession(engine) as db:
        try:
            # First verify SeedEdit model exists
            result = await db.execute(
                select(AIModel).where(AIModel.code == "seededit_3")
            )
            seededit_model = result.scalar_one_or_none()
            
            if not seededit_model:
                print("❌ SeedEdit 3.0 model not found in database!")
                return
            
            print(f"✅ Found SeedEdit 3.0 model (ID: {seededit_model.id})")
            print("\n📝 Updating template default models:")
            print("=" * 50)
            
            for style_code, template_code in TEMPLATES_TO_UPDATE:
                # Find the style
                result = await db.execute(
                    select(Style).where(Style.code == style_code)
                )
                style = result.scalar_one_or_none()
                
                if not style:
                    print(f"⚠️  Style not found: {style_code}")
                    continue
                
                # Find the template
                result = await db.execute(
                    select(StyleTemplate)
                    .where(StyleTemplate.style_id == style.id)
                    .where(StyleTemplate.code == template_code)
                )
                template = result.scalar_one_or_none()
                
                if not template:
                    print(f"⚠️  Template not found: {style_code}/{template_code}")
                    continue
                
                # Update the default model
                old_model = template.default_model
                template.default_model = "seededit_3"
                print(f"✅ {style.name} - {template.name}:")
                print(f"   Old model: {old_model or 'None'}")
                print(f"   New model: seededit_3")
            
            await db.commit()
            print("\n" + "=" * 50)
            print("✅ Successfully updated template default models!")
            
        except Exception as e:
            print(f"❌ Error updating templates: {str(e)}")
            await db.rollback()
            raise

async def list_templates_with_models():
    """List all templates and their default models"""
    async with AsyncSession(engine) as db:
        result = await db.execute(
            select(Style, StyleTemplate)
            .join(StyleTemplate, Style.id == StyleTemplate.style_id)
            .order_by(Style.display_order, StyleTemplate.display_order)
        )
        
        print("\n📋 All Templates with Default Models:")
        print("=" * 60)
        
        current_style = None
        for style, template in result:
            if current_style != style.code:
                print(f"\n🎨 {style.name} ({style.code})")
                current_style = style.code
            
            model_indicator = "⭐" if template.default_model == "seededit_3" else "  "
            print(f"  {model_indicator} {template.name} ({template.code}): {template.default_model or 'inherit'}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--list":
        asyncio.run(list_templates_with_models())
    else:
        asyncio.run(set_template_default_models())
        asyncio.run(list_templates_with_models())