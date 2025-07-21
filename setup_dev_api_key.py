#!/usr/bin/env python3
"""
Quick script to set up a development API key
"""
import asyncio
import sys
from pathlib import Path

# Add the API directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "api"))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select
import hashlib

from api.app.models.database import Base, ApiKey


async def setup_dev_api_key():
    """Create a development API key in the database"""
    # Database URL - adjust if using different database
    DATABASE_URL = "sqlite+aiosqlite:///./data/iconextractor.db"
    
    # Create engine
    engine = create_async_engine(DATABASE_URL, echo=True)
    
    # Create session factory
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    # Create tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create or update the development API key
    async with async_session() as session:
        # Check if key already exists
        dev_key = "ik_dev_test_key_1234567890123456"
        key_hash = hashlib.sha256(dev_key.encode()).hexdigest()
        
        result = await session.execute(
            select(ApiKey).where(ApiKey.key_hash == key_hash)
        )
        existing_key = result.scalar_one_or_none()
        
        if existing_key:
            print(f"✅ Development API key already exists: {dev_key}")
            existing_key.is_active = True
            existing_key.rate_limit = 1000  # High rate limit for dev
        else:
            # Create new API key
            new_key = ApiKey(
                name="Development Key",
                key_hash=key_hash,
                key_prefix=dev_key[:10],
                is_active=True,
                rate_limit=1000  # High rate limit for dev
            )
            session.add(new_key)
            print(f"✅ Created development API key: {dev_key}")
        
        await session.commit()
    
    # For production database (PostgreSQL)
    print("\n📝 For production database, use this SQL:")
    print(f"""
INSERT INTO api_keys (name, key_hash, key_prefix, is_active, rate_limit, created_at)
VALUES (
    'Development Key',
    '{key_hash}',
    '{dev_key[:10]}',
    true,
    1000,
    NOW()
)
ON CONFLICT (key_hash) DO UPDATE
SET is_active = true, rate_limit = 1000;
    """)
    
    print("\n🔑 Add this to your frontend .env.local:")
    print(f"VITE_API_KEY={dev_key}")
    
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(setup_dev_api_key())