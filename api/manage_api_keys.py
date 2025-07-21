#!/usr/bin/env python3
"""
API Key Management Script
Create, list, and manage API keys for production deployment
"""
import asyncio
import argparse
from datetime import datetime, timedelta
from pathlib import Path
import sys
import os

# Add the API directory to the path
sys.path.insert(0, str(Path(__file__).parent / "api"))

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import select, update

from app.models.database import Base, ApiKey
from app.core.auth import generate_api_key, hash_api_key
from app.core.config import get_settings

settings = get_settings()


async def init_db():
    """Initialize database connection"""
    engine = create_async_engine(settings.database_url, echo=False)
    
    # Create tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    return async_session()


async def create_api_key_cmd(name: str, rate_limit: int = 100, expires_days: int = None):
    """Create a new API key"""
    db = await init_db()
    
    try:
        # Generate API key
        api_key = generate_api_key()
        key_hash = hash_api_key(api_key)
        
        # Set expiration
        expires_at = None
        if expires_days:
            expires_at = datetime.utcnow() + timedelta(days=expires_days)
        
        # Create key object
        api_key_obj = ApiKey(
            name=name,
            key_hash=key_hash,
            rate_limit=rate_limit,
            expires_at=expires_at,
            is_active=True,
            total_requests=0
        )
        
        db.add(api_key_obj)
        await db.commit()
        
        print("✅ API Key created successfully!")
        print(f"   Name: {name}")
        print(f"   Key: {api_key}")
        print(f"   Rate Limit: {rate_limit} requests/minute")
        print(f"   Expires: {expires_at or 'Never'}")
        print("")
        print("⚠️  IMPORTANT: Save this API key securely. It cannot be retrieved later!")
        print("")
        print("Usage example:")
        print(f'curl -H "Authorization: Bearer {api_key}" http://localhost:8000/api/v1/extractions/')
        
        return api_key
        
    finally:
        await db.close()


async def list_api_keys_cmd():
    """List all API keys"""
    db = await init_db()
    
    try:
        stmt = select(ApiKey).order_by(ApiKey.created_at.desc())
        result = await db.execute(stmt)
        keys = result.scalars().all()
        
        if not keys:
            print("No API keys found.")
            return
        
        print("📋 API Keys")
        print("=" * 80)
        print(f"{'ID':<8} {'Name':<20} {'Active':<8} {'Rate':<10} {'Requests':<10} {'Created':<20}")
        print("-" * 80)
        
        for key in keys:
            status = "✅" if key.is_active else "❌"
            created = key.created_at.strftime("%Y-%m-%d %H:%M")
            print(f"{key.id:<8} {key.name:<20} {status:<8} {key.rate_limit:<10} {key.total_requests:<10} {created:<20}")
        
        print("-" * 80)
        print(f"Total: {len(keys)} keys")
        
    finally:
        await db.close()


async def deactivate_api_key_cmd(key_id: int):
    """Deactivate an API key"""
    db = await init_db()
    
    try:
        stmt = select(ApiKey).where(ApiKey.id == key_id)
        result = await db.execute(stmt)
        key = result.scalar_one_or_none()
        
        if not key:
            print(f"❌ API key with ID {key_id} not found")
            return
        
        key.is_active = False
        await db.commit()
        
        print(f"✅ API key '{key.name}' (ID: {key_id}) has been deactivated")
        
    finally:
        await db.close()


async def activate_api_key_cmd(key_id: int):
    """Activate an API key"""
    db = await init_db()
    
    try:
        stmt = select(ApiKey).where(ApiKey.id == key_id)
        result = await db.execute(stmt)
        key = result.scalar_one_or_none()
        
        if not key:
            print(f"❌ API key with ID {key_id} not found")
            return
        
        key.is_active = True
        await db.commit()
        
        print(f"✅ API key '{key.name}' (ID: {key_id}) has been activated")
        
    finally:
        await db.close()


async def update_rate_limit_cmd(key_id: int, rate_limit: int):
    """Update rate limit for an API key"""
    db = await init_db()
    
    try:
        stmt = select(ApiKey).where(ApiKey.id == key_id)
        result = await db.execute(stmt)
        key = result.scalar_one_or_none()
        
        if not key:
            print(f"❌ API key with ID {key_id} not found")
            return
        
        key.rate_limit = rate_limit
        await db.commit()
        
        print(f"✅ API key '{key.name}' (ID: {key_id}) rate limit updated to {rate_limit} requests/minute")
        
    finally:
        await db.close()


async def show_api_key_stats_cmd(key_id: int):
    """Show detailed stats for an API key"""
    db = await init_db()
    
    try:
        stmt = select(ApiKey).where(ApiKey.id == key_id)
        result = await db.execute(stmt)
        key = result.scalar_one_or_none()
        
        if not key:
            print(f"❌ API key with ID {key_id} not found")
            return
        
        print(f"📊 API Key Statistics")
        print("=" * 50)
        print(f"ID: {key.id}")
        print(f"Name: {key.name}")
        print(f"Active: {'✅ Yes' if key.is_active else '❌ No'}")
        print(f"Rate Limit: {key.rate_limit} requests/minute")
        print(f"Total Requests: {key.total_requests:,}")
        print(f"Created: {key.created_at}")
        print(f"Last Used: {key.last_used_at or 'Never'}")
        print(f"Expires: {key.expires_at or 'Never'}")
        
    finally:
        await db.close()


def main():
    parser = argparse.ArgumentParser(description='API Key Management')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Create command
    create_parser = subparsers.add_parser('create', help='Create a new API key')
    create_parser.add_argument('name', help='Name for the API key')
    create_parser.add_argument('-r', '--rate-limit', type=int, default=100, 
                             help='Rate limit (requests per minute)')
    create_parser.add_argument('-e', '--expires-days', type=int, 
                             help='Expiration in days (optional)')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List all API keys')
    
    # Deactivate command
    deactivate_parser = subparsers.add_parser('deactivate', help='Deactivate an API key')
    deactivate_parser.add_argument('key_id', type=int, help='API key ID')
    
    # Activate command
    activate_parser = subparsers.add_parser('activate', help='Activate an API key')
    activate_parser.add_argument('key_id', type=int, help='API key ID')
    
    # Update rate limit command
    rate_parser = subparsers.add_parser('rate-limit', help='Update rate limit')
    rate_parser.add_argument('key_id', type=int, help='API key ID')
    rate_parser.add_argument('limit', type=int, help='New rate limit')
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show API key statistics')
    stats_parser.add_argument('key_id', type=int, help='API key ID')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Run the appropriate command
    if args.command == 'create':
        asyncio.run(create_api_key_cmd(
            args.name, 
            args.rate_limit, 
            args.expires_days
        ))
    elif args.command == 'list':
        asyncio.run(list_api_keys_cmd())
    elif args.command == 'deactivate':
        asyncio.run(deactivate_api_key_cmd(args.key_id))
    elif args.command == 'activate':
        asyncio.run(activate_api_key_cmd(args.key_id))
    elif args.command == 'rate-limit':
        asyncio.run(update_rate_limit_cmd(args.key_id, args.limit))
    elif args.command == 'stats':
        asyncio.run(show_api_key_stats_cmd(args.key_id))


if __name__ == "__main__":
    main()