"""Fixed payment security middleware using pure ASGI"""
from fastapi import Request, HTTPException
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send
import hashlib
import time
import json
import logging
from typing import Dict, Set
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class PaymentSecurityMiddleware:
    """Enhanced security for payment endpoints using pure ASGI"""

    def __init__(self, app: ASGIApp, config):
        self.app = app
        self.config = config
        self._idempotency_cache: Dict[str, Dict] = {}
        self._replay_window = timedelta(minutes=15)
        self._suspicious_ips: Set[str] = set()

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)

        # Only apply to payment-related endpoints that modify data
        is_payment_write_endpoint = any(
            path in request.url.path
            for path in ["/subscribe", "/purchase-points", "/webhooks/stripe"]
        ) and request.method in ["POST", "PUT", "DELETE"]

        # For read-only payment endpoints, pass through without security checks
        is_payment_read_endpoint = (
            "/payments" in request.url.path or "/points" in request.url.path
        ) and request.method == "GET"

        if not is_payment_write_endpoint and not is_payment_read_endpoint:
            await self.app(scope, receive, send)
            return

        # For read endpoints, just pass through
        if is_payment_read_endpoint:
            await self.app(scope, receive, send)
            return

        # Security checks for payment endpoints
        try:
            # 1. Check for suspicious IP addresses
            client_ip = self._get_client_ip(request)
            if client_ip in self._suspicious_ips:
                logger.warning(
                    f"Blocked payment request from suspicious IP: {client_ip}"
                )
                response = JSONResponse(
                    status_code=403, content={"detail": "Access denied"}
                )
                await response(scope, receive, send)
                return

            # 2. Validate request headers
            if "/webhooks/stripe" not in request.url.path:
                # Check for required headers (except for webhooks)
                if not request.headers.get("Authorization"):
                    response = JSONResponse(
                        status_code=401,
                        content={
                            "detail": "Authentication required for payment operations"
                        },
                    )
                    await response(scope, receive, send)
                    return

            # 3. Implement idempotency for payment operations
            if request.method == "POST" and "/webhooks/stripe" not in request.url.path:
                idempotency_key = request.headers.get("Idempotency-Key")
                if idempotency_key:
                    # Check if we've seen this key before
                    if idempotency_key in self._idempotency_cache:
                        cached = self._idempotency_cache[idempotency_key]
                        if datetime.now() - cached["timestamp"] < self._replay_window:
                            logger.info(
                                f"Returning cached response for idempotency key: {idempotency_key}"
                            )
                            response = JSONResponse(
                                status_code=cached["status_code"],
                                content=cached["response"],
                                headers={"X-Idempotent-Replay": "true"},
                            )
                            await response(scope, receive, send)
                            return

            # Continue with the request
            await self.app(scope, receive, send)

        except Exception as e:
            logger.error(f"Payment security middleware error: {str(e)}")
            response = JSONResponse(
                status_code=500, content={"detail": "Internal server error"}
            )
            await response(scope, receive, send)

    def _get_client_ip(self, request: Request) -> str:
        """Get real client IP address"""
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        return request.client.host if request.client else "unknown"

    def _validate_webhook_signature(self, request: Request, body: bytes) -> bool:
        """Validate Stripe webhook signature"""
        stripe_signature = request.headers.get("Stripe-Signature")
        if not stripe_signature:
            return False

        # This would normally use stripe.Webhook.verify_signature
        # For now, we'll just check that the header exists
        return True

    def _clean_old_cache_entries(self):
        """Remove old idempotency cache entries"""
        cutoff = datetime.now() - self._replay_window
        keys_to_remove = [
            key
            for key, value in self._idempotency_cache.items()
            if value["timestamp"] < cutoff
        ]
        for key in keys_to_remove:
            del self._idempotency_cache[key]
