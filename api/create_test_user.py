#!/usr/bin/env python3
"""Create a test user for debugging"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.core.auth import get_password_hash
from app.models.database import User
from app.core.config import get_settings
import uuid
from datetime import datetime

settings = get_settings()

async def create_test_user():
    # Create database engine
    engine = create_async_engine(settings.database_url, echo=True)
    AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with AsyncSessionLocal() as db:
        # Check if user exists
        from sqlalchemy import select
        stmt = select(User).where(User.email == "test@example.com")
        result = await db.execute(stmt)
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            print(f"Test user already exists: {existing_user.email}")
            return
        
        # Create new user
        user = User(
            id=str(uuid.uuid4()),
            email="test@example.com",
            full_name="Test User",
            password_hash=get_password_hash("test123"),
            email_verified=True,
            status="active",
            role="user",
            points_balance=100,
            created_at=datetime.utcnow()
        )
        
        db.add(user)
        await db.commit()
        print(f"Created test user: {user.email} with password: test123")
        print(f"User ID: {user.id}")
        print(f"Points balance: {user.points_balance}")

if __name__ == "__main__":
    asyncio.run(create_test_user())