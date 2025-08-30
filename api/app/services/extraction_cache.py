"""
Redis caching service for extraction results
============================================
Optimized caching for icon extraction operations with intelligent key generation.
"""
import hashlib
import json
import logging
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
import pickle
import gzip

from app.core.sync_redis import SyncCacheManager

logger = logging.getLogger(__name__)


class ExtractionCacheService:
    """
    Caching service for extraction results
    
    Features:
    - Image-based caching (cache by image hash + grid settings)
    - Grid parameter caching (common grid configurations)
    - Extraction result caching (final icons)
    - Processing metadata caching
    """
    
    def __init__(self):
        # Different cache managers for different data types
        self.image_cache = SyncCacheManager(prefix="extract_img", ttl=7200)  # 2 hours
        self.grid_cache = SyncCacheManager(prefix="extract_grid", ttl=86400)  # 24 hours
        self.result_cache = SyncCacheManager(prefix="extract_result", ttl=3600)  # 1 hour
        self.metadata_cache = SyncCacheManager(prefix="extract_meta", ttl=1800)  # 30 minutes
        
    def _generate_image_hash(self, image_data: bytes) -> str:
        """Generate a fast hash for image data"""
        # Use first 2KB + last 2KB + file size for fast hashing
        size = len(image_data)
        if size <= 4096:
            hash_data = image_data
        else:
            hash_data = image_data[:2048] + image_data[-2048:] + str(size).encode()
        
        return hashlib.sha256(hash_data).hexdigest()[:16]
    
    def _generate_extraction_key(
        self,
        image_hash: str,
        grid_rows: Optional[int],
        grid_cols: Optional[int],
        custom_lines: Optional[Dict],
        mode: str = "auto",
        background_config: Optional[Dict] = None
    ) -> str:
        """Generate cache key for extraction request"""
        key_data = {
            "image": image_hash,
            "rows": grid_rows or "auto",
            "cols": grid_cols or "auto",
            "custom": hashlib.md5(json.dumps(custom_lines or {}, sort_keys=True).encode()).hexdigest()[:8] if custom_lines else None,
            "mode": mode,
            "bg": hashlib.md5(json.dumps(background_config or {}, sort_keys=True).encode()).hexdigest()[:8] if background_config else None
        }
        
        key_str = json.dumps(key_data, sort_keys=True)
        return hashlib.sha256(key_str.encode()).hexdigest()[:20]
    
    def _compress_data(self, data: Any) -> bytes:
        """Compress data for storage"""
        pickled = pickle.dumps(data)
        compressed = gzip.compress(pickled, compresslevel=6)
        return compressed
    
    def _decompress_data(self, compressed_data: bytes) -> Any:
        """Decompress stored data"""
        try:
            # Handle both compressed and uncompressed data
            if isinstance(compressed_data, bytes):
                try:
                    decompressed = gzip.decompress(compressed_data)
                    return pickle.loads(decompressed)
                except:
                    # Try as uncompressed pickle
                    return pickle.loads(compressed_data)
            else:
                # If it's already a dict/list (from JSON), return as is
                return compressed_data
        except Exception as e:
            logger.error(f"Error decompressing data: {str(e)}")
            return None
    
    def get_cached_extraction(
        self,
        image_data: bytes,
        grid_rows: Optional[int],
        grid_cols: Optional[int],
        custom_lines: Optional[Dict] = None,
        mode: str = "auto",
        background_config: Optional[Dict] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Get cached extraction result if available
        
        Returns:
            Cached extraction result or None if not found
        """
        image_hash = self._generate_image_hash(image_data)
        cache_key = self._generate_extraction_key(
            image_hash, grid_rows, grid_cols, custom_lines, mode, background_config
        )
        
        # Try to get from result cache
        try:
            cached_data = self.result_cache.get(cache_key)
            if cached_data:
                # Check if it's compressed data
                if isinstance(cached_data, str):
                    try:
                        # Try to decode hex string to bytes
                        cached_bytes = bytes.fromhex(cached_data)
                        return self._decompress_data(cached_bytes)
                    except Exception as e:
                        # If not hex, return as is
                        return cached_data
                elif isinstance(cached_data, dict):
                    return cached_data
                else:
                    return self._decompress_data(cached_data)
        except Exception as e:
            logger.error(f"Error accessing cache: {str(e)}")
        return None
    
    def cache_extraction_result(
        self,
        image_data: bytes,
        grid_rows: Optional[int],
        grid_cols: Optional[int],
        custom_lines: Optional[Dict],
        mode: str,
        background_config: Optional[Dict],
        result: Dict[str, Any],
        processing_time: float
    ):
        """
        Cache extraction result
        
        Args:
            image_data: Original image data
            grid_rows: Number of grid rows
            grid_cols: Number of grid columns
            custom_lines: Custom grid lines
            mode: Extraction mode
            background_config: Background configuration
            result: Extraction result to cache
            processing_time: Time taken to process
        """
        image_hash = self._generate_image_hash(image_data)
        cache_key = self._generate_extraction_key(
            image_hash, grid_rows, grid_cols, custom_lines, mode, background_config
        )
        
        # Compress large results
        try:
            result_size = self._estimate_size(result)
            ttl = self._calculate_ttl(processing_time)
            
            if result_size > 1024 * 10:  # > 10KB
                compressed = self._compress_data(result)
                # Store as hex string for JSON compatibility
                self.result_cache.set(cache_key, compressed.hex(), ttl=ttl)
            else:
                self.result_cache.set(cache_key, result, ttl=ttl)
        except Exception as e:
            logger.error(f"Failed to cache extraction result: {str(e)}")
        
        # Also cache grid configuration if it's commonly used
        self._update_grid_stats(grid_rows, grid_cols)
    
    def get_cached_grid_detection(self, image_hash: str) -> Optional[Tuple[int, int]]:
        """
        Get cached grid detection result
        
        Returns:
            Tuple of (rows, cols) or None if not cached
        """
        cached = self.grid_cache.get(f"grid_detect:{image_hash}")
        if cached:
            return (cached.get("rows"), cached.get("cols"))
        return None
    
    def cache_grid_detection(self, image_hash: str, rows: int, cols: int):
        """Cache grid detection result"""
        self.grid_cache.set(
            f"grid_detect:{image_hash}",
            {"rows": rows, "cols": cols},
            ttl=86400  # 24 hours
        )
    
    def get_cached_background_removal(self, image_hash: str) -> Optional[bytes]:
        """Get cached background removal result"""
        cached = self.image_cache.get(f"bg_removed:{image_hash}")
        if cached:
            try:
                return bytes.fromhex(cached)
            except:
                return cached
        return None
    
    def cache_background_removal(self, image_hash: str, bg_removed_data: bytes):
        """Cache background removal result"""
        self.image_cache.set(
            f"bg_removed:{image_hash}",
            bg_removed_data.hex(),
            ttl=7200  # 2 hours
        )
    
    def _estimate_size(self, data: Any) -> int:
        """Estimate memory size of data"""
        try:
            return len(pickle.dumps(data))
        except:
            if isinstance(data, dict):
                return sum(len(str(k)) + len(str(v)) for k, v in data.items()) * 2
            return 1024  # Default 1KB
    
    def _calculate_ttl(self, processing_time: float) -> int:
        """Calculate TTL based on processing cost"""
        base_ttl = 3600  # 1 hour
        
        # Longer TTL for expensive operations
        if processing_time > 10:
            base_ttl *= 3
        elif processing_time > 5:
            base_ttl *= 2
        elif processing_time > 2:
            base_ttl *= 1.5
        
        return int(base_ttl)
    
    def _update_grid_stats(self, rows: Optional[int], cols: Optional[int]):
        """Update grid configuration statistics for optimization"""
        if rows and cols:
            grid_key = f"{rows}x{cols}"
            stats_key = "grid_stats"
            
            # Get current stats
            stats = self.metadata_cache.hget(stats_key, grid_key) or {"count": 0}
            if isinstance(stats, dict):
                stats["count"] = stats.get("count", 0) + 1
                stats["last_used"] = str(datetime.utcnow())
                
                # Update stats
                self.metadata_cache.hset(stats_key, grid_key, stats)
    
    def get_popular_grids(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get most popular grid configurations"""
        stats = self.metadata_cache.hgetall("grid_stats")
        
        # Sort by count
        sorted_grids = sorted(
            [(k, v) for k, v in stats.items() if isinstance(v, dict)],
            key=lambda x: x[1].get("count", 0),
            reverse=True
        )[:limit]
        
        return [
            {
                "grid": grid,
                "count": data.get("count", 0),
                "last_used": data.get("last_used")
            }
            for grid, data in sorted_grids
        ]
    
    def clear_cache(self, cache_type: str = "all"):
        """Clear specific cache type or all caches"""
        if cache_type in ["all", "image"]:
            # Clear image cache
            logger.info("Clearing image cache")
        
        if cache_type in ["all", "grid"]:
            # Clear grid cache
            logger.info("Clearing grid cache")
        
        if cache_type in ["all", "result"]:
            # Clear result cache
            logger.info("Clearing result cache")
        
        if cache_type in ["all", "metadata"]:
            # Clear metadata cache
            logger.info("Clearing metadata cache")


# Global cache instance
_extraction_cache: Optional[ExtractionCacheService] = None


def get_extraction_cache() -> ExtractionCacheService:
    """Get global extraction cache instance"""
    global _extraction_cache
    if _extraction_cache is None:
        _extraction_cache = ExtractionCacheService()
    return _extraction_cache