"""
Metrics Collection Service
Collects and updates various system metrics for Prometheus
"""
import asyncio
import psutil
from pathlib import Path
from typing import Dict, Any
import structlog
from datetime import datetime
import os

from app.core.metrics import (
    update_queue_metrics,
    update_storage_metrics,
    ai_model_loaded,
    temp_storage_usage_bytes,
    temp_files_count
)
from app.core.redis import get_redis
from app.core.config import get_settings

logger = structlog.get_logger()
settings = get_settings()


class MetricsCollector:
    """Collects system and application metrics"""
    
    def __init__(self):
        self.running = False
        self.collection_interval = 30  # seconds
        self.temp_dirs = [
            Path("/tmp"),
            Path(settings.storage_path) / "temp" if hasattr(settings, 'storage_path') else None,
            Path("./storage/temp")
        ]
    
    async def start(self):
        """Start metrics collection"""
        self.running = True
        logger.info("Starting metrics collector")
        
        # Start collection tasks
        asyncio.create_task(self._collect_queue_metrics())
        asyncio.create_task(self._collect_storage_metrics())
        asyncio.create_task(self._collect_ai_model_metrics())
    
    async def stop(self):
        """Stop metrics collection"""
        self.running = False
        logger.info("Stopping metrics collector")
    
    async def _collect_queue_metrics(self):
        """Collect queue depth metrics from Redis/Celery"""
        while self.running:
            try:
                redis_client = await get_redis()
                
                # Get Celery queue lengths
                queue_stats = {}
                
                # Check default celery queue
                default_queue_len = await redis_client.llen("celery")
                queue_stats["celery"] = default_queue_len
                
                # Check priority queues
                for priority in ["high", "low"]:
                    queue_key = f"celery:{priority}"
                    queue_len = await redis_client.llen(queue_key)
                    queue_stats[priority] = queue_len
                
                # Check processing mode specific queues
                for mode in ["icon", "portrait", "object"]:
                    queue_key = f"celery:{mode}"
                    queue_len = await redis_client.llen(queue_key)
                    queue_stats[mode] = queue_len
                
                update_queue_metrics(queue_stats)
                
            except Exception as e:
                logger.error(f"Error collecting queue metrics: {str(e)}")
            
            await asyncio.sleep(self.collection_interval)
    
    async def _collect_storage_metrics(self):
        """Collect temporary storage usage metrics"""
        while self.running:
            try:
                total_usage = 0
                total_files = 0
                
                for temp_dir in self.temp_dirs:
                    if temp_dir and temp_dir.exists():
                        usage, files = self._calculate_directory_stats(temp_dir)
                        total_usage += usage
                        total_files += files
                
                # Update metrics
                storage_stats = {
                    'temp_usage_bytes': total_usage,
                    'temp_files_count': total_files
                }
                update_storage_metrics(storage_stats)
                
                # Also update gauges directly
                temp_storage_usage_bytes.set(total_usage)
                temp_files_count.set(total_files)
                
            except Exception as e:
                logger.error(f"Error collecting storage metrics: {str(e)}")
            
            await asyncio.sleep(self.collection_interval)
    
    async def _collect_ai_model_metrics(self):
        """Collect AI model status metrics"""
        while self.running:
            try:
                # Check if AI models are loaded
                # This would integrate with actual AI model manager
                from app.core.ai_models import ai_models
                
                if hasattr(ai_models, 'rembg_model'):
                    ai_model_loaded.labels(model_name='rembg').set(
                        1 if ai_models.rembg_model is not None else 0
                    )
                
                if hasattr(ai_models, 'portrait_model'):
                    ai_model_loaded.labels(model_name='u2net_human_seg').set(
                        1 if ai_models.portrait_model is not None else 0
                    )
                
                if hasattr(ai_models, 'modnet_model'):
                    ai_model_loaded.labels(model_name='modnet').set(
                        1 if ai_models.modnet_model is not None else 0
                    )
                
            except Exception as e:
                logger.error(f"Error collecting AI model metrics: {str(e)}")
            
            await asyncio.sleep(self.collection_interval)
    
    def _calculate_directory_stats(self, directory: Path) -> tuple:
        """Calculate directory size and file count"""
        total_size = 0
        file_count = 0
        
        try:
            for entry in directory.rglob('*'):
                if entry.is_file():
                    try:
                        total_size += entry.stat().st_size
                        file_count += 1
                    except (OSError, IOError):
                        pass
        except Exception as e:
            logger.warning(f"Error calculating stats for {directory}: {str(e)}")
        
        return total_size, file_count
    
    async def collect_realtime_stats(self) -> Dict[str, Any]:
        """Collect real-time system statistics"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=0.1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            
            # Disk usage
            disk_usage = psutil.disk_usage('/')
            
            # Network I/O
            net_io = psutil.net_io_counters()
            
            # Process specific stats
            process = psutil.Process()
            process_memory = process.memory_info()
            
            return {
                'timestamp': datetime.utcnow().isoformat(),
                'system': {
                    'cpu_percent': cpu_percent,
                    'memory': {
                        'total': memory.total,
                        'available': memory.available,
                        'percent': memory.percent,
                        'used': memory.used
                    },
                    'disk': {
                        'total': disk_usage.total,
                        'used': disk_usage.used,
                        'free': disk_usage.free,
                        'percent': disk_usage.percent
                    },
                    'network': {
                        'bytes_sent': net_io.bytes_sent,
                        'bytes_recv': net_io.bytes_recv,
                        'packets_sent': net_io.packets_sent,
                        'packets_recv': net_io.packets_recv
                    }
                },
                'process': {
                    'memory_rss': process_memory.rss,
                    'memory_vms': process_memory.vms,
                    'cpu_percent': process.cpu_percent(),
                    'num_threads': process.num_threads(),
                    'num_fds': process.num_fds() if hasattr(process, 'num_fds') else None
                }
            }
        except Exception as e:
            logger.error(f"Error collecting realtime stats: {str(e)}")
            return {}


# Global metrics collector instance
metrics_collector = MetricsCollector()


async def start_metrics_collection():
    """Start the metrics collection service"""
    await metrics_collector.start()


async def stop_metrics_collection():
    """Stop the metrics collection service"""
    await metrics_collector.stop()


async def get_system_stats() -> Dict[str, Any]:
    """Get current system statistics"""
    return await metrics_collector.collect_realtime_stats()