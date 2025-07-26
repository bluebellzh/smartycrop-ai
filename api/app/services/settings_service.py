"""
Settings management service
"""
import json
import os
from typing import Optional, Dict, Any
from pathlib import Path
import aiofiles
import structlog
from fastapi import HTTPException, status

from app.models.settings import (
    SystemSettings, SystemSettingsUpdate, SystemSettingsResponse,
    EmailSettings, TestEmailResponse
)
from app.core.config import get_settings
from app.services.email_service import EmailService

logger = structlog.get_logger()


class SettingsService:
    """Service for managing system settings"""
    
    def __init__(self):
        app_settings = get_settings()
        self.settings_file = Path(app_settings.data_dir) / "system_settings.json"
        self.settings_file.parent.mkdir(parents=True, exist_ok=True)
        self._settings_cache: Optional[SystemSettings] = None
        
    async def get_settings(self) -> SystemSettings:
        """Get current system settings"""
        if self._settings_cache:
            return self._settings_cache
            
        if self.settings_file.exists():
            try:
                async with aiofiles.open(self.settings_file, 'r') as f:
                    data = await f.read()
                    settings_dict = json.loads(data)
                    self._settings_cache = SystemSettings(**settings_dict)
                    return self._settings_cache
            except Exception as e:
                logger.error("Failed to load settings from file", error=str(e))
                
        # Return default settings if file doesn't exist or error occurred
        self._settings_cache = SystemSettings()
        await self.save_settings(self._settings_cache)
        return self._settings_cache
        
    async def update_settings(self, update: SystemSettingsUpdate) -> SystemSettings:
        """Update system settings"""
        current_settings = await self.get_settings()
        
        # Update only provided fields
        update_dict = update.dict(exclude_unset=True)
        for category, values in update_dict.items():
            if values is not None:
                category_settings = getattr(current_settings, category)
                for key, value in values.items():
                    setattr(category_settings, key, value)
                    
        # Save updated settings
        await self.save_settings(current_settings)
        self._settings_cache = current_settings
        
        logger.info("System settings updated", categories=list(update_dict.keys()))
        return current_settings
        
    async def save_settings(self, settings: SystemSettings) -> None:
        """Save settings to file"""
        try:
            settings_dict = settings.dict()
            # Remove sensitive fields from being saved
            if 'email' in settings_dict and 'smtp_password' in settings_dict['email']:
                settings_dict['email']['smtp_password'] = ""  # Don't save passwords
                
            async with aiofiles.open(self.settings_file, 'w') as f:
                await f.write(json.dumps(settings_dict, indent=2))
        except Exception as e:
            logger.error("Failed to save settings", error=str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save settings"
            )
            
    async def get_settings_response(self) -> SystemSettingsResponse:
        """Get settings for API response (excludes sensitive fields)"""
        settings = await self.get_settings()
        response_dict = settings.dict()
        
        # Remove sensitive fields
        if 'email' in response_dict:
            response_dict['email'].pop('smtp_password', None)
            
        return SystemSettingsResponse(**response_dict)
        
    async def test_email_configuration(self, recipient: str) -> TestEmailResponse:
        """Test email configuration by sending a test email"""
        try:
            settings = await self.get_settings()
            email_settings = settings.email
            
            # Check if email is configured
            if not email_settings.smtp_host or not email_settings.smtp_user:
                return TestEmailResponse(
                    success=False,
                    message="Email configuration is incomplete",
                    details={"error": "SMTP host and user must be configured"}
                )
                
            # Initialize email service with current settings
            email_service = EmailService(
                smtp_host=email_settings.smtp_host,
                smtp_port=email_settings.smtp_port,
                smtp_user=email_settings.smtp_user,
                smtp_password=email_settings.smtp_password or os.getenv("SMTP_PASSWORD", ""),
                from_email=email_settings.from_address,
                from_name=email_settings.from_name
            )
            
            # Send test email
            subject = "SmartCrop AI - Test Email"
            body = """
            <h2>Test Email from SmartCrop AI</h2>
            <p>This is a test email to verify your email configuration is working correctly.</p>
            <p>If you received this email, your SMTP settings are properly configured!</p>
            <hr>
            <p><small>Sent from SmartCrop AI Admin Panel</small></p>
            """
            
            await email_service.send_email(
                to_email=recipient,
                subject=subject,
                html_content=body
            )
            
            return TestEmailResponse(
                success=True,
                message="Test email sent successfully",
                details={"recipient": recipient}
            )
            
        except Exception as e:
            logger.error("Failed to send test email", error=str(e), recipient=recipient)
            return TestEmailResponse(
                success=False,
                message="Failed to send test email",
                details={"error": str(e)}
            )
            
    def apply_settings_to_app(self) -> None:
        """Apply settings to the running application"""
        # This method can be used to apply settings changes that affect
        # the running application without requiring a restart
        # For example: update rate limits, enable/disable features, etc.
        pass


# Global settings service instance
settings_service = SettingsService()