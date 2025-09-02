"""
Application configuration using Pydantic Settings
"""
from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
import os


class Settings(BaseSettings):
    """Application settings"""

    model_config = SettingsConfigDict(
        env_file=[".env", ".env.production"],
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "SmartyCrop API"
    app_version: str = "1.0.0"
    debug: bool = False
    environment: str = "development"  # development, staging, production

    # API Configuration
    api_v1_prefix: str = "/api/v1"
    allowed_hosts: List[str] = ["*"]
    cors_origins: List[str] = ["*"]

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    api_base_url: Optional[str] = None  # Base URL for generating file URLs

    # Database
    db_user: str = "postgres"
    db_password: str = "postgres"
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "iconextractor"

    @property
    def database_url(self) -> str:
        """Construct database URL from individual components or use DATABASE_URL env var"""
        # Check if DATABASE_URL is explicitly set in environment
        env_database_url = os.getenv("DATABASE_URL")
        if env_database_url:
            return env_database_url

        # Otherwise, construct from individual components
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    database_pool_size: int = 20
    database_max_overflow: int = 40

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_pool_size: int = 10
    cache_ttl: int = 3600  # Cache TTL in seconds (1 hour)

    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"
    celery_task_time_limit: int = 300  # 5 minutes
    celery_task_soft_time_limit: int = 240  # 4 minutes

    # Storage (S3-compatible)
    storage_backend: str = "local"  # s3 or local
    s3_endpoint_url: Optional[str] = None  # For S3-compatible services
    s3_access_key_id: str = ""
    s3_secret_access_key: str = ""
    s3_bucket_name: str = "icon-extractor"
    s3_region: str = "us-east-1"
    s3_presigned_url_expires: int = 3600  # 1 hour

    # Local storage (fallback)
    local_storage_path: str = "/tmp/smartycrop"
    temp_dir: str = "/tmp/smartycrop/temp"
    data_dir: str = "/tmp/smartycrop/data"

    # Security
    secret_key: str = "your-secret-key-change-this"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 120  # 2 hours for better UX
    refresh_token_expire_days: int = 30

    # OAuth Settings
    google_client_id: Optional[str] = None
    google_client_secret: Optional[str] = None
    google_redirect_uri: Optional[str] = None
    facebook_app_id: Optional[str] = None
    facebook_app_secret: Optional[str] = None
    facebook_redirect_uri: Optional[str] = None
    apple_client_id: Optional[str] = None
    apple_team_id: Optional[str] = None
    apple_key_id: Optional[str] = None
    apple_private_key_path: Optional[str] = None
    oauth_redirect_uri: Optional[str] = None
    frontend_url: str = "http://localhost:3000"

    # Rate Limiting
    rate_limit_enabled: bool = True
    rate_limit_default: int = 100  # requests per minute
    rate_limit_burst: int = 20  # burst allowance

    # Job Processing
    max_image_size_mb: int = 50

    # Runware API
    RUNWARE_API_KEY: Optional[str] = None

    # Style Generation
    STYLE_GENERATION_COST: int = 2
    STYLE_HD_DOWNLOAD_COST: int = 2
    STATIC_DIR: str = "/app/static"
    max_grid_size: int = 20
    job_retention_days: int = 7
    webhook_retry_attempts: int = 3
    webhook_retry_delay: int = 60  # seconds

    # Cleanup and Analytics
    cleanup_enabled: bool = True
    analytics_retention_days: int = 365  # Keep analytics for 1 year
    cleanup_batch_size: int = 1000  # Process this many jobs at once
    analytics_aggregation_interval: int = 3600  # 1 hour in seconds

    # User Credits Configuration
    signup_bonus_credits: int = 5  # Configurable signup bonus
    anonymous_free_limit: int = 5  # Free watermarked extractions
    watermark_enabled: bool = True
    watermark_text: str = "smartycrop.com"
    watermark_opacity: float = 0.7
    watermark_position: str = "diagonal"  # Default to diagonal

    # Enhanced Rate Limiting
    rate_limit_anonymous_calls: int = 5  # POST requests per period for anonymous users
    rate_limit_anonymous_period: int = 60  # Period in seconds
    rate_limit_authenticated_calls: int = 100  # Higher limit for authenticated
    rate_limit_authenticated_period: int = 60

    # Monitoring
    prometheus_enabled: bool = True
    log_level: str = "INFO"
    log_format: str = "json"  # json or text

    # Features
    enable_webhooks: bool = True
    enable_batch_processing: bool = True
    enable_svg_export: bool = True
    enable_sprite_sheets: bool = True
    enable_result_cache: bool = True

    # AI Models Configuration
    enable_ai_models: bool = True
    ai_models_path: str = "/tmp/smartycrop/models"
    rembg_model: str = "u2net"
    portrait_model: str = "u2netp"

    # Runware AI Configuration
    runware_api_key: Optional[str] = None
    runware_http_url: str = "https://api.runware.ai/v1"
    runware_ws_url: str = "wss://ws-api.runware.ai/v1"
    runware_model: str = "runware:110@1"  # Bria RMBG 2.0
    enable_runware_portrait: bool = True
    runware_cost_limit_per_day: float = 10.0  # Daily cost limit in USD
    
    # Runware Batch Processing Configuration
    runware_batch_size: int = 10  # Default batch size for Runware API calls
    runware_max_batch_size: int = 50  # Maximum batch size (Runware limit)
    runware_min_batch_size: int = 1  # Minimum batch size - allow single images
    runware_batch_timeout: int = 120  # Timeout for batch API calls in seconds
    runware_batch_retry_size: int = 3  # Batch size for retrying failed items
    runware_enable_batch_api: bool = True  # Enable/disable batch API optimization

    # Email Configuration
    smtp_host: str = "mail"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from_address: str = "noreply@smartycrop.com"
    smtp_from_name: str = "SmartyCrop"
    smtp_use_tls: bool = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
