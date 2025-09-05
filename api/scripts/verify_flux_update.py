#!/usr/bin/env python3
"""
Verify Flux Dev model update
"""

import os
import sys
import asyncio
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.models.database import AIModel
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def verify():
    """Verify Flux Dev model update"""
    async with AsyncSessionLocal() as db:
        try:
            result = await db.execute(
                select(AIModel).where(AIModel.code == "flux_dev")
            )
            model = result.scalar_one_or_none()
            
            if model:
                logger.info(f"Flux Dev model found:")
                logger.info(f"  Name: {model.name}")
                logger.info(f"  Model ID: {model.model_id}")
                logger.info(f"  Supports styles: {model.supports_styles}")
                logger.info(f"  Has 'realestate' in styles: {'realestate' in (model.supports_styles or [])}")
                logger.info(f"  Supports negative prompt: {model.supports_negative_prompt}")
                
                # If not updated, force update again
                if model.supports_styles and 'realestate' not in model.supports_styles:
                    logger.info("\nUpdating Flux Dev to support real estate...")
                    model.supports_styles.append('realestate')
                    await db.commit()
                    logger.info("✅ Updated successfully")
            else:
                logger.error("Flux Dev model not found")
                
        except Exception as e:
            logger.error(f"Error: {e}")
            await db.rollback()


if __name__ == "__main__":
    asyncio.run(verify())