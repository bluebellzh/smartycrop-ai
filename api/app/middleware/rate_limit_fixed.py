"""
Fixed IP-based rate limiting middleware using pure ASGI
"""
from fastapi import Request, HTTPException
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send
import time
import asyncio
from typing import Dict, List
from collections import defaultdict
import ipaddress
import structlog
from app.core.config import get_settings

logger = structlog.get_logger()
settings = get_settings()


class IPRateLimitMiddleware:
    """Middleware for IP-based rate limiting using pure ASGI"""

    def __init__(self, app: ASGIApp):
        self.app = app
        settings = get_settings()
        self.anonymous_calls = settings.rate_limit_anonymous_calls
        self.anonymous_period = settings.rate_limit_anonymous_period
        self.authenticated_calls = settings.rate_limit_authenticated_calls
        self.authenticated_period = settings.rate_limit_authenticated_period
        self.clients: Dict[str, List[float]] = defaultdict(list)

        # Start cleanup task
        asyncio.create_task(self._cleanup_old_entries())

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)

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
            await self.app(scope, receive, send)
            return

        # Skip rate limiting for OPTIONS requests (CORS preflight)
        if request.method == "OPTIONS":
            await self.app(scope, receive, send)
            return

        # Check if user is authenticated
        is_authenticated = bool(request.headers.get("Authorization"))

        # For anonymous users, only apply rate limiting to POST requests
        # GET requests should be unlimited for anonymous users to allow viewing results
        if not is_authenticated and request.method != "POST":
            await self.app(scope, receive, send)
            return

        # Get client IP
        client_ip = self._get_client_ip(request)

        # Special handling for auth endpoints - more lenient rate limiting
        is_auth_endpoint = request.url.path.startswith("/api/v1/auth/")

        # Select rate limit based on endpoint type and authentication
        if is_auth_endpoint:
            # Auth endpoints get 30 requests per 5 minutes
            max_calls = 30
            period = 300
        elif is_authenticated:
            max_calls = self.authenticated_calls
            period = self.authenticated_period
        else:
            # Anonymous users: only POST requests are rate limited
            max_calls = self.anonymous_calls
            period = self.anonymous_period

        # Check rate limit
        now = time.time()
        # Include endpoint type in key so auth endpoints have separate rate limit bucket
        endpoint_type = "auth" if is_auth_endpoint else "api"
        client_key = f"{client_ip}:{endpoint_type}:{is_authenticated}"

        # Clean old entries for this client
        self.clients[client_key] = [
            timestamp
            for timestamp in self.clients[client_key]
            if now - timestamp < period
        ]

        # Check if limit exceeded
        if len(self.clients[client_key]) >= max_calls:
            response = JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Please try again later."},
                headers={
                    "X-RateLimit-Limit": str(max_calls),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(int(self.clients[client_key][0] + period)),
                },
            )
            await response(scope, receive, send)
            return

        # Add current request
        self.clients[client_key].append(now)

        # Add rate limit headers
        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                headers = dict(message.get("headers", []))
                headers[b"x-ratelimit-limit"] = str(max_calls).encode()
                headers[b"x-ratelimit-remaining"] = str(
                    max_calls - len(self.clients[client_key])
                ).encode()
                headers[b"x-ratelimit-reset"] = str(int(now + period)).encode()

                message["headers"] = [(k, v) for k, v in headers.items()]

            await send(message)

        await self.app(scope, receive, send_with_headers)

    def _get_client_ip(self, request: Request) -> str:
        """Get real client IP address"""
        # Check X-Forwarded-For header (from proxy/load balancer)
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            # Take the first IP in the chain
            client_ip = forwarded_for.split(",")[0].strip()
        else:
            # Fallback to direct connection IP
            client_ip = request.client.host if request.client else "unknown"

        # Validate IP address
        try:
            ipaddress.ip_address(client_ip)
            return client_ip
        except ValueError:
            logger.warning(f"Invalid IP address: {client_ip}")
            return "unknown"

    async def _cleanup_old_entries(self):
        """Periodically clean up old rate limit entries"""
        while True:
            try:
                await asyncio.sleep(300)  # Run every 5 minutes

                now = time.time()
                max_period = max(self.anonymous_period, self.authenticated_period)

                # Clean up old entries
                for client_key in list(self.clients.keys()):
                    self.clients[client_key] = [
                        timestamp
                        for timestamp in self.clients[client_key]
                        if now - timestamp < max_period
                    ]

                    # Remove empty entries
                    if not self.clients[client_key]:
                        del self.clients[client_key]

                logger.debug(
                    f"Cleaned up rate limit entries. Active clients: {len(self.clients)}"
                )

            except Exception as e:
                logger.error(f"Error in rate limit cleanup: {str(e)}")
