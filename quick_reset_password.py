#!/usr/bin/env python3
"""Quick password reset for ddd@gmail.com"""
import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import text
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def reset_admin_password():
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/iconextractor")
    engine = create_async_engine(DATABASE_URL)
    
    async with AsyncSession(engine) as session:
        # Set a simple password for testing
        new_password = "Admin123456"
        hashed_password = pwd_context.hash(new_password)
        
        await session.execute(
            text("UPDATE users SET password_hash = :password WHERE email = 'ddd@gmail.com'"),
            {"password": hashed_password}
        )
        await session.commit()
        
        print("Password reset successfully!")
        print("Email: ddd@gmail.com")
        print("Password: Admin123456")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(reset_admin_password())