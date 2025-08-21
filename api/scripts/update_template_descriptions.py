#!/usr/bin/env python3
"""
Update template descriptions to be more specific and descriptive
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

# New descriptive subtitles for each template
TEMPLATE_DESCRIPTIONS = {
    "one-line": {
        "minimal": "Simple continuous line art",
        "outline": "Bold outlines with flat colors", 
        "detailed": "Vector art with clean shapes"
    },
    "watercolor": {
        "soft": "Delicate wash with ink outlines",
        "vibrant": "Rich colors with artistic strokes"
    },
    "oil-painting": {
        "impressionist": "Classic brushwork style",
        "realistic": "Lifelike detailed painting"
    }
}

async def update_descriptions():
    """Update all template descriptions"""
    
    async with AsyncSession(engine) as db:
        try:
            print("🎨 Updating Template Descriptions")
            print("=" * 50)
            
            for style_code, templates in TEMPLATE_DESCRIPTIONS.items():
                # Find the style
                result = await db.execute(
                    select(Style).where(Style.code == style_code)
                )
                style = result.scalar_one_or_none()
                
                if not style:
                    print(f"⚠️  Style not found: {style_code}")
                    continue
                
                print(f"\n📁 Style: {style.name}")
                
                for template_code, new_description in templates.items():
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
                    
                    # Update description
                    old_description = template.description
                    template.description = new_description
                    print(f"  ✅ {template.name}: '{old_description}' → '{new_description}'")
            
            # Commit all changes
            await db.commit()
            print("\n" + "=" * 50)
            print("✅ Successfully updated all template descriptions!")
            
        except Exception as e:
            print(f"\n❌ Error updating descriptions: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(update_descriptions())