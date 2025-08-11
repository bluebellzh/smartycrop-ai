"""
Optional authentication that allows both API key and anonymous access
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
import structlog
import uuid

from app.core.dependencies import get_db
from app.core.auth import validate_api_key, decode_access_token
from app.models.database import ApiKey, User
from sqlalchemy import select

logger = structlog.get_logger()

# Optional security - doesn't require auth header
security_optional = HTTPBearer(auto_error=False)


async def get_optional_api_key(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_optional),
    db: AsyncSession = Depends(get_db),
) -> Optional[ApiKey]:
    """
    Get API key if provided, otherwise return None (anonymous access)
    This allows both authenticated API access and anonymous web access
    """
    if not credentials:
        # Anonymous access - return None
        return None

    api_key = credentials.credentials

    if not api_key.startswith("ik_"):
        # Invalid format but don't block - just treat as anonymous
        logger.warning(
            "Invalid API key format, treating as anonymous", api_key_prefix=api_key[:10]
        )
        return None

    api_key_obj = await validate_api_key(api_key, db)

    if not api_key_obj:
        # Invalid key but don't block - just treat as anonymous
        logger.warning(
            "Invalid API key, treating as anonymous", api_key_prefix=api_key[:10]
        )
        return None

    return api_key_obj


def get_api_key_id_or_anonymous(
    api_key: Optional[ApiKey] = Depends(get_optional_api_key),
) -> Optional[str]:
    """
    Get API key ID if authenticated, otherwise return None for anonymous access
    """
    if api_key:
        return str(api_key.id)
    else:
        return None


async def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_optional),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """
    Get current user from JWT token if provided, otherwise return None
    This allows both authenticated user access and anonymous access
    """
    if not credentials:
        # Anonymous access - return None
        return None

    token = credentials.credentials

    # Check if this is a JWT token (user auth) or API key
    if token.startswith("ik_"):
        # This is an API key, not a user token
        return None

    try:
        # Try to decode as JWT token
        payload = decode_access_token(token)
        # JWT uses "sub" field for subject (user ID)
        user_id = payload.get("sub") or payload.get("user_id")

        if not user_id:
            return None

        # Get user from database
        stmt = select(User).where(User.id == user_id, User.status == "active")
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

        return user
    except Exception as e:
        logger.warning(
            "Failed to decode user token, treating as anonymous", error=str(e)
        )
        return None
