#!/usr/bin/env python3
"""
Create a test user for development
"""
import asyncio
import sys
from pathlib import Path

# Add the API directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "api"))

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.database import User
from app.core.auth import get_password_hash
from app.models.enums import UserStatus, AuthProvider
import uuid
from datetime import datetime, timezone

async def create_test_user():
    """Create a test user with some initial points"""
    async for session in get_db():
        try:
            # Check if user already exists
            from sqlalchemy import select
            existing = await session.execute(
                select(User).where(User.email == "test@example.com")
            )
            if existing.scalar_one_or_none():
                print("Test user already exists!")
                return
            
            # Create new user
            user = User(
                id=str(uuid.uuid4()),
                email="test@example.com",
                hashed_password=get_password_hash("test123"),
                full_name="Test User",
                auth_provider=AuthProvider.EMAIL,
                email_verified=True,
                status=UserStatus.ACTIVE,
                points_balance=50,  # Start with 50 points
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc)
            )
            
            session.add(user)
            await session.commit()
            
            print("✅ Test user created successfully!")
            print("📧 Email: test@example.com")
            print("🔑 Password: test123")
            print("💎 Initial points: 50")
            print("\nYou can now log in at http://localhost:3001/login")
            
        except Exception as e:
            print(f"❌ Error creating user: {e}")
            await session.rollback()
        finally:
            await session.close()

if __name__ == "__main__":
    asyncio.run(create_test_user())