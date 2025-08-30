#!/usr/bin/env python3
"""
Update template default models to match intended configuration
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
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def update_template_models():
    """Update template models to match intended configuration"""
    
    async with AsyncSession(engine) as db:
        try:
            # Define the intended model mapping
            template_models = {
                'one-line': {
                    'minimal': 'kontext_dev',
                    'outline': 'kontext_pro',
                    'detailed': 'kontext_dev'
                },
                'watercolor': {
                    'soft': 'seededit_3',
                    'vibrant': 'seededit_3',
                    'portrait': 'seededit_3'
                },
                'oil-painting': {
                    'impressionist': 'seededit_3',
                    'realistic': 'kontext_pro'
                }
            }
            
            updates_made = []
            
            # Get all styles
            result = await db.execute(select(Style))
            styles = result.scalars().all()
            
            for style in styles:
                if style.code not in template_models:
                    continue
                    
                # Get templates for this style
                result = await db.execute(
                    select(StyleTemplate).where(StyleTemplate.style_id == style.id)
                )
                templates = result.scalars().all()
                
                for template in templates:
                    if template.code in template_models[style.code]:
                        intended_model = template_models[style.code][template.code]
                        if template.default_model != intended_model:
                            old_model = template.default_model
                            template.default_model = intended_model
                            template.updated_at = datetime.utcnow()
                            updates_made.append(f"{style.code}/{template.code}: {old_model} → {intended_model}")
            
            if updates_made:
                await db.commit()
                print("✅ Updated template models:")
                for update in updates_made:
                    print(f"  • {update}")
            else:
                print("✅ All template models are already correct")
            
            # Show final state
            print("\n📊 Final Template Configuration:")
            print("=" * 60)
            
            result = await db.execute(
                select(Style).order_by(Style.display_order)
            )
            styles = result.scalars().all()
            
            for style in styles:
                print(f"\n{style.code}: {style.name}")
                
                result = await db.execute(
                    select(StyleTemplate)
                    .where(StyleTemplate.style_id == style.id)
                    .order_by(StyleTemplate.display_order)
                )
                templates = result.scalars().all()
                for template in templates:
                    model_indicator = "✅" if template.default_model == "seededit_3" else "  "
                    print(f"  {model_indicator} {template.code}: {template.name}")
                    print(f"      Model: {template.default_model}")
            
        except Exception as e:
            print(f"❌ Error updating models: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(update_template_models())