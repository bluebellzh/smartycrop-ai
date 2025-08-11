#!/usr/bin/env python3
"""
Update AI model IDs to correct Runware model identifiers
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load .env file before importing app modules
from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select, update
from app.models.database import AIModel

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def update_model_ids():
    """Update model IDs to correct Runware identifiers"""
    
    async with AsyncSession(engine) as db:
        try:
            # Update flux_dev model
            result = await db.execute(
                select(AIModel).where(AIModel.code == "flux_dev")
            )
            flux_model = result.scalar_one_or_none()
            
            if flux_model:
                flux_model.model_id = "civitai:133005@348913"
                print(f"✅ Updated flux_dev model ID to: civitai:133005@348913")
            else:
                print("⚠️ flux_dev model not found")
            
            # Update kontext_dev model
            result = await db.execute(
                select(AIModel).where(AIModel.code == "kontext_dev")
            )
            kontext_dev = result.scalar_one_or_none()
            
            if kontext_dev:
                kontext_dev.model_id = "runware:106@1"
                kontext_dev.name = "FLUX.1 Kontext [dev]"
                print(f"✅ Updated kontext_dev model ID to: runware:106@1")
            else:
                print("⚠️ kontext_dev model not found")
            
            # Update kontext_pro model
            result = await db.execute(
                select(AIModel).where(AIModel.code == "kontext_pro")
            )
            kontext_pro = result.scalar_one_or_none()
            
            if kontext_pro:
                kontext_pro.model_id = "bfl:3@1"
                kontext_pro.name = "FLUX.1 Kontext [pro]"
                print(f"✅ Updated kontext_pro model ID to: bfl:3@1")
            else:
                print("⚠️ kontext_pro model not found")
            
            await db.commit()
            print("✅ Model IDs updated successfully")
            
        except Exception as e:
            print(f"❌ Error updating model IDs: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(update_model_ids())