"""
Pricing configuration endpoints
"""
from fastapi import APIRouter
from typing import Dict, Any
from decimal import Decimal

from app.core.pricing_config import pricing_config

router = APIRouter(prefix="/pricing", tags=["pricing"])


@router.get("/points-packages")
async def get_points_packages() -> Dict[str, Any]:
    """Get points packages and pricing configuration"""
    return {
        "packages": [
            {
                "id": "small",
                "points": pricing_config.points_small_amount,
                "price": float(pricing_config.points_small_price),
                "currency": "USD",
                "popular": False
            },
            {
                "id": "medium", 
                "points": pricing_config.points_medium_amount,
                "price": float(pricing_config.points_medium_price),
                "currency": "USD",
                "popular": True
            },
            {
                "id": "large",
                "points": pricing_config.points_large_amount,
                "price": float(pricing_config.points_large_price),
                "currency": "USD",
                "popular": False
            }
        ]
    }


@router.get("/config")
async def get_pricing_config() -> Dict[str, Any]:  
    """Get all pricing configuration"""
    return {
        "points_packages": {
            "small": {
                "points": pricing_config.points_small_amount,
                "price": float(pricing_config.points_small_price)
            },
            "medium": {
                "points": pricing_config.points_medium_amount,
                "price": float(pricing_config.points_medium_price)
            },
            "large": {
                "points": pricing_config.points_large_amount,
                "price": float(pricing_config.points_large_price)
            }
        },
        "currency": "USD"
    }