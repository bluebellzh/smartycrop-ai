"""
Prometheus metrics for production monitoring
"""
from prometheus_client import Counter, Histogram, Gauge, Info
from functools import wraps
import time
from typing import Callable, Any
import structlog

logger = structlog.get_logger()

# Request metrics
http_requests_total = Counter(
    'http_requests_total',
    'Total number of HTTP requests',
    ['method', 'endpoint', 'status']
)

http_request_duration_seconds = Histogram(
    'http_request_duration_seconds',
    'HTTP request latency',
    ['method', 'endpoint']
)

# Job processing metrics
jobs_created_total = Counter(
    'jobs_created_total',
    'Total number of jobs created',
    ['mode']
)

jobs_completed_total = Counter(
    'jobs_completed_total',
    'Total number of jobs completed',
    ['mode', 'status']
)

job_processing_duration_seconds = Histogram(
    'job_processing_duration_seconds',
    'Job processing time',
    ['mode'],
    buckets=(0.1, 0.5, 1.0, 2.5, 5.0, 10.0, 30.0, 60.0, 120.0)
)

# Active jobs gauge
active_jobs = Gauge(
    'active_jobs',
    'Number of currently active jobs',
    ['mode']
)

# Queue metrics
queue_depth = Gauge(
    'queue_depth',
    'Number of jobs in queue',
    ['queue_name']
)

# AI model metrics
ai_model_loaded = Gauge(
    'ai_model_loaded',
    'Whether AI model is loaded',
    ['model_name']
)

ai_model_inference_duration_seconds = Histogram(
    'ai_model_inference_duration_seconds',
    'AI model inference time',
    ['model_name', 'mode']
)

ai_model_errors_total = Counter(
    'ai_model_errors_total',
    'Total number of AI model errors',
    ['model_name', 'error_type']
)

# File processing metrics
files_processed_total = Counter(
    'files_processed_total',
    'Total number of files processed',
    ['mode', 'file_type']
)

file_size_bytes = Histogram(
    'file_size_bytes',
    'Size of processed files',
    ['mode'],
    buckets=(1024, 10240, 102400, 1048576, 10485760, 104857600)  # 1KB to 100MB
)

# Background removal metrics
background_removal_total = Counter(
    'background_removal_total',
    'Total background removal operations',
    ['mode', 'status']
)

background_replacement_total = Counter(
    'background_replacement_total',
    'Total background replacement operations',
    ['background_type']
)

# Storage metrics (for temporary files)
temp_storage_usage_bytes = Gauge(
    'temp_storage_usage_bytes',
    'Current temporary storage usage'
)

temp_files_count = Gauge(
    'temp_files_count',
    'Number of temporary files'
)

cleanup_operations_total = Counter(
    'cleanup_operations_total',
    'Total cleanup operations performed'
)

# Cache metrics
cache_hits_total = Counter(
    'cache_hits_total',
    'Total cache hits',
    ['cache_type']
)

cache_misses_total = Counter(
    'cache_misses_total',
    'Total cache misses',
    ['cache_type']
)

cache_evictions_total = Counter(
    'cache_evictions_total',
    'Total cache evictions',
    ['cache_type']
)

# API key metrics
api_key_requests_total = Counter(
    'api_key_requests_total',
    'Total requests by API key',
    ['key_name']
)

api_key_rate_limit_exceeded_total = Counter(
    'api_key_rate_limit_exceeded_total',
    'Total rate limit exceeded events',
    ['key_name']
)

# Runware API metrics
runware_api_calls = Counter(
    'runware_api_calls_total',
    'Total Runware API calls',
    ['status', 'model']
)

runware_api_cost = Counter(
    'runware_api_cost_total',
    'Total Runware API cost in cents',
    ['model']
)

runware_processing_time = Histogram(
    'runware_processing_time_seconds',
    'Runware API processing time',
    ['model'],
    buckets=(0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0)
)

# System info
system_info = Info(
    'system_info',
    'System information'
)

# Initialize system info
system_info.info({
    'version': '1.0.0',
    'mode': 'production',
    'architecture': 'stateless'
})

# Decorators for metric collection
def track_request_metrics(func: Callable) -> Callable:
    """Decorator to track HTTP request metrics"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        status = 500
        
        try:
            result = await func(*args, **kwargs)
            status = getattr(result, 'status_code', 200)
            return result
        except Exception as e:
            logger.error(f"Request error: {str(e)}")
            raise
        finally:
            duration = time.time() - start_time
            endpoint = kwargs.get('request', {}).url.path if 'request' in kwargs else 'unknown'
            method = kwargs.get('request', {}).method if 'request' in kwargs else 'unknown'
            
            http_requests_total.labels(
                method=method,
                endpoint=endpoint,
                status=status
            ).inc()
            
            http_request_duration_seconds.labels(
                method=method,
                endpoint=endpoint
            ).observe(duration)
    
    return wrapper


def track_job_metrics(mode: str):
    """Decorator to track job processing metrics"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            active_jobs.labels(mode=mode).inc()
            start_time = time.time()
            status = 'failed'
            
            try:
                result = await func(*args, **kwargs)
                status = 'success'
                return result
            except Exception as e:
                logger.error(f"Job processing error: {str(e)}")
                raise
            finally:
                duration = time.time() - start_time
                active_jobs.labels(mode=mode).dec()
                jobs_completed_total.labels(mode=mode, status=status).inc()
                job_processing_duration_seconds.labels(mode=mode).observe(duration)
        
        return wrapper
    return decorator


def track_ai_inference(model_name: str, mode: str):
    """Decorator to track AI model inference metrics"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            
            try:
                result = await func(*args, **kwargs)
                return result
            except Exception as e:
                error_type = type(e).__name__
                ai_model_errors_total.labels(
                    model_name=model_name,
                    error_type=error_type
                ).inc()
                raise
            finally:
                duration = time.time() - start_time
                ai_model_inference_duration_seconds.labels(
                    model_name=model_name,
                    mode=mode
                ).observe(duration)
        
        return wrapper
    return decorator


# Helper functions for metric updates
def update_queue_metrics(queue_stats: dict):
    """Update queue depth metrics"""
    for queue_name, depth in queue_stats.items():
        queue_depth.labels(queue_name=queue_name).set(depth)


def update_storage_metrics(storage_stats: dict):
    """Update storage usage metrics"""
    temp_storage_usage_bytes.set(storage_stats.get('temp_usage_bytes', 0))
    temp_files_count.set(storage_stats.get('temp_files_count', 0))


def track_file_processed(mode: str, file_type: str, file_size: int):
    """Track file processing metrics"""
    files_processed_total.labels(mode=mode, file_type=file_type).inc()
    file_size_bytes.labels(mode=mode).observe(file_size)


def track_background_removal(mode: str, success: bool):
    """Track background removal metrics"""
    status = 'success' if success else 'failed'
    background_removal_total.labels(mode=mode, status=status).inc()


def track_background_replacement(background_type: str):
    """Track background replacement metrics"""
    background_replacement_total.labels(background_type=background_type).inc()


def track_cache_operation(cache_type: str, operation: str):
    """Track cache operations"""
    if operation == 'hit':
        cache_hits_total.labels(cache_type=cache_type).inc()
    elif operation == 'miss':
        cache_misses_total.labels(cache_type=cache_type).inc()
    elif operation == 'eviction':
        cache_evictions_total.labels(cache_type=cache_type).inc()


def track_api_key_usage(key_name: str, rate_limited: bool = False):
    """Track API key usage"""
    api_key_requests_total.labels(key_name=key_name).inc()
    if rate_limited:
        api_key_rate_limit_exceeded_total.labels(key_name=key_name).inc()


def track_cleanup_operation():
    """Track cleanup operations"""
    cleanup_operations_total.inc()