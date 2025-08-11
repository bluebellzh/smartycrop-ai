#!/usr/bin/env python3
"""Check if columns exist in database"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.config import get_settings

settings = get_settings()


async def check_columns():
    engine = create_async_engine(settings.database_url)

    async with engine.connect() as conn:
        # Check if columns exist
        from sqlalchemy import text

        result = await conn.execute(
            text(
                """
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'payments' 
            AND column_name IN ('plan_id', 'subscription_id')
        """
            )
        )

        existing_columns = [row[0] for row in result]
        print(f"Existing columns in payments table: {existing_columns}")

        if "plan_id" not in existing_columns:
            print("Adding plan_id column...")
            await conn.execute(
                text("ALTER TABLE payments ADD COLUMN plan_id VARCHAR(50)")
            )
            await conn.commit()

        if "subscription_id" not in existing_columns:
            print("Adding subscription_id column...")
            await conn.execute(
                text("ALTER TABLE payments ADD COLUMN subscription_id UUID")
            )
            await conn.commit()

        print("Columns added successfully!")


if __name__ == "__main__":
    asyncio.run(check_columns())
