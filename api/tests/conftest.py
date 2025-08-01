"""
Pytest configuration and fixtures for E2E tests
"""
import pytest
import pytest_asyncio
import asyncio
from typing import AsyncGenerator, Generator
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool
from httpx import AsyncClient
from redis import asyncio as aioredis

from app.main import app
from app.models.database import Base
from app.core.dependencies import get_db
from app.core.config import get_settings
from app.core.redis import init_redis, close_redis

# Override settings for testing
os.environ["TESTING"] = "true"
os.environ["DATABASE_URL"] = "postgresql+asyncpg://postgres:postgres@localhost/smartycrop_test"
os.environ["REDIS_URL"] = "redis://localhost:6379/15"  # Use different Redis DB for tests

settings = get_settings()


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    """Create test database engine"""
    engine = create_async_engine(
        settings.database_url,
        poolclass=NullPool,  # Disable connection pooling for tests
        echo=False
    )
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Drop all tables after tests
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest_asyncio.fixture
async def test_db(test_engine) -> AsyncGenerator:
    """Create test database session"""
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    
    async def get_test_db():
        async with async_session() as session:
            yield session
    
    yield get_test_db


@pytest_asyncio.fixture
async def async_client(test_db) -> AsyncGenerator:
    """Create async HTTP client for testing"""
    # Override database dependency
    app.dependency_overrides[get_db] = test_db
    
    # Initialize Redis for testing
    await init_redis()
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    
    # Cleanup
    await close_redis()
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def redis_client() -> AsyncGenerator:
    """Create Redis client for testing"""
    client = await aioredis.from_url(
        settings.redis_url,
        decode_responses=True
    )
    
    # Clear test Redis DB
    await client.flushdb()
    
    yield client
    
    # Cleanup
    await client.flushdb()
    await client.close()


@pytest_asyncio.fixture
async def authenticated_client(async_client: AsyncClient, test_db) -> AsyncGenerator:
    """Create authenticated client with verified user"""
    # Register and verify a test user
    register_data = {
        "email": "auth_test@example.com",
        "password": "TestPassword123!",
        "full_name": "Auth Test User"
    }
    
    # Mock email sending
    from unittest.mock import patch, AsyncMock
    with patch('app.services.email_service.EmailService.send_email', new_callable=AsyncMock) as mock_send:
        mock_send.return_value = True
        
        response = await async_client.post("/api/v1/auth/register", json=register_data)
        assert response.status_code == 200
        data = response.json()
        
    # Get verification token
    from sqlalchemy import select
    from app.models.database import User, EmailVerificationToken
    
    async with test_db() as db:
        stmt = select(User).where(User.email == register_data["email"])
        result = await db.execute(stmt)
        user = result.scalar_one()
        
        stmt = select(EmailVerificationToken).where(
            EmailVerificationToken.user_id == user.id
        )
        result = await db.execute(stmt)
        token = result.scalar_one()
        verification_token = token.token
    
    # Verify email
    response = await async_client.post(f"/api/v1/auth/verify-email/{verification_token}")
    assert response.status_code == 200
    data = response.json()
    
    # Set authorization header
    async_client.headers["Authorization"] = f"Bearer {data['access_token']}"
    
    yield async_client
    
    # Cleanup
    del async_client.headers["Authorization"]


# Fixtures for common test data
@pytest.fixture
def test_user_data():
    """Common test user data"""
    return {
        "email": "test_user@example.com",
        "password": "TestPassword123!",
        "full_name": "Test User"
    }


@pytest.fixture
def invalid_emails():
    """List of invalid email formats for testing"""
    return [
        "notanemail",
        "@example.com",
        "test@",
        "test..user@example.com",
        "test user@example.com",
        "test@example",
    ]


@pytest.fixture
def weak_passwords():
    """List of weak passwords for testing"""
    return [
        "short",  # Too short
        "alllowercase",  # No uppercase
        "ALLUPPERCASE",  # No lowercase
        "NoNumbers!",  # No numbers
        "N0Symb0ls",  # No special characters
        "12345678",  # Common password
    ]


# Utility functions for tests
async def create_test_user(db: AsyncSession, email: str, verified: bool = False):
    """Create a test user in the database"""
    from app.core.auth import create_user
    from app.models.database import User
    from sqlalchemy import update
    
    user = await create_user(
        email=email,
        password="TestPassword123!",
        full_name="Test User",
        auth_provider="email",
        db=db
    )
    
    if verified:
        stmt = update(User).where(User.id == user.id).values(
            email_verified=True,
            points_balance=10
        )
        await db.execute(stmt)
        await db.commit()
        await db.refresh(user)
    
    return user


async def get_verification_token(db: AsyncSession, user_id: str) -> str:
    """Get verification token for a user"""
    from sqlalchemy import select
    from app.models.database import EmailVerificationToken
    
    stmt = select(EmailVerificationToken).where(
        EmailVerificationToken.user_id == user_id
    )
    result = await db.execute(stmt)
    token = result.scalar_one_or_none()
    
    return token.token if token else None