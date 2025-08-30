#!/usr/bin/env python3
"""
Verify final database setup for styles and models
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select, func
from app.models.database import Style, StyleTemplate, AIModel

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def verify_setup():
    """Verify the complete setup"""
    
    async with AsyncSession(engine) as db:
        try:
            # Count totals
            model_count = await db.scalar(select(func.count()).select_from(AIModel))
            style_count = await db.scalar(select(func.count()).select_from(Style))
            template_count = await db.scalar(select(func.count()).select_from(StyleTemplate))
            
            print("📊 Database Summary")
            print("=" * 60)
            print(f"✅ AI Models: {model_count}")
            print(f"✅ Styles: {style_count}")
            print(f"✅ Templates: {template_count}")
            
            # Verify all required models exist
            required_models = ['flux_dev', 'kontext_dev', 'kontext_pro', 'seededit_3']
            print("\n🔍 Verifying Required Models:")
            
            for model_code in required_models:
                result = await db.execute(
                    select(AIModel).where(AIModel.code == model_code)
                )
                model = result.scalar_one_or_none()
                if model:
                    print(f"  ✅ {model_code}: {model.name} (Active: {model.is_active})")
                else:
                    print(f"  ❌ {model_code}: MISSING")
            
            # Check template model references
            print("\n🔍 Verifying Template Model References:")
            
            result = await db.execute(
                select(StyleTemplate)
            )
            templates = result.scalars().all()
            
            invalid_refs = []
            for template in templates:
                # Check if the model exists
                result = await db.execute(
                    select(AIModel).where(AIModel.code == template.default_model)
                )
                model = result.scalar_one_or_none()
                if not model:
                    invalid_refs.append(f"{template.code}: references non-existent model '{template.default_model}'")
            
            if invalid_refs:
                print("  ❌ Invalid model references found:")
                for ref in invalid_refs:
                    print(f"    - {ref}")
            else:
                print("  ✅ All template model references are valid")
            
            # Show model usage statistics
            print("\n📊 Model Usage by Templates:")
            
            for model_code in required_models:
                result = await db.execute(
                    select(func.count())
                    .select_from(StyleTemplate)
                    .where(StyleTemplate.default_model == model_code)
                )
                count = result.scalar()
                print(f"  • {model_code}: {count} templates")
            
            print("\n✅ Verification complete!")
            
        except Exception as e:
            print(f"❌ Error during verification: {str(e)}")
            raise

if __name__ == "__main__":
    asyncio.run(verify_setup())