#!/usr/bin/env python3
"""
Create a test user with points for testing
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load .env file before importing app modules
from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select
from app.models.database import User
from app.core.auth import get_password_hash
import uuid
from datetime import datetime

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def create_test_user():
    """Create a test user with points"""
    
    TEST_EMAIL = "test@example.com"
    TEST_PASSWORD = "testpassword123"
    
    async with AsyncSession(engine) as db:
        try:
            # Check if user already exists
            result = await db.execute(select(User).where(User.email == TEST_EMAIL))
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                print(f"User {TEST_EMAIL} already exists")
                # Update points
                existing_user.points_balance = 100
                await db.commit()
                print(f"Updated points balance to 100")
            else:
                # Create new user
                user = User(
                    id=uuid.uuid4(),
                    email=TEST_EMAIL,
                    password_hash=get_password_hash(TEST_PASSWORD),
                    full_name="Test User",
                    email_verified=True,
                    points_balance=100,  # Give 100 points for testing
                    created_at=datetime.utcnow()
                )
                db.add(user)
                await db.commit()
                print(f"✅ Created test user:")
                print(f"   Email: {TEST_EMAIL}")
                print(f"   Password: {TEST_PASSWORD}")
                print(f"   Points: 100")
            
        except Exception as e:
            print(f"❌ Error creating user: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(create_test_user())