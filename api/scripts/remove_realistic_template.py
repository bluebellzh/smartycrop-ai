#!/usr/bin/env python3
"""
Remove/deactivate the realistic oil painting template
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy import select, delete
from app.models.database import Style, StyleTemplate

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/smartycrop")
engine = create_async_engine(DATABASE_URL)

async def remove_realistic_template():
    """Remove the realistic template from oil-painting style"""
    
    async with AsyncSession(engine) as db:
        try:
            # Find the oil-painting style
            result = await db.execute(
                select(Style).where(Style.code == "oil-painting")
            )
            style = result.scalar_one_or_none()
            
            if not style:
                print("❌ Oil-painting style not found!")
                return
            
            # Find and delete the realistic template
            result = await db.execute(
                select(StyleTemplate)
                .where(StyleTemplate.style_id == style.id)
                .where(StyleTemplate.code == "realistic")
            )
            template = result.scalar_one_or_none()
            
            if template:
                # Delete the template
                await db.delete(template)
                print("✅ Removed realistic template from oil-painting style")
            else:
                print("ℹ️  Realistic template not found")
            
            await db.commit()
            print("✅ Successfully updated database!")
            
        except Exception as e:
            print(f"❌ Error removing template: {str(e)}")
            await db.rollback()
            raise

if __name__ == "__main__":
    asyncio.run(remove_realistic_template())