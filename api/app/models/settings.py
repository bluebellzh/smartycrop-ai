"""
System settings models and schemas
"""
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field, EmailStr
from enum import Enum


class StorageBackend(str, Enum):
    LOCAL = "local"
    S3 = "s3"
    GCS = "gcs"


class LogLevel(str, Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class GeneralSettings(BaseModel):
    site_name: str = Field(default="SmartyCrop")
    site_description: str = Field(
        default="Professional AI-powered image processing service"
    )
    admin_email: EmailStr = Field(default="admin@smartycrop.com")
    support_email: EmailStr = Field(default="support@smartycrop.com")
    maintenance_mode: bool = Field(default=False)


class SecuritySettings(BaseModel):
    enforce_strong_passwords: bool = Field(default=True)
    session_timeout: int = Field(default=24, description="Session timeout in hours")
    max_login_attempts: int = Field(default=5)
    require_email_verification: bool = Field(default=True)
    enable_2fa: bool = Field(default=False)


class ProcessingSettings(BaseModel):
    max_concurrent_jobs: int = Field(default=10)
    job_timeout: int = Field(default=300, description="Job timeout in seconds")
    max_file_size: int = Field(default=50, description="Max file size in MB")
    allowed_formats: List[str] = Field(default=["PNG", "JPG", "JPEG", "WEBP", "SVG"])
    enable_ai_processing: bool = Field(default=True)


class StorageSettings(BaseModel):
    storage_backend: StorageBackend = Field(default=StorageBackend.LOCAL)
    max_storage_per_user: int = Field(
        default=1024, description="Max storage per user in MB"
    )
    auto_cleanup_days: int = Field(default=30)
    compression_enabled: bool = Field(default=True)


class EmailSettings(BaseModel):
    smtp_host: str = Field(default="smtp.gmail.com")
    smtp_port: int = Field(default=587)
    smtp_user: str = Field(default="")
    smtp_password: str = Field(default="", description="SMTP password (write-only)")
    smtp_secure: bool = Field(default=True)
    from_address: EmailStr = Field(default="noreply@smartycrop.com")
    from_name: str = Field(default="SmartyCrop")


class APISettings(BaseModel):
    rate_limit: int = Field(default=100, description="Rate limit per minute")
    api_keys_enabled: bool = Field(default=True)
    cors_enabled: bool = Field(default=True)
    allowed_origins: List[str] = Field(
        default=["http://localhost:3000", "https://smartycrop.com"]
    )


class MonitoringSettings(BaseModel):
    enable_logging: bool = Field(default=True)
    log_level: LogLevel = Field(default=LogLevel.INFO)
    enable_metrics: bool = Field(default=True)
    error_reporting: bool = Field(default=True)


class SystemSettings(BaseModel):
    """Complete system settings"""

    general: GeneralSettings = Field(default_factory=GeneralSettings)
    security: SecuritySettings = Field(default_factory=SecuritySettings)
    processing: ProcessingSettings = Field(default_factory=ProcessingSettings)
    storage: StorageSettings = Field(default_factory=StorageSettings)
    email: EmailSettings = Field(default_factory=EmailSettings)
    api: APISettings = Field(default_factory=APISettings)
    monitoring: MonitoringSettings = Field(default_factory=MonitoringSettings)


class SystemSettingsResponse(SystemSettings):
    """System settings response (excludes sensitive fields)"""

    class Config:
        schema_extra = {
            "example": {
                "general": {
                    "site_name": "SmartyCrop",
                    "site_description": "Professional AI-powered image processing service",
                    "admin_email": "admin@smartycrop.com",
                    "support_email": "support@smartycrop.com",
                    "maintenance_mode": False,
                },
                "security": {
                    "enforce_strong_passwords": True,
                    "session_timeout": 24,
                    "max_login_attempts": 5,
                    "require_email_verification": True,
                    "enable_2fa": False,
                },
            }
        }


class SystemSettingsUpdate(BaseModel):
    """Partial system settings update"""

    general: Optional[GeneralSettings] = None
    security: Optional[SecuritySettings] = None
    processing: Optional[ProcessingSettings] = None
    storage: Optional[StorageSettings] = None
    email: Optional[EmailSettings] = None
    api: Optional[APISettings] = None
    monitoring: Optional[MonitoringSettings] = None


class TestEmailRequest(BaseModel):
    """Request to test email configuration"""

    recipient: EmailStr = Field(..., description="Email address to send test email to")


class TestEmailResponse(BaseModel):
    """Response from test email endpoint"""

    success: bool
    message: str
    details: Optional[Dict[str, Any]] = None
