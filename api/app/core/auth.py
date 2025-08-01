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
from app.models.database import ApiKey, User, UserApiKey

logger = structlog.get_logger()
settings = get_settings()

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = getattr(settings, 'access_token_expire_minutes', 15)
REFRESH_TOKEN_EXPIRE_DAYS = getattr(settings, 'refresh_token_expire_days', 30)

# FastAPI security
security = HTTPBearer()


def create_access_token(
    data: Dict[str, Any], expires_delta: Optional[timedelta] = None
) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(
    data: Dict[str, Any], expires_delta: Optional[timedelta] = None
) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode.update({"exp": expire, "iat": datetime.utcnow(), "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_user_tokens(user: User) -> Dict[str, str]:
    """Create access and refresh tokens for user"""
    token_data = {
        "sub": str(user.id),  # Standard JWT claim for subject
        "user_id": str(user.id),  # Keep for backward compatibility
        "email": user.email,
        "role": user.role
    }
    
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token({"sub": str(user.id), "user_id": str(user.id)})
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60  # Convert to seconds
    }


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

    stmt = select(ApiKey).where(ApiKey.key_hash == key_hash, ApiKey.is_active == True)
    result = await db.execute(stmt)
    api_key_obj = result.scalar_one_or_none()

    if not api_key_obj:
        return None

    # Check expiration
    if api_key_obj.expires_at and api_key_obj.expires_at < datetime.utcnow():
        return None

    # Update last used timestamp
    update_stmt = (
        update(ApiKey)
        .where(ApiKey.id == api_key_obj.id)
        .values(
            last_used_at=datetime.utcnow(), total_requests=ApiKey.total_requests + 1
        )
    )
    await db.execute(update_stmt)
    await db.commit()

    return api_key_obj


# Authentication Context
class AuthContext:
    """Authentication context for requests"""
    def __init__(self, user_id: Optional[str] = None, auth_method: str = "anonymous", 
                 api_key_id: Optional[str] = None, rate_limit: int = 10,
                 ip_address: Optional[str] = None):
        self.user_id = user_id
        self.auth_method = auth_method  # 'jwt', 'api_key', 'anonymous'
        self.api_key_id = api_key_id
        self.rate_limit = rate_limit
        self.ip_address = ip_address


async def get_user_from_token(token: str, db: AsyncSession) -> Optional[User]:
    """Get user from JWT token"""
    try:
        payload = decode_access_token(token)
        # Try "sub" first (standard), then fall back to "user_id" (backward compatibility)
        user_id = payload.get("sub") or payload.get("user_id")
        if not user_id:
            return None
            
        stmt = select(User).where(User.id == user_id, User.status == "active")
        result = await db.execute(stmt)
        return result.scalar_one_or_none()
    except AuthenticationError:
        return None


async def get_user_from_api_key(api_key_obj: ApiKey, db: AsyncSession) -> Optional[User]:
    """Get user from API key"""
    stmt = (
        select(User)
        .join(UserApiKey)
        .where(UserApiKey.api_key_id == api_key_obj.id, User.status == "active")
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def authenticate_request(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> AuthContext:
    """Unified authentication handler for dual auth system"""
    if not credentials:
        return AuthContext()
    
    token = credentials.credentials
    
    # Check for API Key first (starts with 'ik_')
    if token.startswith('ik_'):
        api_key_obj = await validate_api_key(token, db)
        if api_key_obj:
            # Get the user who owns this API key
            user = await get_user_from_api_key(api_key_obj, db)
            return AuthContext(
                user_id=str(user.id) if user else None,
                auth_method='api_key',
                api_key_id=str(api_key_obj.id),
                rate_limit=api_key_obj.rate_limit
            )
    
    # Check for JWT token
    else:
        user = await get_user_from_token(token, db)
        if user:
            return AuthContext(
                user_id=str(user.id),
                auth_method='jwt',
                rate_limit=60  # Default rate limit for authenticated users
            )
    
    # No valid authentication
    return AuthContext()


async def get_current_api_key(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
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


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Dependency to get current user from JWT token"""
    token = credentials.credentials
    
    if token.startswith('ik_'):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key authentication not supported for this endpoint",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = await get_user_from_token(token, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


async def get_current_user_optional(
    auth_context: AuthContext = Depends(authenticate_request),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """Optional user dependency - returns None if not authenticated"""
    if not auth_context.user_id:
        return None
    
    stmt = select(User).where(User.id == auth_context.user_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def require_admin_role(
    current_user: User = Depends(get_current_user),
) -> User:
    """Dependency to require admin role - raises 403 if not admin"""
    if current_user.role != "admin":
        logger.warning(
            "Admin access denied", 
            user_id=str(current_user.id), 
            role=current_user.role
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    logger.info("Admin access granted", user_id=str(current_user.id))
    return current_user


async def get_current_admin_user(
    current_user: User = Depends(require_admin_role),
) -> User:
    """Convenience dependency to get current admin user"""
    return current_user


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

    async def __call__(self, api_key: ApiKey = Depends(get_current_api_key)) -> ApiKey:
        """Check rate limit for current request"""
        from app.core.redis import get_redis

        redis_client = await get_redis()

        if not await check_rate_limit(api_key, redis_client):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded: {api_key.rate_limit} requests per minute",
                headers={"Retry-After": "60"},
            )

        return api_key


# User authentication utilities

async def authenticate_user(email: str, password: str, db: AsyncSession) -> Optional[User]:
    """Authenticate user with email/password"""
    stmt = select(User).where(User.email == email, User.status == "active")
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user or not user.password_hash:
        return None
        
    if not verify_password(password, user.password_hash):
        return None
        
    # Update last login
    update_stmt = (
        update(User)
        .where(User.id == user.id)
        .values(last_login_at=datetime.utcnow())
    )
    await db.execute(update_stmt)
    await db.commit()
    
    return user


async def create_user(
    email: str, 
    password: str, 
    full_name: Optional[str] = None,
    auth_provider: str = "email",
    auth_provider_id: Optional[str] = None,
    db: AsyncSession = None
) -> User:
    """Create a new user"""
    from app.models.database import User, AuthProvider, UserStatus
    
    # Check if user already exists
    stmt = select(User).where(User.email == email)
    result = await db.execute(stmt)
    existing_user = result.scalar_one_or_none()
    
    if existing_user:
        raise ValueError("User with this email already exists")
    
    # Convert auth_provider string to enum
    auth_provider_enum = AuthProvider.EMAIL
    if auth_provider == "google":
        auth_provider_enum = AuthProvider.GOOGLE
    elif auth_provider == "facebook":
        auth_provider_enum = AuthProvider.FACEBOOK
    elif auth_provider == "apple":
        auth_provider_enum = AuthProvider.APPLE
    
    # Create new user
    from app.core.config import get_settings
    settings = get_settings()
    
    user_data = {
        "email": email,
        "full_name": full_name,
        "auth_provider": auth_provider_enum,
        "auth_provider_id": auth_provider_id,
        "email_verified": auth_provider != "email",  # OAuth users are pre-verified
        "points_balance": settings.signup_bonus_credits if auth_provider != "email" else 0,  # Email users get points after verification
        "status": UserStatus.ACTIVE,
        "role": "user"
    }
    
    if auth_provider == "email":
        user_data["password_hash"] = get_password_hash(password)
    
    user = User(**user_data)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return user


# Create rate limit dependency instance
require_rate_limit = RateLimitDependency()
