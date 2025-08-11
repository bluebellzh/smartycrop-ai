#!/usr/bin/env python
"""Initialize alembic version table if database already has schema from init-db-v2.sql"""

import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text


async def init_alembic():
    # Get database URL from environment
    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/iconextractor",
    )

    # Create engine
    engine = create_async_engine(database_url)

    async with engine.begin() as conn:
        # Check if alembic_version table exists
        result = await conn.execute(
            text(
                """
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'alembic_version'
            );
        """
            )
        )
        table_exists = result.scalar()

        if not table_exists:
            # Check if our tables exist
            result = await conn.execute(
                text(
                    """
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'extraction_jobs'
                );
            """
                )
            )
            extraction_jobs_exists = result.scalar()

            if extraction_jobs_exists:
                print("Database already has schema from init-db-v2.sql")
                print(
                    "Creating alembic_version table and marking migration as complete..."
                )

                # Create alembic version table
                await conn.execute(
                    text(
                        """
                    CREATE TABLE alembic_version (
                        version_num VARCHAR(32) NOT NULL, 
                        CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
                    );
                """
                    )
                )

                # Mark our migration as already applied
                await conn.execute(
                    text(
                        """
                    INSERT INTO alembic_version (version_num) VALUES ('001_complete_schema');
                """
                    )
                )

                print("✅ Alembic initialized successfully!")
            else:
                print("Database is empty, alembic will run migrations normally")
        else:
            print("Alembic version table already exists")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(init_alembic())
