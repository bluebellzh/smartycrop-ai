"""
IP-based rate limiting middleware
"""
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import time
import asyncio
from typing import Dict, List
from collections import defaultdict
import ipaddress
import structlog
from app.core.config import get_settings

logger = structlog.get_logger()
settings = get_settings()


class IPRateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware for IP-based rate limiting"""

    def __init__(self, app):
        super().__init__(app)
        settings = get_settings()
        self.anonymous_calls = settings.rate_limit_anonymous_calls
        self.anonymous_period = settings.rate_limit_anonymous_period
        self.authenticated_calls = settings.rate_limit_authenticated_calls
        self.authenticated_period = settings.rate_limit_authenticated_period
        self.clients: Dict[str, List[float]] = defaultdict(list)

        # Start cleanup task
        asyncio.create_task(self._cleanup_old_entries())

    async def dispatch(self, request: Request, call_next):
        """Process request with rate limiting"""
        # Skip rate limiting for health checks and docs
        allowed_paths = ["/health"]

        # Allow docs only in non-production environments
        if settings.environment != "production":
            allowed_paths.extend(
                [
                    "/docs",
                    "/redoc",
                    "/openapi.json",
                    "/api/docs",
                    "/api/redoc",
                    "/api/openapi.json",
                ]
            )

        if request.url.path in allowed_paths:
            return await call_next(request)

        # Check if user is authenticated
        is_authenticated = bool(request.headers.get("Authorization"))

        # Get client IP
        client_ip = self._get_client_ip(request)

        # Check if IP is whitelisted
        if self._is_whitelisted(client_ip):
            return await call_next(request)

        # Apply rate limiting only to extraction endpoints
        if any(
            path in request.url.path
            for path in ["/extract", "/api/v1/extractions", "/remove-background"]
        ):
            # Determine rate limit based on authentication
            calls_limit = (
                self.authenticated_calls if is_authenticated else self.anonymous_calls
            )
            period = (
                self.authenticated_period if is_authenticated else self.anonymous_period
            )

            now = time.time()
            key = f"{client_ip}:{is_authenticated}"

            # Clean old entries for this client
            self.clients[key] = [
                timestamp for timestamp in self.clients[key] if timestamp > now - period
            ]

            # Check rate limit
            if len(self.clients[key]) >= calls_limit:
                # Calculate retry after
                oldest_call = min(self.clients[key])
                retry_after = int(oldest_call + period - now)

                logger.warning(
                    "Rate limit exceeded",
                    client_ip=client_ip,
                    is_authenticated=is_authenticated,
                    calls_made=len(self.clients[key]),
                    limit=calls_limit,
                )

                return JSONResponse(
                    status_code=429,
                    content={
                        "error": "Rate limit exceeded",
                        "message": f"Too many requests. Please try again in {retry_after} seconds.",
                        "retry_after": retry_after,
                        "limit": calls_limit,
                        "period": period,
                    },
                    headers={
                        "X-RateLimit-Limit": str(calls_limit),
                        "X-RateLimit-Remaining": "0",
                        "X-RateLimit-Reset": str(int(oldest_call + period)),
                        "Retry-After": str(retry_after),
                    },
                )

            # Add current request
            self.clients[key].append(now)

            # Process request and add rate limit headers
            response = await call_next(request)
            response.headers["X-RateLimit-Limit"] = str(calls_limit)
            response.headers["X-RateLimit-Remaining"] = str(
                calls_limit - len(self.clients[key])
            )
            response.headers["X-RateLimit-Reset"] = str(int(now + period))

            return response

        return await call_next(request)

    def _get_client_ip(self, request: Request) -> str:
        """Extract real client IP considering proxies"""
        # Cloudflare
        cf_ip = request.headers.get("CF-Connecting-IP")
        if cf_ip:
            return cf_ip

        # Check X-Forwarded-For header (from reverse proxies)
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            # Get the first IP in the chain
            return forwarded.split(",")[0].strip()

        # Check X-Real-IP header (from nginx)
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        # Fall back to direct connection
        if request.client:
            return request.client.host

        return "unknown"

    def _is_whitelisted(self, ip: str) -> bool:
        """Check if IP is in whitelist"""
        if ip == "unknown":
            return False

        whitelist = [
            "127.0.0.1",
            "::1",  # IPv6 localhost
        ]

        # Check if IP is in private range (for internal services)
        try:
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj.is_private:
                return True
        except ValueError:
            pass

        return ip in whitelist

    async def _cleanup_old_entries(self):
        """Periodically clean up old rate limit entries"""
        while True:
            await asyncio.sleep(300)  # Run every 5 minutes
            now = time.time()

            # Clean up old entries
            for client_key in list(self.clients.keys()):
                # Keep only recent entries
                self.clients[client_key] = [
                    timestamp
                    for timestamp in self.clients[client_key]
                    if timestamp
                    > now - max(self.anonymous_period, self.authenticated_period)
                ]

                # Remove empty entries
                if not self.clients[client_key]:
                    del self.clients[client_key]

            logger.info(
                "Rate limit cleanup completed", active_clients=len(self.clients)
            )
