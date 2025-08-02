#!/usr/bin/env python3
"""
Reset admin password or create new admin user
"""
import asyncio
import sys
import os
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from passlib.context import CryptContext

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def reset_password(email: str, new_password: str):
    # Database URL from environment or default
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/iconextractor")
    
    # Create engine
    engine = create_async_engine(DATABASE_URL)
    
    async with AsyncSession(engine) as session:
        # Find user
        from sqlalchemy import text
        result = await session.execute(
            text("SELECT id, email FROM users WHERE email = :email"),
            {"email": email}
        )
        user = result.first()
        
        if not user:
            print(f"User {email} not found")
            return False
        
        # Hash new password
        hashed_password = pwd_context.hash(new_password)
        
        # Update password
        await session.execute(
            text("UPDATE users SET password_hash = :password WHERE email = :email"),
            {"password": hashed_password, "email": email}
        )
        await session.commit()
        
        print(f"Password updated successfully for {email}")
        return True
    
    await engine.dispose()

async def create_admin_user(email: str, password: str, full_name: str = "Admin User"):
    # Database URL from environment or default
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/iconextractor")
    
    # Create engine
    engine = create_async_engine(DATABASE_URL)
    
    async with AsyncSession(engine) as session:
        # Check if user exists
        from sqlalchemy import text
        result = await session.execute(
            text("SELECT id FROM users WHERE email = :email"),
            {"email": email}
        )
        if result.first():
            print(f"User {email} already exists")
            return False
        
        # Hash password
        hashed_password = pwd_context.hash(password)
        
        # Create user
        await session.execute(
            text("""
                INSERT INTO users (email, password_hash, full_name, role, status, auth_provider, email_verified, points_balance)
                VALUES (:email, :password, :full_name, 'admin', 'active', 'email', true, 1000)
            """),
            {
                "email": email,
                "password": hashed_password,
                "full_name": full_name
            }
        )
        await session.commit()
        
        print(f"Admin user {email} created successfully")
        return True
    
    await engine.dispose()

if __name__ == "__main__":
    print("SmartyCrop - Admin Password Reset Tool")
    print("========================================")
    print("1. Reset password for existing user")
    print("2. Create new admin user")
    choice = input("Select option (1 or 2): ")
    
    if choice == "1":
        email = input("Enter user email: ")
        password = input("Enter new password: ")
        asyncio.run(reset_password(email, password))
    elif choice == "2":
        email = input("Enter email for new admin: ")
        password = input("Enter password: ")
        full_name = input("Enter full name (optional): ") or "Admin User"
        asyncio.run(create_admin_user(email, password, full_name))
    else:
        print("Invalid choice")