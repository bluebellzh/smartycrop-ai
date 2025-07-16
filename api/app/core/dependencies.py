"""
Common dependencies for FastAPI
"""
from typing import AsyncGenerator
from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as redis

from app.core.database import get_db as _get_db
from app.core.redis import get_redis as _get_redis


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Database session dependency"""
    async for db in _get_db():
        yield db


async def get_redis() -> redis.Redis:
    """Redis client dependency"""
    return await _get_redis()


async def get_request_id(request: Request) -> str:
    """Extract request ID from headers or generate one"""
    return request.headers.get("X-Request-ID", str(request.state.request_id))
