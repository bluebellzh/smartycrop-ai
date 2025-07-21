"""
Intelligent Multi-Level Caching System
======================================
High-performance caching for icon extraction with smart invalidation and compression.
"""
import asyncio
import hashlib
import pickle
import gzip
import time
import logging
from typing import Dict, Any, Optional, Tuple, List
from pathlib import Path
from dataclasses import dataclass, asdict
import json
from collections import OrderedDict

import redis.asyncio as redis
import numpy as np

logger = logging.getLogger(__name__)

@dataclass
class CacheEntry:
    """Cache entry with metadata"""
    data: Any
    created_at: float
    access_count: int
    last_accessed: float
    size_bytes: int
    quality_level: str
    grid_info: Dict[str, int]

@dataclass
class CacheStats:
    """Cache performance statistics"""
    total_requests: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    l1_hits: int = 0
    l2_hits: int = 0
    l3_hits: int = 0
    total_time_saved: float = 0.0
    memory_usage_mb: float = 0.0

class IntelligentCache:
    """
    Multi-level intelligent caching system for icon extraction
    
    L1: In-memory LRU cache (fastest, 100MB limit)
    L2: Redis cache with compression (fast, 500MB limit)  
    L3: Disk-based cache for common patterns (slow, 2GB limit)
    """
    
    def __init__(
        self,
        l1_max_size_mb: int = 100,
        l2_max_size_mb: int = 500,
        l3_max_size_mb: int = 2000,
        redis_url: str = "redis://localhost:6379/2"
    ):
        """Initialize intelligent cache system"""
        self.l1_max_size = l1_max_size_mb * 1024 * 1024
        self.l2_max_size = l2_max_size_mb * 1024 * 1024
        self.l3_max_size = l3_max_size_mb * 1024 * 1024
        
        # L1: In-memory cache
        self.l1_cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self.l1_current_size = 0
        
        # L2: Redis cache
        self.redis_client = None
        self.redis_url = redis_url
        
        # L3: Disk cache
        self.l3_cache_dir = Path("cache/intelligent_cache")
        self.l3_cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Statistics
        self.stats = CacheStats()
        
        # Common pattern detection
        self.pattern_frequency: Dict[str, int] = {}
        
        logger.info(f"🧠 IntelligentCache initialized: L1={l1_max_size_mb}MB, L2={l2_max_size_mb}MB, L3={l3_max_size_mb}MB")
    
    async def _ensure_redis(self):
        """Ensure Redis connection is established"""
        if self.redis_client is None:
            try:
                self.redis_client = redis.from_url(self.redis_url)
                await self.redis_client.ping()
                logger.info("✅ Redis L2 cache connected")
            except Exception as e:
                logger.warning(f"⚠️  Redis L2 cache unavailable: {e}")
                self.redis_client = None
    
    def _generate_cache_key(
        self, 
        image_hash: str, 
        grid_info: Dict[str, Any], 
        quality: str, 
        options: Dict[str, Any]
    ) -> str:
        """Generate intelligent cache key"""
        # Create a deterministic key from parameters
        key_data = {
            "image": image_hash,
            "grid": f"{grid_info.get('rows', 'auto')}x{grid_info.get('cols', 'auto')}",
            "quality": quality,
            "options": sorted(options.items()) if options else []
        }
        
        key_string = json.dumps(key_data, sort_keys=True)
        key_hash = hashlib.sha256(key_string.encode()).hexdigest()[:16]
        
        return f"icon_extract:{key_hash}"
    
    def _generate_image_hash(self, image_data: bytes) -> str:
        """Generate fast hash for image data"""
        # Use first 1KB + last 1KB + file size for fast hashing
        size = len(image_data)
        if size <= 2048:
            hash_data = image_data
        else:
            hash_data = image_data[:1024] + image_data[-1024:] + str(size).encode()
        
        return hashlib.md5(hash_data).hexdigest()[:12]
    
    def _compress_data(self, data: Any) -> bytes:
        """Compress data for storage"""
        pickled = pickle.dumps(data)
        compressed = gzip.compress(pickled, compresslevel=6)
        return compressed
    
    def _decompress_data(self, compressed_data: bytes) -> Any:
        """Decompress stored data"""
        decompressed = gzip.decompress(compressed_data)
        return pickle.loads(decompressed)
    
    async def get(
        self, 
        image_data: bytes, 
        grid_info: Dict[str, Any], 
        quality: str, 
        options: Dict[str, Any] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Get cached result with intelligent lookup across all cache levels
        
        Returns:
            Cached result or None if not found
        """
        start_time = time.time()
        self.stats.total_requests += 1
        
        # Generate cache key
        image_hash = self._generate_image_hash(image_data)
        cache_key = self._generate_cache_key(image_hash, grid_info, quality, options or {})
        
        # L1: In-memory cache (fastest)
        if cache_key in self.l1_cache:
            entry = self.l1_cache[cache_key]
            entry.access_count += 1
            entry.last_accessed = time.time()
            
            # Move to end (LRU)
            self.l1_cache.move_to_end(cache_key)
            
            self.stats.cache_hits += 1
            self.stats.l1_hits += 1
            self.stats.total_time_saved += time.time() - start_time
            
            logger.info(f"🚀 L1 Cache HIT: {cache_key[:8]}... (accessed {entry.access_count} times)")
            return entry.data
        
        # L2: Redis cache (fast)
        await self._ensure_redis()
        if self.redis_client:
            try:
                compressed_data = await self.redis_client.get(f"l2:{cache_key}")
                if compressed_data:
                    data = self._decompress_data(compressed_data)
                    
                    # Promote to L1
                    await self._promote_to_l1(cache_key, data, quality, grid_info)
                    
                    self.stats.cache_hits += 1
                    self.stats.l2_hits += 1
                    self.stats.total_time_saved += time.time() - start_time
                    
                    logger.info(f"⚡ L2 Cache HIT: {cache_key[:8]}... (promoted to L1)")
                    return data
            except Exception as e:
                logger.warning(f"⚠️  L2 cache read error: {e}")
        
        # L3: Disk cache (slow but large)
        l3_path = self.l3_cache_dir / f"{cache_key}.cache"
        if l3_path.exists():
            try:
                with open(l3_path, 'rb') as f:
                    compressed_data = f.read()
                
                data = self._decompress_data(compressed_data)
                
                # Promote to L2 and L1
                await self._promote_to_l2(cache_key, data, ttl=3600)  # 1 hour
                await self._promote_to_l1(cache_key, data, quality, grid_info)
                
                self.stats.cache_hits += 1
                self.stats.l3_hits += 1
                self.stats.total_time_saved += time.time() - start_time
                
                logger.info(f"💾 L3 Cache HIT: {cache_key[:8]}... (promoted to L1+L2)")
                return data
                
            except Exception as e:
                logger.warning(f"⚠️  L3 cache read error: {e}")
                # Clean up corrupted cache file
                l3_path.unlink(missing_ok=True)
        
        # Cache miss
        self.stats.cache_misses += 1
        logger.debug(f"❌ Cache MISS: {cache_key[:8]}...")
        return None
    
    async def set(
        self,
        image_data: bytes,
        grid_info: Dict[str, Any],
        quality: str,
        options: Dict[str, Any],
        result: Dict[str, Any],
        processing_time: float
    ):
        """
        Store result in intelligent cache with automatic level selection
        """
        # Generate cache key
        image_hash = self._generate_image_hash(image_data)
        cache_key = self._generate_cache_key(image_hash, grid_info, quality, options or {})
        
        # Estimate result size
        result_size = self._estimate_size(result)
        
        logger.info(f"💾 Caching result: {cache_key[:8]}... ({result_size/1024/1024:.1f}MB)")
        
        # Always store in L1 if it fits
        if result_size <= self.l1_max_size * 0.1:  # Max 10% of L1 for single item
            await self._store_in_l1(cache_key, result, quality, grid_info, result_size)
        
        # Store in L2 for medium-term access
        if result_size <= self.l2_max_size * 0.05:  # Max 5% of L2 for single item
            ttl = self._calculate_ttl(grid_info, quality, processing_time)
            await self._store_in_l2(cache_key, result, ttl)
        
        # Store in L3 for long-term patterns
        if self._should_store_in_l3(grid_info, quality):
            await self._store_in_l3(cache_key, result)
        
        # Update pattern frequency
        pattern = f"{grid_info.get('rows', 'auto')}x{grid_info.get('cols', 'auto')}_{quality}"
        self.pattern_frequency[pattern] = self.pattern_frequency.get(pattern, 0) + 1
    
    async def _promote_to_l1(
        self, 
        cache_key: str, 
        data: Dict[str, Any], 
        quality: str, 
        grid_info: Dict[str, Any]
    ):
        """Promote cache entry to L1"""
        size = self._estimate_size(data)
        await self._store_in_l1(cache_key, data, quality, grid_info, size)
    
    async def _promote_to_l2(self, cache_key: str, data: Dict[str, Any], ttl: int):
        """Promote cache entry to L2"""
        await self._store_in_l2(cache_key, data, ttl)
    
    async def _store_in_l1(
        self, 
        cache_key: str, 
        data: Dict[str, Any], 
        quality: str, 
        grid_info: Dict[str, Any], 
        size: int
    ):
        """Store in L1 in-memory cache"""
        # Ensure we have space
        await self._ensure_l1_space(size)
        
        # Create cache entry
        entry = CacheEntry(
            data=data,
            created_at=time.time(),
            access_count=1,
            last_accessed=time.time(),
            size_bytes=size,
            quality_level=quality,
            grid_info=grid_info
        )
        
        self.l1_cache[cache_key] = entry
        self.l1_current_size += size
        
        logger.debug(f"💨 L1 stored: {cache_key[:8]}... ({size/1024:.1f}KB)")
    
    async def _store_in_l2(self, cache_key: str, data: Dict[str, Any], ttl: int):
        """Store in L2 Redis cache"""
        await self._ensure_redis()
        if not self.redis_client:
            return
        
        try:
            compressed_data = self._compress_data(data)
            await self.redis_client.setex(f"l2:{cache_key}", ttl, compressed_data)
            logger.debug(f"⚡ L2 stored: {cache_key[:8]}... (TTL: {ttl}s)")
        except Exception as e:
            logger.warning(f"⚠️  L2 storage error: {e}")
    
    async def _store_in_l3(self, cache_key: str, data: Dict[str, Any]):
        """Store in L3 disk cache"""
        try:
            compressed_data = self._compress_data(data)
            l3_path = self.l3_cache_dir / f"{cache_key}.cache"
            
            with open(l3_path, 'wb') as f:
                f.write(compressed_data)
            
            logger.debug(f"💾 L3 stored: {cache_key[:8]}... ({len(compressed_data)/1024:.1f}KB)")
        except Exception as e:
            logger.warning(f"⚠️  L3 storage error: {e}")
    
    async def _ensure_l1_space(self, needed_size: int):
        """Ensure L1 has enough space using LRU eviction"""
        while self.l1_current_size + needed_size > self.l1_max_size and self.l1_cache:
            # Remove least recently used item
            old_key, old_entry = self.l1_cache.popitem(last=False)
            self.l1_current_size -= old_entry.size_bytes
            logger.debug(f"🗑️  L1 evicted: {old_key[:8]}... ({old_entry.size_bytes/1024:.1f}KB)")
    
    def _estimate_size(self, data: Any) -> int:
        """Estimate memory size of data"""
        try:
            return len(pickle.dumps(data))
        except:
            # Fallback estimation
            if isinstance(data, dict):
                return sum(len(str(k)) + len(str(v)) for k, v in data.items()) * 2
            return 1024  # Default 1KB
    
    def _calculate_ttl(self, grid_info: Dict[str, Any], quality: str, processing_time: float) -> int:
        """Calculate intelligent TTL based on processing cost"""
        base_ttl = 3600  # 1 hour
        
        # Longer TTL for expensive operations
        if processing_time > 10:
            base_ttl *= 2
        elif processing_time > 5:
            base_ttl *= 1.5
        
        # Longer TTL for high quality
        if quality in ["high_quality", "ultra"]:
            base_ttl *= 1.5
        
        # Longer TTL for large grids
        total_icons = grid_info.get('rows', 4) * grid_info.get('cols', 4)
        if total_icons > 25:
            base_ttl *= 1.5
        
        return int(base_ttl)
    
    def _should_store_in_l3(self, grid_info: Dict[str, Any], quality: str) -> bool:
        """Determine if result should be stored in L3 long-term cache"""
        # Store common patterns in L3
        pattern = f"{grid_info.get('rows', 'auto')}x{grid_info.get('cols', 'auto')}_{quality}"
        frequency = self.pattern_frequency.get(pattern, 0)
        
        # Store if pattern is popular or high-cost
        return frequency >= 3 or quality in ["high_quality", "ultra"]
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive cache statistics"""
        hit_rate = (self.stats.cache_hits / max(1, self.stats.total_requests)) * 100
        
        # Update memory usage
        self.stats.memory_usage_mb = self.l1_current_size / 1024 / 1024
        
        return {
            "hit_rate_percent": hit_rate,
            "total_requests": self.stats.total_requests,
            "cache_hits": self.stats.cache_hits,
            "cache_misses": self.stats.cache_misses,
            "l1_hits": self.stats.l1_hits,
            "l2_hits": self.stats.l2_hits,
            "l3_hits": self.stats.l3_hits,
            "total_time_saved_seconds": self.stats.total_time_saved,
            "l1_memory_usage_mb": self.stats.memory_usage_mb,
            "l1_entries": len(self.l1_cache),
            "popular_patterns": dict(sorted(self.pattern_frequency.items(), key=lambda x: x[1], reverse=True)[:5])
        }
    
    async def clear_cache(self, level: str = "all"):
        """Clear cache levels"""
        if level in ["all", "l1"]:
            self.l1_cache.clear()
            self.l1_current_size = 0
            logger.info("🧹 L1 cache cleared")
        
        if level in ["all", "l2"]:
            await self._ensure_redis()
            if self.redis_client:
                try:
                    keys = await self.redis_client.keys("l2:*")
                    if keys:
                        await self.redis_client.delete(*keys)
                    logger.info("🧹 L2 cache cleared")
                except Exception as e:
                    logger.warning(f"⚠️  L2 clear error: {e}")
        
        if level in ["all", "l3"]:
            for cache_file in self.l3_cache_dir.glob("*.cache"):
                cache_file.unlink()
            logger.info("🧹 L3 cache cleared")

# Global cache instance
_intelligent_cache: Optional[IntelligentCache] = None

async def get_intelligent_cache() -> IntelligentCache:
    """Get global intelligent cache instance"""
    global _intelligent_cache
    if _intelligent_cache is None:
        _intelligent_cache = IntelligentCache()
    return _intelligent_cache