"""Stripe configuration with security validation"""
from typing import Dict, Optional
from pydantic import Field, validator
import json
import re

from .config import Settings


class StripeConfig(Settings):
    """Stripe configuration with comprehensive security validation"""

    # Required Stripe Keys (validated on startup)
    stripe_secret_key: str = Field(..., env="STRIPE_SECRET_KEY")
    stripe_webhook_secret: str = Field(..., env="STRIPE_WEBHOOK_SECRET")

    # Stripe Product/Price IDs
    stripe_points_small_price_id: str = Field("", env="STRIPE_POINTS_SMALL_PRICE_ID")
    stripe_points_medium_price_id: str = Field("", env="STRIPE_POINTS_MEDIUM_PRICE_ID")
    stripe_points_large_price_id: str = Field("", env="STRIPE_POINTS_LARGE_PRICE_ID")
    stripe_monthly_plan_price_id: str = Field("", env="STRIPE_MONTHLY_PLAN_PRICE_ID")
    stripe_annual_plan_price_id: str = Field("", env="STRIPE_ANNUAL_PLAN_PRICE_ID")

    # Security Settings
    stripe_webhook_tolerance: int = Field(
        default=300, env="STRIPE_WEBHOOK_TOLERANCE"
    )  # 5 minutes
    stripe_api_version: str = Field(default="2023-10-16", env="STRIPE_API_VERSION")

    # Rate Limiting for Payment Endpoints
    payment_rate_limit: str = Field(default="5/minute", env="PAYMENT_RATE_LIMIT")

    # CORS allowed origins for payment endpoints
    payment_allowed_origins: str = Field(
        default="https://localhost:3000", env="PAYMENT_ALLOWED_ORIGINS"
    )

    @validator("stripe_secret_key")
    def validate_secret_key(cls, v: str) -> str:
        """Validate Stripe secret key format"""
        if not v:
            raise ValueError("Stripe secret key is required")
        if not (v.startswith("sk_test_") or v.startswith("sk_live_")):
            raise ValueError("Invalid Stripe secret key format")
        if len(v) < 32:
            raise ValueError("Stripe secret key is too short")
        return v

    @validator("stripe_webhook_secret")
    def validate_webhook_secret(cls, v: str) -> str:
        """Validate webhook secret format"""
        if not v:
            raise ValueError("Stripe webhook secret is required")
        if not v.startswith("whsec_"):
            raise ValueError("Invalid webhook secret format")
        if len(v) < 32:
            raise ValueError("Webhook secret is too short")
        return v

    @validator(
        "stripe_points_small_price_id",
        "stripe_points_medium_price_id",
        "stripe_points_large_price_id",
        "stripe_monthly_plan_price_id",
        "stripe_annual_plan_price_id",
    )
    def validate_price_ids(cls, v: str) -> str:
        """Validate Stripe price/product ID format"""
        if v and not (v.startswith("price_") or v.startswith("prod_")):
            raise ValueError("Invalid Stripe price/product ID format")
        return v

    @validator("payment_allowed_origins")
    def validate_origins(cls, v: str) -> str:
        """Validate CORS origins"""
        origins = v.split(",")
        for origin in origins:
            origin = origin.strip()
            if not re.match(r"^https?://", origin):
                raise ValueError(f"Invalid origin format: {origin}")
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production mode"""
        return self.stripe_secret_key.startswith("sk_live_")

    def get_price_id_for_package(self, package_type: str) -> str:
        """Get Stripe price ID for a package type"""
        mapping = {
            "small": self.stripe_points_small_price_id,
            "medium": self.stripe_points_medium_price_id,
            "large": self.stripe_points_large_price_id,
            "monthly_40": self.stripe_monthly_plan_price_id,
            "annual_480": self.stripe_annual_plan_price_id,
        }
        return mapping.get(package_type, "")

    @property
    def allowed_origins_list(self) -> list[str]:
        """Get list of allowed origins"""
        return [origin.strip() for origin in self.payment_allowed_origins.split(",")]

    @property
    def stripe_price_ids(self) -> Dict[str, str]:
        """Get all configured price IDs"""
        return {
            "small": self.stripe_points_small_price_id,
            "medium": self.stripe_points_medium_price_id,
            "large": self.stripe_points_large_price_id,
            "monthly": self.stripe_monthly_plan_price_id,
            "annual": self.stripe_annual_plan_price_id,
        }

    def get_price_id_for_package(self, package_type: str) -> Optional[str]:
        """Get price ID for a specific package type"""
        return self.stripe_price_ids.get(package_type)

    class Config:
        env_file = ".env"
        case_sensitive = False
