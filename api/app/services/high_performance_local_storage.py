"""
High Performance Local Storage Service - Optimized for Icon Extraction
======================================================================
Enhanced local storage with batching, parallel I/O, and tiered storage.
"""
import asyncio
import os
import time
import mmap
from datetime import datetime
from typing import Optional, Dict, Any, List, Tuple
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import structlog
from fastapi import UploadFile
import pickle
import gzip

from app.core.config import get_settings
from app.core.exceptions import StorageError

logger = structlog.get_logger()
settings = get_settings()

@dataclass
class ExtractionResult:
    """Result from icon extraction for storage"""
    name: str
    filename: str
    position: Dict[str, int]
    image_data: bytes
    size: int
    quality_score: float
    processing_time: float

@dataclass
class StorageMetrics:
    """Storage performance metrics"""
    write_time: float
    read_time: float
    compression_ratio: float
    cache_level: str


class HighPerformanceLocalStorage:
    """
    High-performance local storage optimized for icon extraction workloads
    with batching, parallel I/O, and intelligent tiering.
    """
    
    def __init__(self, base_path: Optional[Path] = None):
        """
        Initialize high-performance local storage
        
        Args:
            base_path: Base storage path (defaults to settings)
        """
        self.base_path = base_path or Path(getattr(settings, 'local_storage_path', '/app/uploads'))
        self.io_workers = 4  # Parallel I/O workers
        self.write_buffer_size = 50  # Batch write buffer size
        self.use_compression = True  # Enable compression for storage efficiency
        
        # Create hierarchical storage structure
        self.cache_levels = {
            "hot": self.base_path / "hot",     # High quality, frequent access
            "warm": self.base_path / "warm",   # Medium quality, regular access  
            "cold": self.base_path / "cold"    # Low quality, archival
        }
        
        # Create all directories
        for level_path in self.cache_levels.values():
            level_path.mkdir(parents=True, exist_ok=True)
        
        # Write buffer for batching
        self._write_buffer: List[Tuple[str, bytes, str]] = []  # (key, data, level)
        self._buffer_lock = asyncio.Lock()
        
        # Performance metrics
        self.metrics = {
            "total_writes": 0,
            "total_reads": 0,
            "cache_hits": {"hot": 0, "warm": 0, "cold": 0},
            "average_write_time": 0.0,
            "average_read_time": 0.0,
            "compression_savings": 0.0
        }
        
        # Thread pool for I/O operations
        self._executor = ThreadPoolExecutor(max_workers=self.io_workers)
        
        logger.info(f"🚀 HighPerformanceLocalStorage initialized")
        logger.info(f"📁 Base path: {self.base_path}")
        logger.info(f"⚡ I/O workers: {self.io_workers}")
        logger.info(f"📦 Write buffer size: {self.write_buffer_size}")
        logger.info("🗄️ Hierarchical storage: hot/warm/cold")
    
    def _determine_cache_level(self, quality_score: float) -> str:
        """Determine appropriate cache level based on quality score"""
        if quality_score >= 0.9:
            return "hot"
        elif quality_score >= 0.7:
            return "warm"
        else:
            return "cold"
    
    def _compress_data(self, data: bytes) -> bytes:
        """Compress data for storage efficiency"""
        if not self.use_compression:
            return data
        return gzip.compress(data, compresslevel=6)
    
    def _decompress_data(self, data: bytes) -> bytes:
        """Decompress data from storage"""
        if not self.use_compression:
            return data
        try:
            return gzip.decompress(data)
        except gzip.BadGzipFile:
            # Data not compressed
            return data
    
    async def store_extraction_results(
        self, 
        results: List[ExtractionResult],
        batch_key: str
    ) -> Dict[str, Any]:
        """
        Store extraction results with optimized batching and tiering
        
        Args:
            results: List of extraction results
            batch_key: Base key for the batch
            
        Returns:
            Storage metadata with performance metrics
        """
        start_time = time.time()
        
        # Group results by cache level
        level_groups = {"hot": [], "warm": [], "cold": []}
        
        for result in results:
            level = self._determine_cache_level(result.quality_score)
            level_groups[level].append(result)
        
        # Parallel writes to different levels
        write_tasks = []
        for level, level_results in level_groups.items():
            if level_results:
                task = self._write_level_batch(level, level_results, batch_key)
                write_tasks.append(task)
        
        # Execute all writes in parallel
        level_metrics = await asyncio.gather(*write_tasks)
        
        # Aggregate metrics
        total_time = time.time() - start_time
        total_size = sum(len(r.image_data) for r in results)
        
        # Update global metrics
        self.metrics["total_writes"] += len(results)
        self.metrics["average_write_time"] = (
            (self.metrics["average_write_time"] * (self.metrics["total_writes"] - len(results)) + total_time) /
            self.metrics["total_writes"]
        )
        
        storage_info = {
            "batch_key": batch_key,
            "total_results": len(results),
            "storage_levels": {level: len(group) for level, group in level_groups.items()},
            "total_size_bytes": total_size,
            "write_time_seconds": total_time,
            "level_metrics": level_metrics,
            "compression_enabled": self.use_compression
        }
        
        logger.info(f"📦 Stored {len(results)} extraction results in {total_time:.3f}s")
        logger.info(f"🗄️ Distribution: hot={len(level_groups['hot'])}, warm={len(level_groups['warm'])}, cold={len(level_groups['cold'])}")
        
        return storage_info
    
    async def _write_level_batch(
        self, 
        level: str, 
        results: List[ExtractionResult], 
        batch_key: str
    ) -> Dict[str, Any]:
        """Write batch of results to specific cache level"""
        level_path = self.cache_levels[level]
        level_start = time.time()
        
        # Create batch data structure
        batch_data = {
            "batch_key": batch_key,
            "level": level,
            "timestamp": datetime.utcnow().isoformat(),
            "results": {}
        }
        
        total_original_size = 0
        total_compressed_size = 0
        
        # Process each result
        for result in results:
            result_key = f"{result.name}_{result.position['row']}_{result.position['col']}"
            
            # Compress image data
            original_size = len(result.image_data)
            compressed_data = self._compress_data(result.image_data)
            compressed_size = len(compressed_data)
            
            total_original_size += original_size
            total_compressed_size += compressed_size
            
            batch_data["results"][result_key] = {
                "filename": result.filename,
                "position": result.position,
                "size": result.size,
                "quality_score": result.quality_score,
                "processing_time": result.processing_time,
                "image_data": compressed_data,
                "original_size": original_size,
                "compressed_size": compressed_size
            }
        
        # Write batch file
        batch_filename = f"{batch_key}_{level}_{int(time.time())}.batch"
        batch_path = level_path / batch_filename
        
        # Use thread pool for I/O
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            self._executor, 
            self._write_batch_file, 
            batch_path, 
            batch_data
        )
        
        level_time = time.time() - level_start
        compression_ratio = total_compressed_size / total_original_size if total_original_size > 0 else 1.0
        
        # Update level metrics
        self.metrics["cache_hits"][level] += len(results)
        if self.use_compression:
            self.metrics["compression_savings"] = (
                (self.metrics["compression_savings"] * (self.metrics["total_writes"] - len(results)) + 
                 (1.0 - compression_ratio)) / self.metrics["total_writes"]
            )
        
        level_metrics = {
            "level": level,
            "results_count": len(results),
            "write_time": level_time,
            "original_size": total_original_size,
            "compressed_size": total_compressed_size,
            "compression_ratio": compression_ratio,
            "batch_file": str(batch_path)
        }
        
        logger.info(f"📁 {level}: {len(results)} results, {level_time:.3f}s, {compression_ratio:.2f} compression")
        
        return level_metrics
    
    def _write_batch_file(self, path: Path, data: Dict[str, Any]):
        """Synchronous batch file write (runs in thread pool)"""
        with open(path, 'wb') as f:
            pickle.dump(data, f, protocol=pickle.HIGHEST_PROTOCOL)
    
    async def retrieve_extraction_batch(self, batch_key: str) -> Optional[List[ExtractionResult]]:
        """
        Retrieve extraction batch with intelligent cache level searching
        
        Args:
            batch_key: Batch key to retrieve
            
        Returns:
            List of extraction results or None if not found
        """
        start_time = time.time()
        
        # Search cache levels in order of speed (hot -> warm -> cold)
        for level in ["hot", "warm", "cold"]:
            level_path = self.cache_levels[level]
            
            # Find matching batch files
            batch_files = list(level_path.glob(f"{batch_key}_{level}_*.batch"))
            
            if batch_files:
                # Use most recent batch file
                latest_batch = max(batch_files, key=lambda p: p.stat().st_mtime)
                
                try:
                    # Load batch data
                    loop = asyncio.get_event_loop()
                    batch_data = await loop.run_in_executor(
                        self._executor,
                        self._read_batch_file,
                        latest_batch
                    )
                    
                    # Convert to ExtractionResult objects
                    results = []
                    for result_key, result_data in batch_data["results"].items():
                        # Decompress image data
                        image_data = self._decompress_data(result_data["image_data"])
                        
                        result = ExtractionResult(
                            name=result_key,
                            filename=result_data["filename"],
                            position=result_data["position"],
                            image_data=image_data,
                            size=result_data["size"],
                            quality_score=result_data["quality_score"],
                            processing_time=result_data["processing_time"]
                        )
                        results.append(result)
                    
                    read_time = time.time() - start_time
                    
                    # Update metrics
                    self.metrics["total_reads"] += len(results)
                    self.metrics["average_read_time"] = (
                        (self.metrics["average_read_time"] * (self.metrics["total_reads"] - len(results)) + read_time) /
                        self.metrics["total_reads"]
                    )
                    
                    logger.info(f"📖 Retrieved {len(results)} results from {level} cache in {read_time:.3f}s")
                    
                    return results
                    
                except Exception as e:
                    logger.warning(f"Failed to read batch from {level}: {e}")
                    continue
        
        logger.info(f"🔍 Batch {batch_key} not found in any cache level")
        return None
    
    def _read_batch_file(self, path: Path) -> Dict[str, Any]:
        """Synchronous batch file read (runs in thread pool)"""
        with open(path, 'rb') as f:
            return pickle.load(f)
    
    async def cleanup_old_batches(self, max_age_hours: int = 24) -> Dict[str, int]:
        """
        Clean up old batch files to manage storage space
        
        Args:
            max_age_hours: Maximum age of batch files to keep
            
        Returns:
            Cleanup statistics by level
        """
        cutoff_time = time.time() - (max_age_hours * 3600)
        cleanup_stats = {"hot": 0, "warm": 0, "cold": 0}
        
        for level, level_path in self.cache_levels.items():
            cleaned = 0
            
            for batch_file in level_path.glob("*.batch"):
                if batch_file.stat().st_mtime < cutoff_time:
                    try:
                        batch_file.unlink()
                        cleaned += 1
                    except Exception as e:
                        logger.warning(f"Failed to cleanup {batch_file}: {e}")
            
            cleanup_stats[level] = cleaned
            logger.info(f"🧹 Cleaned {cleaned} old batch files from {level} cache")
        
        return cleanup_stats
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics"""
        return {
            "metrics": self.metrics.copy(),
            "storage_config": {
                "io_workers": self.io_workers,
                "write_buffer_size": self.write_buffer_size,
                "compression_enabled": self.use_compression,
                "cache_levels": list(self.cache_levels.keys())
            },
            "storage_usage": self._get_storage_usage()
        }
    
    def _get_storage_usage(self) -> Dict[str, Dict[str, Any]]:
        """Get storage usage statistics by level"""
        usage = {}
        
        for level, level_path in self.cache_levels.items():
            batch_files = list(level_path.glob("*.batch"))
            total_size = sum(f.stat().st_size for f in batch_files)
            
            usage[level] = {
                "batch_files": len(batch_files),
                "total_size_bytes": total_size,
                "total_size_mb": total_size / (1024 * 1024),
                "oldest_file": min(batch_files, key=lambda p: p.stat().st_mtime).name if batch_files else None,
                "newest_file": max(batch_files, key=lambda p: p.stat().st_mtime).name if batch_files else None
            }
        
        return usage


# Global instance
_storage_instance = None

async def get_high_performance_storage() -> HighPerformanceLocalStorage:
    """Get or create high-performance storage instance"""
    global _storage_instance
    if _storage_instance is None:
        _storage_instance = HighPerformanceLocalStorage()
    return _storage_instance