"""
Pytest configuration and fixtures
"""
import asyncio
import os
import tempfile
from pathlib import Path
from typing import AsyncGenerator, Generator
import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

# Add the api directory to Python path
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'api'))

from app.main import app
from app.core.database import Base, get_db
from app.core.config import get_settings
from app.models.database import ApiKey
from app.core.auth import hash_api_key


# Test database URL (SQLite for testing)
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def test_db_engine():
    """Create test database engine"""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Clean up
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest_asyncio.fixture
async def test_db_session(test_db_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create test database session"""
    async_session = async_sessionmaker(
        test_db_engine, 
        class_=AsyncSession, 
        expire_on_commit=False
    )
    
    async with async_session() as session:
        yield session


@pytest.fixture
def test_settings():
    """Override settings for testing"""
    settings = get_settings()
    settings.database_url = TEST_DATABASE_URL
    settings.storage_backend = "local"
    settings.local_storage_path = tempfile.mkdtemp()
    settings.redis_url = "redis://localhost:6379/15"  # Use different Redis DB for tests
    settings.rate_limit_enabled = False  # Disable rate limiting in tests
    return settings


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create async test client"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def test_api_key(test_db_session: AsyncSession) -> ApiKey:
    """Create test API key"""
    api_key_str = "ik_test_key_12345678901234567890123456789012"
    api_key = ApiKey(
        key_hash=hash_api_key(api_key_str),
        name="Test API Key",
        is_active=True,
        rate_limit=1000
    )
    
    test_db_session.add(api_key)
    await test_db_session.commit()
    await test_db_session.refresh(api_key)
    
    # Store the actual key string for use in tests
    api_key.key_string = api_key_str
    
    return api_key


@pytest.fixture
def auth_headers(test_api_key: ApiKey):
    """Create authorization headers for testing"""
    return {"Authorization": f"Bearer {test_api_key.key_string}"}


@pytest.fixture
def temp_dir():
    """Create temporary directory for testing"""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def sample_image_path():
    """Path to sample test image"""
    # This should point to a real test image
    # For now, return the path where a test image should be placed
    test_dir = Path(__file__).parent
    return test_dir / "data" / "sample_icons.png"


@pytest.fixture
def mock_redis():
    """Mock Redis client for testing"""
    from unittest.mock import AsyncMock
    
    mock_client = AsyncMock()
    mock_client.get.return_value = None
    mock_client.set.return_value = True
    mock_client.delete.return_value = True
    mock_client.exists.return_value = False
    mock_client.incr.return_value = 1
    mock_client.expire.return_value = True
    
    return mock_client


@pytest.fixture
def mock_celery():
    """Mock Celery for testing"""
    from unittest.mock import MagicMock
    
    mock_task = MagicMock()
    mock_task.delay.return_value = MagicMock(id="test-task-id")
    
    return mock_task


# Override dependencies for testing
def override_get_db(test_db_session):
    """Override database dependency"""
    async def _override():
        yield test_db_session
    return _override


# Pytest hooks
def pytest_configure(config):
    """Configure pytest"""
    # Add custom markers
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "slow: marks tests as slow"
    )


@pytest.fixture(autouse=True)
def setup_test_environment(test_settings, test_db_session):
    """Set up test environment"""
    # Override database dependency
    app.dependency_overrides[get_db] = override_get_db(test_db_session)
    
    yield
    
    # Clean up
    app.dependency_overrides.clear()