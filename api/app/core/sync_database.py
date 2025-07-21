"""
Synchronous database connection for Celery workers

This module provides synchronous database access for Celery tasks,
which cannot use AsyncSession due to the greenlet/async context issue.
"""
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
import structlog

from app.core.config import get_settings
from app.models.database import Base

logger = structlog.get_logger()
settings = get_settings()

# Convert async database URL to sync URL
# Remove the +asyncpg suffix to use psycopg2 (sync driver)
sync_database_url = settings.database_url.replace("+asyncpg", "")

# Create synchronous engine for Celery workers
sync_engine = create_engine(
    sync_database_url,
    echo=settings.debug,
    pool_size=10,  # Smaller pool for worker processes
    max_overflow=20,
    pool_pre_ping=True,
    pool_recycle=3600,  # Recycle connections after 1 hour
    poolclass=QueuePool,
)

# Create session factory for synchronous operations
SyncSessionLocal = sessionmaker(
    bind=sync_engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def get_sync_db() -> Generator[Session, None, None]:
    """
    Dependency to get synchronous database session
    
    This should be used in Celery tasks instead of the async version
    """
    db = SyncSessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_sync_db():
    """Initialize synchronous database connection"""
    try:
        # Test connection and create tables if needed
        with sync_engine.begin() as conn:
            Base.metadata.create_all(bind=conn)
        logger.info("Synchronous database initialized successfully")
    except Exception as e:
        logger.error("Failed to initialize synchronous database", error=str(e))
        raise


def close_sync_db():
    """Close synchronous database connection"""
    sync_engine.dispose()
    logger.info("Synchronous database connection closed")