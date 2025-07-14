"""
Custom middleware for the Icon Extractor API
"""
import time
import uuid
from typing import Callable
from fastapi import Request, Response, HTTPException
from fastapi.responses import JSONResponse
import structlog

from app.core.config import get_settings
from app.core.redis import get_redis
from app.core.exceptions import RateLimitError

logger = structlog.get_logger()
settings = get_settings()


class RequestIDMiddleware:
    """Add unique request ID to each request"""
    
    def __init__(self, app: Callable):
        self.app = app
    
    async def __call__(self, request: Request, call_next: Callable) -> Response:
        # Generate or extract request ID
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        
        # Store in request state
        request.state.request_id = request_id
        
        # Process request
        response = await call_next(request)
        
        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id
        
        return response


class LoggingMiddleware:
    """Log requests and responses"""
    
    def __init__(self, app: Callable):
        self.app = app
    
    async def __call__(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        # Extract request info
        request_id = getattr(request.state, "request_id", "unknown")
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("User-Agent", "unknown")
        
        logger.info(
            "Request started",
            request_id=request_id,
            method=request.method,
            url=str(request.url),
            client_ip=client_ip,
            user_agent=user_agent
        )
        
        try:
            # Process request
            response = await call_next(request)
            
            # Calculate duration
            duration_ms = int((time.time() - start_time) * 1000)
            
            logger.info(
                "Request completed",
                request_id=request_id,
                status_code=response.status_code,
                duration_ms=duration_ms
            )
            
            # Add timing header
            response.headers["X-Process-Time"] = str(duration_ms)
            
            return response
            
        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)
            
            logger.error(
                "Request failed",
                request_id=request_id,
                error=str(e),
                duration_ms=duration_ms,
                exc_info=True
            )
            
            # Re-raise the exception
            raise


class RateLimitMiddleware:
    """Rate limiting middleware using Redis"""
    
    def __init__(self, app: Callable):
        self.app = app
        self.enabled = settings.rate_limit_enabled
        self.default_limit = settings.rate_limit_default
        self.burst_limit = settings.rate_limit_burst
    
    async def __call__(self, request: Request, call_next: Callable) -> Response:
        if not self.enabled:
            return await call_next(request)
        
        # Skip rate limiting for health checks and static assets
        if request.url.path in ["/health", "/metrics", "/", "/api/docs", "/api/openapi.json"]:
            return await call_next(request)
        
        # Extract API key for rate limiting
        api_key = None
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            api_key = auth_header[7:]  # Remove "Bearer " prefix
        
        # Use IP address as fallback identifier
        client_id = api_key or request.client.host if request.client else "unknown"
        
        # Check rate limit
        try:
            await self._check_rate_limit(client_id, request)
        except RateLimitError as e:
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "detail": str(e),
                    "retry_after": e.details.get("retry_after", 60)
                },
                headers={"Retry-After": str(e.details.get("retry_after", 60))}
            )
        
        return await call_next(request)
    
    async def _check_rate_limit(self, client_id: str, request: Request):
        """Check rate limit for client"""
        redis_client = await get_redis()
        current_time = int(time.time())
        window_start = current_time - 60  # 1-minute window
        
        # Use sliding window log approach
        key = f"rate_limit:{client_id}"
        
        # Remove old entries (outside the window)
        await redis_client.zremrangebyscore(key, 0, window_start)
        
        # Count requests in current window
        request_count = await redis_client.zcard(key)
        
        # Check against limit
        limit = self.default_limit
        if request_count >= limit:
            # Check burst allowance
            burst_key = f"rate_limit_burst:{client_id}"
            burst_count = await redis_client.get(burst_key)
            burst_count = int(burst_count) if burst_count else 0
            
            if burst_count >= self.burst_limit:
                raise RateLimitError(
                    limit=limit,
                    window="minute",
                    retry_after=60
                )
            
            # Use burst allowance
            await redis_client.incr(burst_key)
            await redis_client.expire(burst_key, 60)
        
        # Add current request to window
        await redis_client.zadd(key, {str(uuid.uuid4()): current_time})
        await redis_client.expire(key, 60)
        
        # Add rate limit headers to response (will be added by next middleware)
        request.state.rate_limit_info = {
            "limit": limit,
            "remaining": max(0, limit - request_count - 1),
            "reset": current_time + 60
        }


class SecurityHeadersMiddleware:
    """Add security headers to responses"""
    
    def __init__(self, app: Callable):
        self.app = app
    
    async def __call__(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        # Add security headers
        response.headers.update({
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "Content-Security-Policy": "default-src 'self'",
        })
        
        # Add rate limit headers if available
        if hasattr(request.state, "rate_limit_info"):
            info = request.state.rate_limit_info
            response.headers.update({
                "X-RateLimit-Limit": str(info["limit"]),
                "X-RateLimit-Remaining": str(info["remaining"]),
                "X-RateLimit-Reset": str(info["reset"]),
            })
        
        return response


class CORSMiddleware:
    """Custom CORS middleware with advanced features"""
    
    def __init__(
        self,
        app: Callable,
        allow_origins: list = None,
        allow_methods: list = None,
        allow_headers: list = None,
        max_age: int = 600
    ):
        self.app = app
        self.allow_origins = allow_origins or ["*"]
        self.allow_methods = allow_methods or ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
        self.allow_headers = allow_headers or ["*"]
        self.max_age = max_age
    
    async def __call__(self, request: Request, call_next: Callable) -> Response:
        origin = request.headers.get("Origin")
        
        # Handle preflight requests
        if request.method == "OPTIONS":
            response = Response()
            self._add_cors_headers(response, origin)
            return response
        
        # Process normal request
        response = await call_next(request)
        self._add_cors_headers(response, origin)
        
        return response
    
    def _add_cors_headers(self, response: Response, origin: str = None):
        """Add CORS headers to response"""
        if origin and (self.allow_origins == ["*"] or origin in self.allow_origins):
            response.headers["Access-Control-Allow-Origin"] = origin
        elif self.allow_origins == ["*"]:
            response.headers["Access-Control-Allow-Origin"] = "*"
        
        response.headers.update({
            "Access-Control-Allow-Methods": ", ".join(self.allow_methods),
            "Access-Control-Allow-Headers": ", ".join(self.allow_headers),
            "Access-Control-Max-Age": str(self.max_age),
            "Access-Control-Allow-Credentials": "true",
        })


class ErrorHandlingMiddleware:
    """Global error handling middleware"""
    
    def __init__(self, app: Callable):
        self.app = app
    
    async def __call__(self, request: Request, call_next: Callable) -> Response:
        try:
            return await call_next(request)
        except HTTPException:
            # Let FastAPI handle HTTP exceptions
            raise
        except Exception as e:
            # Log unexpected errors
            request_id = getattr(request.state, "request_id", "unknown")
            
            logger.error(
                "Unhandled exception",
                request_id=request_id,
                error=str(e),
                exc_info=True
            )
            
            # Return generic error response
            return JSONResponse(
                status_code=500,
                content={
                    "error": "Internal server error",
                    "request_id": request_id,
                    "detail": "An unexpected error occurred"
                }
            )