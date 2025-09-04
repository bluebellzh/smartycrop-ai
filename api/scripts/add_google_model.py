#!/usr/bin/env python3
"""
Add Google Gemini Flash Image 2.5 model to existing database
"""
import asyncio
import sys
import os
import uuid
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select
from app.models.database import AIModel

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)


async def add_google_model():
    """Add Google Gemini model to the database"""
    
    async with AsyncSession(engine) as db:
        try:
            # Check if Google model already exists
            result = await db.execute(
                select(AIModel).where(AIModel.model_id == "google:4@1")
            )
            existing = result.scalar_one_or_none()
            
            if existing:
                print(f"Google model already exists with ID: {existing.id}")
                print(f"Updating configuration...")
                
                # Update the existing model
                existing.name = "Google Gemini Flash Image 2.5"
                existing.supports_styles = ["one-line", "watercolor", "oil-painting", "sketch", "anime", "portrait", "professional", "hairstyle"]
                existing.is_premium = True
                existing.is_active = True
                existing.default_parameters = {
                    "taskType": "imageInference",
                    "numberResults": 1,
                    "outputType": ["dataURI", "URL"],
                    "outputFormat": "JPEG",
                    "outputQuality": 85,
                    "includeCost": True,
                    "CFGScale": 5.5,
                    "supportsNegativePrompt": True
                }
                existing.max_resolution = 2048
                existing.updated_at = datetime.utcnow()
                
                await db.commit()
                print("✅ Google model updated successfully!")
                
            else:
                print("Adding new Google Gemini Flash Image 2.5 model...")
                
                # Create new model
                google_model = AIModel(
                    id=uuid.uuid4(),
                    code="google_gemini_flash",
                    model_id="google:4@1",
                    name="Google Gemini Flash Image 2.5",
                    provider="runware",
                    task_type="imageInference",
                    supports_styles=["one-line", "watercolor", "oil-painting", "sketch", "anime", "portrait", "professional", "hairstyle"],
                    is_premium=True,
                    is_active=True,
                    default_parameters={
                        "taskType": "imageInference",
                        "numberResults": 1,
                        "outputType": ["dataURI", "URL"],
                        "outputFormat": "JPEG",
                        "outputQuality": 85,
                        "includeCost": True,
                        "CFGScale": 5.5,
                        "supportsNegativePrompt": True
                    },
                    cost_per_generation=0.0,
                    max_resolution=2048
                )
                
                db.add(google_model)
                await db.commit()
                print(f"✅ Google model added successfully with ID: {google_model.id}")
            
            # Verify the model was added/updated
            result = await db.execute(
                select(AIModel).where(AIModel.model_id == "google:4@1")
            )
            model = result.scalar_one_or_none()
            
            if model:
                print("\nModel Details:")
                print(f"  Code: {model.code}")
                print(f"  Model ID: {model.model_id}")
                print(f"  Name: {model.name}")
                print(f"  Provider: {model.provider}")
                print(f"  Is Premium: {model.is_premium}")
                print(f"  Is Active: {model.is_active}")
                print(f"  Supported Styles: {model.supports_styles}")
                print(f"  Max Resolution: {model.max_resolution}")
                print(f"  Supports Negative Prompt: {model.default_parameters.get('supportsNegativePrompt', False)}")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()
            await db.rollback()


async def list_all_models():
    """List all AI models in the database"""
    
    async with AsyncSession(engine) as db:
        result = await db.execute(select(AIModel).order_by(AIModel.created_at))
        models = result.scalars().all()
        
        print("\n" + "=" * 60)
        print("Current AI Models in Database:")
        print("=" * 60)
        
        for model in models:
            print(f"\n{model.name} ({model.code}):")
            print(f"  Model ID: {model.model_id}")
            print(f"  Provider: {model.provider}")
            print(f"  Premium: {model.is_premium}")
            print(f"  Active: {model.is_active}")
            print(f"  Styles: {', '.join(model.supports_styles) if model.supports_styles else 'None'}")


async def main():
    """Main function"""
    print("=" * 60)
    print("Adding Google Gemini Flash Image 2.5 Model")
    print("=" * 60)
    
    await add_google_model()
    await list_all_models()
    
    print("\n" + "=" * 60)
    print("Done!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())