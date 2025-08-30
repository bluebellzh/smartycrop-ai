#!/usr/bin/env python3
"""
Check and update AI models and styles in the database
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select, delete
from app.models.database import Style, StyleTemplate, AIModel
import uuid
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def check_and_update_data():
    """Check current data and update if needed"""
    
    async with AsyncSession(engine) as db:
        try:
            # Check current models
            result = await db.execute(select(AIModel).order_by(AIModel.code))
            current_models = result.scalars().all()
            
            print("📊 Current AI Models:")
            print("=" * 60)
            for model in current_models:
                print(f"  • {model.code}: {model.name} (model_id: {model.model_id})")
            
            # Check if seededit_3 exists
            result = await db.execute(
                select(AIModel).where(AIModel.code == "seededit_3")
            )
            seededit_exists = result.scalar_one_or_none()
            
            if not seededit_exists:
                print("\n⚠️  SeedEdit 3.0 model not found. Adding it...")
                
                new_model = AIModel(
                    id=uuid.uuid4(),
                    code="seededit_3",
                    model_id="bytedance:4@1",
                    name="SeedEdit 3.0",
                    provider="runware",
                    task_type="imageInference",
                    supports_styles=["one-line", "watercolor", "oil-painting", "sketch", "anime", "portrait"],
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
                    max_resolution=1024,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow()
                )
                db.add(new_model)
                await db.commit()
                print("✅ Added SeedEdit 3.0 model successfully!")
            else:
                print("\n✅ SeedEdit 3.0 model already exists")
            
            # Check styles and templates
            result = await db.execute(
                select(Style).order_by(Style.display_order)
            )
            styles = result.scalars().all()
            
            print("\n📊 Current Styles:")
            print("=" * 60)
            for style in styles:
                print(f"  • {style.code}: {style.name}")
                
                # Get templates for this style
                result = await db.execute(
                    select(StyleTemplate)
                    .where(StyleTemplate.style_id == style.id)
                    .order_by(StyleTemplate.display_order)
                )
                templates = result.scalars().all()
                for template in templates:
                    print(f"    - {template.code}: {template.name} (model: {template.default_model})")
            
            print("\n✅ Database check complete!")
            
        except Exception as e:
            print(f"❌ Error checking data: {str(e)}")
            await db.rollback()
            raise

async def reset_and_seed():
    """Reset data and re-seed from scratch"""
    
    async with AsyncSession(engine) as db:
        try:
            confirm = input("\n⚠️  This will delete all existing styles data. Are you sure? (yes/no): ")
            if confirm.lower() != 'yes':
                print("Cancelled.")
                return
            
            # Delete in order due to foreign keys
            await db.execute(delete(StyleTemplate))
            await db.execute(delete(Style))
            await db.execute(delete(AIModel))
            await db.commit()
            
            print("✅ Cleared existing data")
            
            # Now run the seed script
            from seed_styles_data import seed_styles_data
            await seed_styles_data()
            
        except Exception as e:
            print(f"❌ Error resetting data: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    print("🔍 Checking current database state...\n")
    asyncio.run(check_and_update_data())
    
    print("\n" + "=" * 60)
    print("\nOptions:")
    print("1. Keep current data")
    print("2. Reset and re-seed all data")
    
    choice = input("\nChoose an option (1 or 2): ")
    
    if choice == "2":
        asyncio.run(reset_and_seed())
    else:
        print("✅ Keeping current data")