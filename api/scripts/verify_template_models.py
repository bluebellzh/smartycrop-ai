#!/usr/bin/env python3
"""
Verify template model assignments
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

async def verify_models():
    """Verify all templates and their models"""
    async with AsyncSession(engine) as db:
        result = await db.execute(
            select(Style, StyleTemplate)
            .join(StyleTemplate, Style.id == StyleTemplate.style_id)
            .order_by(Style.display_order, StyleTemplate.display_order)
        )
        
        print("\n📋 Current Template Model Assignments:")
        print("=" * 60)
        
        current_style = None
        seededit_count = 0
        total_templates = 0
        
        for style, template in result:
            if current_style != style.code:
                print(f"\n🎨 {style.name} ({style.code})")
                current_style = style.code
            
            total_templates += 1
            if template.default_model == "seededit_3":
                seededit_count += 1
                model_indicator = "⭐"
            else:
                model_indicator = "  "
            
            print(f"  {model_indicator} {template.name} ({template.code}): {template.default_model or 'inherit'}")
        
        print("\n" + "=" * 60)
        print(f"📊 Summary:")
        print(f"   Total templates: {total_templates}")
        print(f"   Using SeedEdit 3.0: {seededit_count}")
        print(f"   Using other models: {total_templates - seededit_count}")
        print("\n⭐ = Using SeedEdit 3.0")

if __name__ == "__main__":
    asyncio.run(verify_models())