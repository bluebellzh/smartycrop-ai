"""
Authentication and authorization utilities
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
import structlog
import hashlib
import secrets

from app.core.config import get_settings
from app.core.dependencies import get_db
from app.core.exceptions import AuthenticationError
from app.models.database import ApiKey

logger = structlog.get_logger()
settings = get_settings()

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

# FastAPI security
security = HTTPBearer()


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Dict[str, Any]:
    """Decode and validate JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise AuthenticationError("Invalid token")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash password"""
    return pwd_context.hash(password)


def generate_api_key() -> str:
    """Generate a new API key"""
    return f"ik_{secrets.token_urlsafe(32)}"


def hash_api_key(api_key: str) -> str:
    """Hash API key for storage"""
    return hashlib.sha256(api_key.encode()).hexdigest()


async def validate_api_key(api_key: str, db: AsyncSession) -> Optional[ApiKey]:
    """Validate API key and return key object"""
    key_hash = hash_api_key(api_key)
    
    stmt = select(ApiKey).where(
        ApiKey.key_hash == key_hash,
        ApiKey.is_active == True
    )
    result = await db.execute(stmt)
    api_key_obj = result.scalar_one_or_none()
    
    if not api_key_obj:
        return None
    
    # Check expiration
    if api_key_obj.expires_at and api_key_obj.expires_at < datetime.utcnow():
        return None
    
    # Update last used timestamp
    update_stmt = update(ApiKey).where(
        ApiKey.id == api_key_obj.id
    ).values(
        last_used_at=datetime.utcnow(),
        total_requests=ApiKey.total_requests + 1
    )
    await db.execute(update_stmt)
    await db.commit()
    
    return api_key_obj


async def get_current_api_key(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> ApiKey:
    """Dependency to get current API key from request"""
    api_key = credentials.credentials
    
    if not api_key.startswith("ik_"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key format",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    api_key_obj = await validate_api_key(api_key, db)
    
    if not api_key_obj:
        logger.warning("Invalid API key attempt", api_key_prefix=api_key[:10])
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired API key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return api_key_obj


async def check_rate_limit(api_key: ApiKey, redis_client) -> bool:
    """Check if API key has exceeded rate limit"""
    from app.core.redis import cache
    
    # Use sliding window counter
    current_minute = datetime.utcnow().strftime("%Y%m%d%H%M")
    key = f"rate_limit:{api_key.id}:{current_minute}"
    
    current_count = await cache.increment(key)
    
    # Set expiration on first increment
    if current_count == 1:
        await cache.expire(key, 60)
    
    return current_count <= api_key.rate_limit


class RateLimitDependency:
    """Rate limiting dependency"""
    
    async def __call__(
        self,
        api_key: ApiKey = Depends(get_current_api_key)
    ) -> ApiKey:
        """Check rate limit for current request"""
        from app.core.redis import get_redis
        
        redis_client = await get_redis()
        
        if not await check_rate_limit(api_key, redis_client):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded: {api_key.rate_limit} requests per minute",
                headers={"Retry-After": "60"}
            )
        
        return api_key


# Create rate limit dependency instance
require_rate_limit = RateLimitDependency()