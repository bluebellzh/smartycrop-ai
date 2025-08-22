#!/usr/bin/env python3
"""
Update all watercolor and oil-painting templates to use SeedEdit 3.0 as default model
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

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def update_styles_to_seededit():
    """Update watercolor and oil-painting templates to use SeedEdit 3.0"""
    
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
            
            print(f"✅ Found SeedEdit 3.0 model")
            print("\n📝 Updating templates for watercolor and oil-painting styles:")
            print("=" * 60)
            
            # Update watercolor and oil-painting styles
            styles_to_update = ["watercolor", "oil-painting"]
            
            for style_code in styles_to_update:
                # Find the style
                result = await db.execute(
                    select(Style).where(Style.code == style_code)
                )
                style = result.scalar_one_or_none()
                
                if not style:
                    print(f"⚠️  Style not found: {style_code}")
                    continue
                
                print(f"\n🎨 {style.name} ({style_code}):")
                
                # Find all templates for this style
                result = await db.execute(
                    select(StyleTemplate)
                    .where(StyleTemplate.style_id == style.id)
                    .order_by(StyleTemplate.display_order)
                )
                templates = result.scalars().all()
                
                for template in templates:
                    old_model = template.default_model
                    template.default_model = "seededit_3"
                    print(f"  ✅ {template.name} ({template.code}): {old_model or 'None'} → seededit_3")
            
            await db.commit()
            print("\n" + "=" * 60)
            print("✅ Successfully updated all watercolor and oil-painting templates to use SeedEdit 3.0!")
            
        except Exception as e:
            print(f"❌ Error updating templates: {str(e)}")
            await db.rollback()
            raise

async def verify_updates():
    """Verify all templates and their models"""
    async with AsyncSession(engine) as db:
        result = await db.execute(
            select(Style, StyleTemplate)
            .join(StyleTemplate, Style.id == StyleTemplate.style_id)
            .where(Style.code.in_(["watercolor", "oil-painting", "one-line"]))
            .order_by(Style.display_order, StyleTemplate.display_order)
        )
        
        print("\n📋 Template Model Assignments:")
        print("=" * 60)
        
        current_style = None
        for style, template in result:
            if current_style != style.code:
                print(f"\n🎨 {style.name} ({style.code})")
                current_style = style.code
            
            model_indicator = "⭐" if template.default_model == "seededit_3" else "  "
            print(f"  {model_indicator} {template.name} ({template.code}): {template.default_model or 'inherit'}")
        
        print("\n" + "=" * 60)
        print("⭐ = Using SeedEdit 3.0")

if __name__ == "__main__":
    asyncio.run(update_styles_to_seededit())
    asyncio.run(verify_updates())