"""
Anonymous user tracking service with rate limiting
"""
import hashlib
import json
from datetime import datetime, timedelta
from typing import Tuple, Optional
from fastapi import Request, Response
import structlog
from app.core.config import get_settings

logger = structlog.get_logger()


class AnonymousUserTracker:
    """Service for tracking anonymous user usage"""
    
    def __init__(self, redis_client):
        self.redis = redis_client
        self.settings = get_settings()
        self.cookie_name = "smartycrop_anon_id"
        self.cookie_max_age = 30 * 24 * 60 * 60  # 30 days
    
    async def get_user_identifier(self, request: Request, response: Optional[Response] = None) -> str:
        """
        Get unique identifier for anonymous user using cookies + fingerprint
        
        Args:
            request: FastAPI request object
            response: FastAPI response object for setting cookies
            
        Returns:
            Unique anonymous user identifier
        """
        # First, check for existing cookie
        anon_id = request.cookies.get(self.cookie_name)
        
        if not anon_id:
            # Generate new identifier using multiple factors
            ip = self._get_real_ip(request)
            user_agent = request.headers.get("User-Agent", "")
            accept_lang = request.headers.get("Accept-Language", "")
            
            # Create fingerprint
            fingerprint = f"{ip}:{user_agent}:{accept_lang}"
            anon_id = hashlib.sha256(fingerprint.encode()).hexdigest()[:16]
            
            # Set cookie if response object is provided and consent is given
            if response:
                # Check for consent in cookies
                consent_cookie = request.cookies.get("cookie-consent")
                if consent_cookie:
                    try:
                        consent_data = json.loads(consent_cookie)
                        if consent_data.get("necessary", False):
                            response.set_cookie(
                                key=self.cookie_name,
                                value=anon_id,
                                max_age=self.cookie_max_age,
                                httponly=True,
                                secure=True,  # HTTPS only in production
                                samesite="lax"
                            )
                    except json.JSONDecodeError:
                        logger.warning("Invalid cookie consent data")
        
        return f"anon:{anon_id}"
    
    async def check_usage_limit(self, identifier: str) -> Tuple[bool, int]:
        """
        Check if user has reached usage limit
        
        Args:
            identifier: User identifier
            
        Returns:
            Tuple of (can_use, current_usage_count)
        """
        key = f"usage:{identifier}"
        usage = await self.redis.get(key)
        current_count = int(usage) if usage else 0
        can_use = current_count < self.settings.anonymous_free_limit
        
        logger.info(
            "Checking anonymous usage limit",
            identifier=identifier,
            current_count=current_count,
            limit=self.settings.anonymous_free_limit,
            can_use=can_use
        )
        
        return can_use, current_count
    
    async def increment_usage(self, identifier: str) -> int:
        """
        Increment usage counter for anonymous user
        
        Args:
            identifier: User identifier
            
        Returns:
            New usage count
        """
        key = f"usage:{identifier}"
        new_count = await self.redis.incr(key)
        
        # Set 24-hour expiry for rolling limit
        await self.redis.expire(key, 86400)
        
        logger.info(
            "Incremented anonymous usage",
            identifier=identifier,
            new_count=new_count
        )
        
        return new_count
    
    async def get_remaining_uses(self, identifier: str) -> int:
        """Get remaining uses for anonymous user"""
        _, current_count = await self.check_usage_limit(identifier)
        return max(0, self.settings.anonymous_free_limit - current_count)
    
    def _get_real_ip(self, request: Request) -> str:
        """
        Get real IP considering proxies and CDNs
        
        Args:
            request: FastAPI request object
            
        Returns:
            Real IP address
        """
        # Cloudflare
        cf_ip = request.headers.get("CF-Connecting-IP")
        if cf_ip:
            return cf_ip
        
        # Standard proxy headers
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            # Get the first IP in the chain
            return forwarded.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fall back to direct connection
        if request.client:
            return request.client.host
        
        return "unknown"