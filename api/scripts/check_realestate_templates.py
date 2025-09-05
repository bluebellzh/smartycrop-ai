#!/usr/bin/env python3
"""
Check and display real estate templates configuration
"""

import os
import sys
import asyncio
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.core.database import AsyncSessionLocal
from app.models.database import StyleTemplate, Style, AIModel
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def check_templates():
    """Check real estate templates and their models"""
    async with AsyncSessionLocal() as db:
        try:
            # Get real estate style with templates
            result = await db.execute(
                select(Style)
                .options(selectinload(Style.templates))
                .where(Style.code == "realestate")
            )
            style = result.scalar_one_or_none()
            
            if not style:
                logger.error("Real estate style not found")
                return
            
            logger.info(f"Real Estate Style: {style.name}")
            logger.info("=" * 50)
            
            for template in style.templates:
                logger.info(f"\nTemplate: {template.name}")
                logger.info(f"  Code: {template.code}")
                logger.info(f"  Default Model: {template.default_model}")
                logger.info(f"  Has Negative Prompt: {'Yes' if template.negative_prompt else 'No'}")
                
                # Check if the model exists and supports negative prompts
                if template.default_model:
                    model_result = await db.execute(
                        select(AIModel).where(AIModel.code == template.default_model)
                    )
                    model = model_result.scalar_one_or_none()
                    if model:
                        logger.info(f"  Model Found: {model.name}")
                        logger.info(f"  Supports Negative Prompt: {model.supports_negative_prompt}")
                        logger.info(f"  Supports Real Estate: {'realestate' in (model.supports_styles or [])}")
                    else:
                        logger.warning(f"  ⚠️  Model '{template.default_model}' not found!")
            
            logger.info("\n" + "=" * 50)
            logger.info("Available models that support real estate:")
            
            # Find all models that support real estate
            models_result = await db.execute(
                select(AIModel).where(AIModel.is_active == True)
            )
            models = models_result.scalars().all()
            
            for model in models:
                if model.supports_styles and 'realestate' in model.supports_styles:
                    logger.info(f"  - {model.name} ({model.code})")
                    logger.info(f"    Supports Negative Prompt: {model.supports_negative_prompt}")
            
        except Exception as e:
            logger.error(f"Error checking templates: {e}")


async def main():
    """Main function"""
    await check_templates()


if __name__ == "__main__":
    asyncio.run(main())