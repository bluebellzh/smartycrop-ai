#!/usr/bin/env python3
"""
Update Flux Dev model to support real estate style
"""

import os
import sys
import asyncio
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.models.database import AIModel
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def update_flux_dev_model():
    """Update Flux Dev model to support real estate style"""
    async with AsyncSessionLocal() as db:
        try:
            # Find Flux Dev model
            result = await db.execute(
                select(AIModel).where(AIModel.code == "flux_dev")
            )
            flux_dev = result.scalar_one_or_none()
            
            if not flux_dev:
                logger.error("Flux Dev model not found in database")
                return False
            
            # Update the supports_styles list to include realestate
            current_styles = flux_dev.supports_styles or []
            if "realestate" not in current_styles:
                current_styles.append("realestate")
                flux_dev.supports_styles = current_styles
                
                logger.info(f"Updated Flux Dev to support styles: {current_styles}")
            else:
                logger.info("Flux Dev already supports real estate style")
            
            # Note: Flux Dev doesn't support negative prompts, so we don't set supports_negative_prompt
            # The router will handle this gracefully
            
            await db.commit()
            logger.info("Successfully updated Flux Dev model")
            return True
            
        except Exception as e:
            logger.error(f"Error updating Flux Dev model: {e}")
            await db.rollback()
            return False


async def main():
    """Main function"""
    logger.info("Starting Flux Dev model update...")
    success = await update_flux_dev_model()
    
    if success:
        logger.info("✅ Flux Dev model successfully updated to support real estate style")
    else:
        logger.error("❌ Failed to update Flux Dev model")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())