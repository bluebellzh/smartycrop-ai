"""
Redis connection and caching utilities
"""
from typing import Optional, Any
import json
import redis.asyncio as redis
from redis.asyncio.connection import ConnectionPool
import structlog

from app.core.config import get_settings

logger = structlog.get_logger()
settings = get_settings()

# Global Redis client
redis_client: Optional[redis.Redis] = None
connection_pool: Optional[ConnectionPool] = None


async def init_redis():
    """Initialize Redis connection"""
    global redis_client, connection_pool
    
    try:
        connection_pool = redis.ConnectionPool.from_url(
            settings.redis_url,
            max_connections=settings.redis_pool_size,
            decode_responses=True
        )
        
        redis_client = redis.Redis(connection_pool=connection_pool)
        
        # Test connection
        await redis_client.ping()
        logger.info("Redis connection established")
        
    except Exception as e:
        logger.error("Failed to connect to Redis", error=str(e))
        raise


async def close_redis():
    """Close Redis connection"""
    global redis_client, connection_pool
    
    if redis_client:
        await redis_client.close()
    if connection_pool:
        await connection_pool.disconnect()
    
    logger.info("Redis connection closed")


async def get_redis() -> redis.Redis:
    """Get Redis client instance"""
    if not redis_client:
        raise RuntimeError("Redis not initialized")
    return redis_client


class CacheManager:
    """Utility class for caching operations"""
    
    def __init__(self, prefix: str = "iconextractor", ttl: int = 3600):
        self.prefix = prefix
        self.ttl = ttl
    
    def _make_key(self, key: str) -> str:
        """Create namespaced cache key"""
        return f"{self.prefix}:{key}"
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        client = await get_redis()
        value = await client.get(self._make_key(key))
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set value in cache"""
        client = await get_redis()
        ttl = ttl or self.ttl
        
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        
        await client.set(self._make_key(key), value, ex=ttl)
    
    async def delete(self, key: str):
        """Delete value from cache"""
        client = await get_redis()
        await client.delete(self._make_key(key))
    
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        client = await get_redis()
        return await client.exists(self._make_key(key)) > 0
    
    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment counter"""
        client = await get_redis()
        return await client.incrby(self._make_key(key), amount)
    
    async def expire(self, key: str, ttl: int):
        """Set expiration on key"""
        client = await get_redis()
        await client.expire(self._make_key(key), ttl)


# Global cache instance
cache = CacheManager()