#!/usr/bin/env python3
"""
Add SeedEdit 3.0 AI model to the database
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select
from app.models.database import AIModel
import uuid
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def add_seededit_model():
    """Add SeedEdit 3.0 model to the database"""
    
    async with AsyncSession(engine) as db:
        try:
            # Check if model already exists
            result = await db.execute(
                select(AIModel).where(AIModel.code == "seededit_3")
            )
            existing_model = result.scalar_one_or_none()
            
            if existing_model:
                print("✅ SeedEdit 3.0 model already exists, updating...")
                # Update existing model
                existing_model.model_id = "bytedance:4@1"
                existing_model.name = "SeedEdit 3.0"
                existing_model.provider = "runware"
                existing_model.supports_styles = ["one-line", "watercolor", "oil-painting", "sketch", "anime", "portrait"]
                existing_model.is_premium = False
                existing_model.is_active = True
                existing_model.default_parameters = {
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
                }
                existing_model.cost_per_generation = 0.0
                existing_model.max_resolution = 1024
                existing_model.updated_at = datetime.utcnow()
                print("✅ Updated existing SeedEdit 3.0 model")
            else:
                # Create new model
                new_model = AIModel(
                    id=uuid.uuid4(),
                    code="seededit_3",
                    model_id="bytedance:4@1",
                    name="SeedEdit 3.0",
                    provider="runware",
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
                print("✅ Added new SeedEdit 3.0 model")
            
            await db.commit()
            print("✅ Successfully saved SeedEdit 3.0 model to database!")
            
            # Verify the model was added
            result = await db.execute(
                select(AIModel).where(AIModel.code == "seededit_3")
            )
            model = result.scalar_one_or_none()
            if model:
                print(f"\n📊 Model Details:")
                print(f"   Code: {model.code}")
                print(f"   Model ID: {model.model_id}")
                print(f"   Name: {model.name}")
                print(f"   Provider: {model.provider}")
                print(f"   Supports Styles: {model.supports_styles}")
                print(f"   Is Premium: {model.is_premium}")
                print(f"   Is Active: {model.is_active}")
                print(f"   Default Parameters: {model.default_parameters}")
            
        except Exception as e:
            print(f"❌ Error adding SeedEdit 3.0 model: {str(e)}")
            await db.rollback()
            raise

async def list_all_models():
    """List all AI models in the database"""
    async with AsyncSession(engine) as db:
        result = await db.execute(select(AIModel).order_by(AIModel.created_at))
        models = result.scalars().all()
        
        print("\n📋 All AI Models in Database:")
        print("=" * 60)
        for model in models:
            print(f"\n• {model.name} ({model.code})")
            print(f"  Model ID: {model.model_id}")
            print(f"  Provider: {model.provider}")
            print(f"  Premium: {model.is_premium}")
            print(f"  Active: {model.is_active}")
            print(f"  Supports: {', '.join(model.supports_styles or [])}")

if __name__ == "__main__":
    asyncio.run(add_seededit_model())
    asyncio.run(list_all_models())