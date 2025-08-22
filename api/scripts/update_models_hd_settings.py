#!/usr/bin/env python3
"""
Update AI models with HD generation settings and parameters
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
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def update_models_with_hd_settings():
    """Update models with HD generation capabilities"""
    
    async with AsyncSession(engine) as db:
        try:
            # Update SeedEdit 3.0 for HD generation
            result = await db.execute(
                select(AIModel).where(AIModel.code == "seededit_3")
            )
            seededit_model = result.scalar_one_or_none()
            
            if seededit_model:
                print(f"✅ Updating SeedEdit 3.0 with HD settings...")
                
                # Update parameters for HD generation
                seededit_model.default_parameters = {
                    "taskType": "imageInference",
                    "CFGScale": 5.5,
                    "outputQuality": 95,  # High quality for HD
                    "outputFormat": "JPEG",
                    "numberResults": 1,
                    "outputType": ["dataURI", "URL"],
                    "includeCost": True,
                    "width": 2048,  # Default HD width
                    "height": 2048,  # Default HD height
                    "advancedFeatures": {
                        "guidanceEndStepPercentage": 75
                    }
                }
                
                # Update capabilities
                seededit_model.max_resolution = 2048  # Support up to 2048x2048
                seededit_model.supports_styles = [
                    "one-line", "watercolor", "oil-painting", 
                    "sketch", "anime", "portrait",
                    "restoration", "enhancement"  # Add restoration capabilities
                ]
                seededit_model.updated_at = datetime.utcnow()
                
                print("✅ SeedEdit 3.0 updated with HD capabilities")
            else:
                print("⚠️ SeedEdit 3.0 model not found")
            
            # Update other models if they exist
            models_to_update = ["flux_dev", "kontext_dev", "kontext_pro"]
            
            for model_code in models_to_update:
                result = await db.execute(
                    select(AIModel).where(AIModel.code == model_code)
                )
                model = result.scalar_one_or_none()
                
                if model:
                    print(f"📝 Updating {model.name}...")
                    
                    # Set standard resolution for other models
                    if model.max_resolution is None or model.max_resolution < 1024:
                        model.max_resolution = 1024
                    
                    # Ensure default parameters include resolution settings
                    if model.default_parameters is None:
                        model.default_parameters = {}
                    
                    model.default_parameters.update({
                        "width": min(1024, model.max_resolution or 1024),
                        "height": min(1024, model.max_resolution or 1024),
                        "outputQuality": 85
                    })
                    
                    model.updated_at = datetime.utcnow()
                    print(f"✅ {model.name} updated")
            
            await db.commit()
            print("\n✅ All models updated with HD settings!")
            
            # List all models with their capabilities
            result = await db.execute(select(AIModel).order_by(AIModel.created_at))
            models = result.scalars().all()
            
            print("\n📋 Model HD Capabilities:")
            print("=" * 60)
            for model in models:
                print(f"\n• {model.name} ({model.code})")
                print(f"  Max Resolution: {model.max_resolution or 'Not set'}")
                params = model.default_parameters or {}
                print(f"  Default Size: {params.get('width', 'N/A')}x{params.get('height', 'N/A')}")
                print(f"  Output Quality: {params.get('outputQuality', 'N/A')}")
                if 'restoration' in (model.supports_styles or []):
                    print(f"  ⭐ Supports photo restoration")
            
        except Exception as e:
            print(f"❌ Error updating models: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(update_models_with_hd_settings())