"""
HTTP Client Connection Pool for optimized API calls
"""
import httpx
from typing import Optional
import logging
from threading import Lock

logger = logging.getLogger(__name__)

class HTTPClientPool:
    """Singleton HTTP client pool for workers"""
    
    _instance: Optional['HTTPClientPool'] = None
    _lock = Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self._client: Optional[httpx.Client] = None
            self._async_client: Optional[httpx.AsyncClient] = None
    
    def get_sync_client(self) -> httpx.Client:
        """Get or create synchronous HTTP client with connection pooling"""
        if self._client is None:
            self._client = httpx.Client(
                timeout=httpx.Timeout(60.0),
                limits=httpx.Limits(
                    max_keepalive_connections=10,
                    max_connections=20,
                    keepalive_expiry=30.0
                ),
                follow_redirects=True,
                http2=True  # Enable HTTP/2 for better performance
            )
            logger.info("Created sync HTTP client with connection pooling")
        return self._client
    
    async def get_async_client(self) -> httpx.AsyncClient:
        """Get or create asynchronous HTTP client with connection pooling"""
        if self._async_client is None:
            self._async_client = httpx.AsyncClient(
                timeout=httpx.Timeout(60.0),
                limits=httpx.Limits(
                    max_keepalive_connections=10,
                    max_connections=20,
                    keepalive_expiry=30.0
                ),
                follow_redirects=True,
                http2=True  # Enable HTTP/2 for better performance
            )
            logger.info("Created async HTTP client with connection pooling")
        return self._async_client
    
    def close_sync(self):
        """Close synchronous client"""
        if self._client:
            self._client.close()
            self._client = None
    
    async def close_async(self):
        """Close asynchronous client"""
        if self._async_client:
            await self._async_client.aclose()
            self._async_client = None
    
    def __del__(self):
        """Cleanup on deletion"""
        self.close_sync()


# Global instance
http_pool = HTTPClientPool()