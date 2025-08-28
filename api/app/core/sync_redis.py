"""
Synchronous Redis utilities for Celery workers
"""
import redis
import json
import hashlib
from typing import Optional, Any, Dict
from app.core.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()

# Global sync Redis client for workers
_sync_redis_client: Optional[redis.Redis] = None
_sync_connection_pool: Optional[redis.ConnectionPool] = None


def get_sync_redis() -> redis.Redis:
    """Get or create synchronous Redis client for workers"""
    global _sync_redis_client, _sync_connection_pool

    if not _sync_redis_client:
        try:
            _sync_connection_pool = redis.ConnectionPool.from_url(
                settings.redis_url,
                max_connections=20,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
            )
            _sync_redis_client = redis.Redis(connection_pool=_sync_connection_pool)
            _sync_redis_client.ping()
            logger.info("Sync Redis connection established for worker")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {str(e)}")
            raise

    return _sync_redis_client


class SyncCacheManager:
    """Synchronous cache manager for Celery workers"""

    def __init__(self, prefix: str = "style_gen", ttl: int = 3600):
        self.prefix = prefix
        self.ttl = ttl
        self.redis = get_sync_redis()

    def _make_key(self, key: str) -> str:
        """Create namespaced cache key"""
        return f"{self.prefix}:{key}"

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        try:
            full_key = self._make_key(key)
            value = self.redis.get(full_key)
            if value:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
        except Exception as e:
            logger.warning(f"Cache get failed for {self._make_key(key)}: {str(e)}")
        return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Set value in cache"""
        try:
            ttl = ttl or self.ttl
            full_key = self._make_key(key)
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            self.redis.set(full_key, value, ex=ttl)
        except Exception as e:
            logger.warning(f"Cache set failed for {self._make_key(key)}: {str(e)}")

    def delete(self, key: str):
        """Delete value from cache"""
        try:
            self.redis.delete(self._make_key(key))
        except Exception as e:
            logger.warning(f"Cache delete failed: {str(e)}")

    def exists(self, key: str) -> bool:
        """Check if key exists"""
        try:
            return self.redis.exists(self._make_key(key)) > 0
        except Exception as e:
            logger.warning(f"Cache exists check failed: {str(e)}")
            return False

    def get_or_set(self, key: str, callable_func, ttl: Optional[int] = None):
        """Get from cache or compute and set"""
        value = self.get(key)
        if value is None:
            value = callable_func()
            if value is not None:
                self.set(key, value, ttl)
        return value

    def hset(self, name: str, key: str, value: Any):
        """Set hash field"""
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            self.redis.hset(self._make_key(name), key, value)
        except Exception as e:
            logger.warning(f"Cache hset failed: {str(e)}")

    def hget(self, name: str, key: str) -> Optional[Any]:
        """Get hash field"""
        try:
            value = self.redis.hget(self._make_key(name), key)
            if value:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value
        except Exception as e:
            logger.warning(f"Cache hget failed: {str(e)}")
        return None

    def hgetall(self, name: str) -> Dict[str, Any]:
        """Get all hash fields"""
        try:
            data = self.redis.hgetall(self._make_key(name))
            result = {}
            for k, v in data.items():
                try:
                    result[k] = json.loads(v)
                except json.JSONDecodeError:
                    result[k] = v
            return result
        except Exception as e:
            logger.warning(f"Cache hgetall failed: {str(e)}")
            return {}


class JobStatusCache:
    """Specialized cache for job status updates"""

    def __init__(self):
        self.cache = SyncCacheManager(prefix="job_status", ttl=7200)
        self.redis = get_sync_redis()

    def update_status(self, job_id: str, status: Dict[str, Any]):
        """Update job status in cache"""
        key = f"job:{job_id}"
        self.cache.set(key, status, ttl=7200)

        # Publish status update for real-time updates
        try:
            self.redis.publish(f"job_updates:{job_id}", json.dumps(status))
        except Exception as e:
            logger.warning(f"Failed to publish job update: {str(e)}")

    def get_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get job status from cache"""
        return self.cache.get(f"job:{job_id}")

    def mark_processing(self, job_id: str, step: str, progress: float):
        """Mark job as processing with progress"""
        status = {
            "status": "processing",
            "step": step,
            "progress": progress,
            "updated_at": str(datetime.utcnow()),
        }
        self.update_status(job_id, status)

    def mark_completed(self, job_id: str, result_key: str):
        """Mark job as completed"""
        status = {
            "status": "completed",
            "result_key": result_key,
            "completed_at": str(datetime.utcnow()),
        }
        self.update_status(job_id, status)

    def mark_failed(self, job_id: str, error: str):
        """Mark job as failed"""
        status = {
            "status": "failed",
            "error": error,
            "failed_at": str(datetime.utcnow()),
        }
        self.update_status(job_id, status)


class ModelParameterCache:
    """Cache for model parameters and configurations"""

    def __init__(self):
        self.cache = SyncCacheManager(prefix="model_params", ttl=86400)  # 24 hours

    def get_model_config(self, model_id: str) -> Optional[Dict[str, Any]]:
        """Get cached model configuration"""
        return self.cache.get(f"model:{model_id}")

    def set_model_config(self, model_id: str, config: Dict[str, Any]):
        """Cache model configuration"""
        self.cache.set(f"model:{model_id}", config, ttl=86400)

    def get_style_params(
        self, style_code: str, template_code: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Get cached style parameters"""
        key = f"style:{style_code}:{template_code or 'default'}"
        return self.cache.get(key)

    def set_style_params(
        self, style_code: str, template_code: Optional[str], params: Dict[str, Any]
    ):
        """Cache style parameters"""
        key = f"style:{style_code}:{template_code or 'default'}"
        self.cache.set(key, params, ttl=86400)


class APIResponseCache:
    """Cache for API responses to avoid duplicate calls"""

    def __init__(self):
        self.cache = SyncCacheManager(prefix="api_cache", ttl=3600)  # 1 hour

    def _generate_cache_key(
        self, image_hash: str, model: str, prompt: str, params: Dict
    ) -> str:
        """Generate cache key for API request"""
        # Create deterministic key from request parameters
        key_data = {
            "image_hash": image_hash,
            "model": model,
            "prompt": prompt,
            "params": sorted(params.items()),
        }
        key_str = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_str.encode()).hexdigest()

    def get_cached_response(
        self, image_data: bytes, model: str, prompt: str, params: Dict
    ) -> Optional[Dict[str, Any]]:
        """Get cached API response if available"""
        image_hash = hashlib.md5(image_data).hexdigest()
        cache_key = self._generate_cache_key(image_hash, model, prompt, params)
        return self.cache.get(cache_key)

    def cache_response(
        self,
        image_data: bytes,
        model: str,
        prompt: str,
        params: Dict,
        response: Dict[str, Any],
    ):
        """Cache API response"""
        image_hash = hashlib.md5(image_data).hexdigest()
        cache_key = self._generate_cache_key(image_hash, model, prompt, params)
        self.cache.set(cache_key, response, ttl=3600)


# Import datetime at the top of the file
from datetime import datetime
