"""Pricing configuration for the application"""

from pydantic import Field
from pydantic_settings import BaseSettings
from typing import Dict
from decimal import Decimal


class PricingConfig(BaseSettings):
    """Pricing configuration from environment variables"""

    # Points packages
    points_small_amount: int = Field(10, env="NEXT_PUBLIC_POINTS_PACKAGE_SMALL")
    points_medium_amount: int = Field(50, env="NEXT_PUBLIC_POINTS_PACKAGE_MEDIUM")
    points_large_amount: int = Field(100, env="NEXT_PUBLIC_POINTS_PACKAGE_LARGE")

    # Prices in USD
    points_small_price: Decimal = Field(
        Decimal("3.99"), env="NEXT_PUBLIC_POINTS_PRICE_SMALL"
    )
    points_medium_price: Decimal = Field(
        Decimal("17.99"), env="NEXT_PUBLIC_POINTS_PRICE_MEDIUM"
    )
    points_large_price: Decimal = Field(
        Decimal("28.99"), env="NEXT_PUBLIC_POINTS_PRICE_LARGE"
    )

    # Subscription plans
    monthly_points: int = Field(40, env="NEXT_PUBLIC_MONTHLY_POINTS")
    monthly_price: Decimal = Field(Decimal("9.99"), env="NEXT_PUBLIC_MONTHLY_PRICE")
    annual_price: Decimal = Field(Decimal("99.99"), env="NEXT_PUBLIC_ANNUAL_PRICE")

    # Free points configuration
    free_points_signup: int = Field(5, env="FREE_POINTS_SIGNUP")

    # Extraction and style generation costs (in points)
    extraction_cost_points: int = Field(1, env="EXTRACTION_COST_POINTS")
    style_generation_cost_points: int = Field(2, env="STYLE_GENERATION_COST_POINTS")
    style_hd_download_cost_points: int = Field(2, env="STYLE_HD_DOWNLOAD_COST_POINTS")

    # Individual style costs (configurable per style type)
    style_one_line_cost: int = Field(2, env="STYLE_ONE_LINE_COST_POINTS")
    style_watercolor_cost: int = Field(2, env="STYLE_WATERCOLOR_COST_POINTS")
    style_oil_painting_cost: int = Field(2, env="STYLE_OIL_PAINTING_COST_POINTS")
    
    # Real estate enhancement cost
    realestate_enhancement_cost: int = Field(2, env="REALESTATE_ENHANCEMENT_COST_POINTS")
    
    # Batch processing costs
    batch_background_removal_cost: int = Field(1, env="BATCH_BACKGROUND_REMOVAL_COST_POINTS")

    model_config = {"env_file": ".env", "case_sensitive": False, "extra": "ignore"}

    def get_package_mapping(self) -> Dict[int, str]:
        """Get mapping from points amount to package type"""
        return {
            self.points_small_amount: "small",
            self.points_medium_amount: "medium",
            self.points_large_amount: "large",
        }

    def get_price_mapping(self) -> Dict[str, int]:
        """Get mapping from package type to price in cents"""
        return {
            "small": int(self.points_small_price * 100),
            "medium": int(self.points_medium_price * 100),
            "large": int(self.points_large_price * 100),
            f"monthly_{self.monthly_points}": int(self.monthly_price * 100),
            f"annual_{self.monthly_points * 12}": int(self.annual_price * 100),
        }

    def get_points_for_package(self, package_type: str) -> int:
        """Get points amount for a package type"""
        mapping = {
            "small": self.points_small_amount,
            "medium": self.points_medium_amount,
            "large": self.points_large_amount,
            f"monthly_{self.monthly_points}": self.monthly_points,
            f"annual_{self.monthly_points * 12}": self.monthly_points * 12,
        }
        return mapping.get(package_type, 0)

    def get_price_for_package(self, package_type: str) -> Decimal:
        """Get price for a package type"""
        mapping = {
            "small": self.points_small_price,
            "medium": self.points_medium_price,
            "large": self.points_large_price,
            f"monthly_{self.monthly_points}": self.monthly_price,
            f"annual_{self.monthly_points * 12}": self.annual_price,
        }
        return mapping.get(package_type, Decimal("0"))

    def get_style_cost(self, style_type: str) -> int:
        """Get points cost for a specific style type"""
        style_costs = {
            "one-line": self.style_one_line_cost,
            "watercolor": self.style_watercolor_cost,
            "oil-painting": self.style_oil_painting_cost,
            "realestate": self.realestate_enhancement_cost,
        }
        return style_costs.get(style_type, self.style_generation_cost_points)

    def get_extraction_cost(self, extraction_type: str) -> int:
        """Get points cost for extraction or style generation"""
        if extraction_type in ["icon", "portrait", "object"]:
            return self.extraction_cost_points
        elif extraction_type in ["one-line", "watercolor", "oil-painting", "realestate"]:
            return self.get_style_cost(extraction_type)
        else:
            return self.extraction_cost_points  # Default to standard extraction cost
    
    def get_points_for_operation(self, operation: str) -> int:
        """Get points cost for an operation (alias for compatibility)"""
        if operation == "extraction":
            return self.extraction_cost_points
        elif operation == "style_generation":
            return self.style_generation_cost_points
        elif operation == "hd_download":
            return self.style_hd_download_cost_points
        else:
            # Try to match style types
            return self.get_extraction_cost(operation)


# Global instance
pricing_config = PricingConfig()
