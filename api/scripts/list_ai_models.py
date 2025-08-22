#!/usr/bin/env python3
"""
List all AI models in the database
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

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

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
        
        print("\n" + "=" * 60)
        print(f"Total models: {len(models)}")

if __name__ == "__main__":
    asyncio.run(list_all_models())