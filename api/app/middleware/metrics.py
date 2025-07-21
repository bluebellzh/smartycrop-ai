"""
Metrics collection middleware
"""
import time
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.core.metrics import http_requests_total, http_request_duration_seconds
import structlog

logger = structlog.get_logger(__name__)


class MetricsMiddleware(BaseHTTPMiddleware):
    """Middleware to collect HTTP request metrics"""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        """Process request and collect metrics"""
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Extract path and method
        path = request.url.path
        method = request.method
        status = response.status_code
        
        # Skip metrics endpoint to avoid recursion
        if path == "/metrics":
            return response
        
        # Normalize paths to avoid high cardinality
        normalized_path = self._normalize_path(path)
        
        # Update metrics
        http_requests_total.labels(
            method=method,
            endpoint=normalized_path,
            status=status
        ).inc()
        
        http_request_duration_seconds.labels(
            method=method,
            endpoint=normalized_path
        ).observe(duration)
        
        return response
    
    def _normalize_path(self, path: str) -> str:
        """Normalize path to avoid high cardinality in metrics"""
        # Replace UUIDs with placeholder
        import re
        
        # UUID pattern
        uuid_pattern = r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'
        path = re.sub(uuid_pattern, '{id}', path, flags=re.IGNORECASE)
        
        # Replace numeric IDs
        path = re.sub(r'/\d+', '/{id}', path)
        
        # Common patterns
        patterns = {
            r'/jobs/[^/]+': '/jobs/{job_id}',
            r'/extractions/[^/]+': '/extractions/{job_id}',
            r'/results/[^/]+': '/results/{job_id}',
            r'/files/[^/]+': '/files/{file_id}',
        }
        
        for pattern, replacement in patterns.items():
            path = re.sub(pattern, replacement, path)
        
        return path