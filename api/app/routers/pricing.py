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
                "popular": False,
            },
            {
                "id": "medium",
                "points": pricing_config.points_medium_amount,
                "price": float(pricing_config.points_medium_price),
                "currency": "USD",
                "popular": True,
            },
            {
                "id": "large",
                "points": pricing_config.points_large_amount,
                "price": float(pricing_config.points_large_price),
                "currency": "USD",
                "popular": False,
            },
        ]
    }


@router.get("/config")
async def get_pricing_config() -> Dict[str, Any]:
    """Get all pricing configuration"""

    # Calculate annual savings
    monthly_total = float(pricing_config.monthly_price) * 12
    annual_savings = round(
        ((monthly_total - float(pricing_config.annual_price)) / monthly_total) * 100
    )

    return {
        "points_packages": {
            "small": {
                "points": pricing_config.points_small_amount,
                "price": float(pricing_config.points_small_price),
            },
            "medium": {
                "points": pricing_config.points_medium_amount,
                "price": float(pricing_config.points_medium_price),
            },
            "large": {
                "points": pricing_config.points_large_amount,
                "price": float(pricing_config.points_large_price),
            },
        },
        "subscription_plans": [
            {
                "id": f"monthly_{pricing_config.monthly_points}",
                "name": "Pro Monthly",
                "price": float(pricing_config.monthly_price),
                "points": pricing_config.monthly_points,
                "interval": "month",
                "period": "per month",
                "popular": True,
                "features": [
                    f"{pricing_config.monthly_points} points per month",
                    "Premium extraction quality",
                    "Priority processing",
                ],
            },
            {
                "id": f"annual_{pricing_config.monthly_points * 12}",
                "name": "Pro Annual",
                "price": float(pricing_config.annual_price),
                "points": pricing_config.monthly_points * 12,
                "interval": "year",
                "period": "per year",
                "popular": False,
                "savings": f"Save {annual_savings}%",
                "features": [
                    f"{pricing_config.monthly_points * 12} points per year",
                    "Premium extraction quality",
                    "Priority processing",
                    "Exclusive features",
                ],
            },
        ],
        "currency": "USD",
        "free_points_signup": pricing_config.free_points_signup,
        "how_points_work": [
            f"{pricing_config.extraction_cost_points} point = 1 watermark-free extraction",
            f"{pricing_config.style_generation_cost_points} points = 1 AI style transformation",
            "Points never expire",
            f"Get {pricing_config.free_points_signup} free points when you sign up",
            "Anonymous users get watermarked results for free",
        ],
        "extraction_costs": {
            "standard_extraction": pricing_config.extraction_cost_points,
            "style_generation": pricing_config.style_generation_cost_points,
            "style_hd_download": pricing_config.style_hd_download_cost_points,
            "batch_background_removal": pricing_config.batch_background_removal_cost,
        },
        "style_costs": {
            "one-line": pricing_config.style_one_line_cost,
            "watercolor": pricing_config.style_watercolor_cost,
            "oil-painting": pricing_config.style_oil_painting_cost,
            "realestate": pricing_config.realestate_enhancement_cost,
        },
    }
