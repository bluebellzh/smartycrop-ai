#!/usr/bin/env python3
"""Test extraction endpoint directly to debug 422 error"""

import asyncio
import os
import sys

sys.path.insert(0, "/app")

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from app.models.database import (
    ExtractionJob,
    ProcessingStep as ProcessingStepEnum,
    JobStatus as JobStatusEnum,
)
from datetime import datetime
from uuid import UUID, uuid4


async def test_direct_insert():
    """Test direct database insert to find the issue"""

    # Create engine
    DATABASE_URL = os.getenv(
        "DATABASE_URL", "postgresql+asyncpg://postgres:postgres@postgres/iconextractor"
    )
    engine = create_async_engine(DATABASE_URL, echo=True)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        try:
            # Create a test job
            job = ExtractionJob(
                api_key_id=None,
                user_id=UUID(
                    "98055862-44ba-41ad-9199-f73892717edd"
                ),  # Test user ID from logs
                status=JobStatusEnum.PENDING,
                processing_step=ProcessingStepEnum.SINGLE,
                image_url=None,
                image_key="test-image.png",
                grid_rows=None,
                grid_cols=None,
                custom_grid_lines=None,
                export_formats=["png"],
                webhook_url=None,
                user_metadata={"mode": "object"},
                background_config=None,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )

            session.add(job)
            await session.commit()

            print(f"✅ Successfully created job: {job.id}")

        except Exception as e:
            print(f"❌ Error creating job: {e}")
            print(f"Error type: {type(e)}")
            import traceback

            traceback.print_exc()
            await session.rollback()
        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_direct_insert())
