"""Payment security middleware for enhanced protection"""
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import hashlib
import time
import json
import logging
from typing import Dict, Set
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class PaymentSecurityMiddleware(BaseHTTPMiddleware):
    """Enhanced security for payment endpoints"""
    
    def __init__(self, app, config):
        super().__init__(app)
        self.config = config
        self._idempotency_cache: Dict[str, Dict] = {}
        self._replay_window = timedelta(minutes=15)
        self._suspicious_ips: Set[str] = set()
        
    async def dispatch(self, request: Request, call_next) -> Response:
        # Only apply to payment-related endpoints that modify data
        is_payment_write_endpoint = any(path in request.url.path for path in [
            "/subscribe", "/purchase-points", "/webhooks/stripe"
        ]) and request.method in ["POST", "PUT", "DELETE"]
        
        # For read-only payment endpoints, pass through without security checks
        is_payment_read_endpoint = ("/payments" in request.url.path or "/points" in request.url.path) and request.method == "GET"
        
        if not is_payment_write_endpoint and not is_payment_read_endpoint:
            return await call_next(request)
        
        # For read endpoints, just pass through
        if is_payment_read_endpoint:
            return await call_next(request)
        
        # Security checks for payment endpoints
        try:
            # 1. Check for suspicious IP addresses
            client_ip = self._get_client_ip(request)
            if client_ip in self._suspicious_ips:
                logger.warning(f"Blocked payment request from suspicious IP: {client_ip}")
                raise HTTPException(status_code=403, detail="Access denied")
            
            # 2. Validate request headers
            if "/webhooks/stripe" not in request.url.path:
                # Regular payment endpoints should have proper headers
                if not request.headers.get("user-agent"):
                    raise HTTPException(status_code=400, detail="Invalid request headers")
            
            # 3. Check idempotency for POST requests
            if request.method == "POST" and "X-Idempotency-Key" in request.headers:
                idempotency_key = request.headers["X-Idempotency-Key"]
                cached_response = self._check_idempotency(idempotency_key)
                if cached_response:
                    logger.info(f"Returning cached response for idempotency key: {idempotency_key}")
                    return Response(
                        content=json.dumps(cached_response["data"]),
                        status_code=cached_response["status_code"],
                        headers=cached_response["headers"]
                    )
            
            # 4. Add security headers to request state
            request.state.client_ip = client_ip
            request.state.user_agent = request.headers.get("user-agent", "")
            request.state.request_timestamp = datetime.utcnow()
            
            # Process the request
            response = await call_next(request)
            
            # 5. Cache successful idempotent responses
            if (request.method == "POST" and 
                "X-Idempotency-Key" in request.headers and 
                response.status_code < 400):
                await self._cache_idempotent_response(
                    request.headers["X-Idempotency-Key"],
                    response
                )
            
            # 6. Add security headers to response
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
            
            # For payment pages, add stricter CSP
            if "/payments" in request.url.path or "/billing" in request.url.path:
                response.headers["Content-Security-Policy"] = (
                    "frame-ancestors 'none'; "
                    "form-action 'self' https://checkout.stripe.com; "
                    "script-src 'self' https://js.stripe.com"
                )
            
            return response
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Payment security middleware error: {str(e)}")
            # Don't mark IP as suspicious for general errors
            # Only mark suspicious for specific security violations
            raise HTTPException(status_code=500, detail="Security check failed")
    
    def _get_client_ip(self, request: Request) -> str:
        """Extract client IP with proxy support"""
        # Check X-Forwarded-For header (common with proxies/load balancers)
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            # Take the first IP in the chain
            return forwarded.split(",")[0].strip()
        
        # Check X-Real-IP header
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fall back to direct connection IP
        if request.client:
            return request.client.host
        
        return "unknown"
    
    def _check_idempotency(self, key: str) -> Dict:
        """Check if we have a cached response for this idempotency key"""
        # Clean old entries
        self._clean_idempotency_cache()
        
        if key in self._idempotency_cache:
            cached = self._idempotency_cache[key]
            # Check if still within replay window
            if datetime.utcnow() - cached["timestamp"] < self._replay_window:
                return cached
            else:
                # Expired, remove it
                del self._idempotency_cache[key]
        
        return None
    
    async def _cache_idempotent_response(self, key: str, response: Response) -> None:
        """Cache a successful response for idempotency"""
        # Read response body (careful with streaming responses)
        body = b""
        async for chunk in response.body_iterator:
            body += chunk
        
        # Cache the response
        self._idempotency_cache[key] = {
            "timestamp": datetime.utcnow(),
            "data": json.loads(body.decode()) if body else {},
            "status_code": response.status_code,
            "headers": dict(response.headers)
        }
        
        # Reconstruct response body for the client
        response.body_iterator = self._yield_body(body)
    
    async def _yield_body(self, body: bytes):
        """Helper to yield response body"""
        yield body
    
    def _clean_idempotency_cache(self) -> None:
        """Remove expired idempotency entries"""
        now = datetime.utcnow()
        expired_keys = [
            key for key, value in self._idempotency_cache.items()
            if now - value["timestamp"] > self._replay_window
        ]
        for key in expired_keys:
            del self._idempotency_cache[key]
    
    def _mark_suspicious_ip(self, ip: str) -> None:
        """Mark an IP as suspicious for temporary blocking"""
        self._suspicious_ips.add(ip)
        # In production, you might want to persist this to Redis
        logger.warning(f"Marked IP as suspicious: {ip}")
    
    def _is_replay_attack(self, request: Request) -> bool:
        """Check if this might be a replay attack"""
        # This is a simplified check - in production, use more sophisticated methods
        timestamp_header = request.headers.get("X-Request-Timestamp")
        if timestamp_header:
            try:
                request_time = datetime.fromisoformat(timestamp_header)
                if abs((datetime.utcnow() - request_time).total_seconds()) > 300:  # 5 minutes
                    return True
            except ValueError:
                return True
        return False