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
    points_small_price: Decimal = Field(Decimal("3.99"), env="NEXT_PUBLIC_POINTS_PRICE_SMALL")
    points_medium_price: Decimal = Field(Decimal("17.99"), env="NEXT_PUBLIC_POINTS_PRICE_MEDIUM")
    points_large_price: Decimal = Field(Decimal("28.99"), env="NEXT_PUBLIC_POINTS_PRICE_LARGE")
    
    # Subscription plans
    monthly_points: int = Field(40, env="NEXT_PUBLIC_MONTHLY_POINTS")
    monthly_price: Decimal = Field(Decimal("9.99"), env="NEXT_PUBLIC_MONTHLY_PRICE")
    annual_price: Decimal = Field(Decimal("99.99"), env="NEXT_PUBLIC_ANNUAL_PRICE")
    
    # Free points configuration  
    free_points_signup: int = Field(5, env="FREE_POINTS_SIGNUP")
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "ignore"
    }

    def get_package_mapping(self) -> Dict[int, str]:
        """Get mapping from points amount to package type"""
        return {
            self.points_small_amount: "small",
            self.points_medium_amount: "medium",
            self.points_large_amount: "large"
        }
    
    def get_price_mapping(self) -> Dict[str, int]:
        """Get mapping from package type to price in cents"""
        return {
            "small": int(self.points_small_price * 100),
            "medium": int(self.points_medium_price * 100),
            "large": int(self.points_large_price * 100)
        }
    
    def get_points_for_package(self, package_type: str) -> int:
        """Get points amount for a package type"""
        mapping = {
            "small": self.points_small_amount,
            "medium": self.points_medium_amount,
            "large": self.points_large_amount
        }
        return mapping.get(package_type, 0)
    
    def get_price_for_package(self, package_type: str) -> Decimal:
        """Get price for a package type"""
        mapping = {
            "small": self.points_small_price,
            "medium": self.points_medium_price,
            "large": self.points_large_price
        }
        return mapping.get(package_type, Decimal("0"))


# Global instance
pricing_config = PricingConfig()
