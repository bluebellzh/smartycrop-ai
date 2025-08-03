"""
Password reset service for handling password recovery
"""
import secrets
from datetime import datetime, timedelta
from typing import Optional, Tuple
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, delete
import structlog

from app.models.database import PasswordResetToken, User
from app.services.email_service import EmailService
from app.core.config import get_settings
from app.core.redis import get_redis
from app.core.auth import get_password_hash

logger = structlog.get_logger()
settings = get_settings()


class PasswordResetService:
    """Service for handling password reset tokens and recovery process"""
    
    def __init__(self, email_service: EmailService):
        self.email_service = email_service
        self.token_expiry_hours = 1  # 1 hour expiry for security
        self.resend_cooldown_seconds = 300  # 5 minutes cooldown
        self.max_requests_per_hour = 3  # Max 3 password reset requests per hour
        
    async def create_reset_token(self, user_id: UUID, db: AsyncSession) -> str:
        """Create a new password reset token for a user"""
        # Generate secure token
        token = secrets.token_urlsafe(32)
        
        # Calculate expiration (1 hour)
        expires_at = datetime.utcnow() + timedelta(hours=self.token_expiry_hours)
        
        # Create token record
        reset_token = PasswordResetToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at
        )
        
        db.add(reset_token)
        # Don't commit here - let the caller handle the transaction
        
        logger.info("Created password reset token", user_id=str(user_id), expires_at=expires_at)
        
        return token
        
    async def verify_token(self, token: str, db: AsyncSession) -> Optional[User]:
        """Verify a password reset token and return the associated user"""
        # Find the token
        stmt = select(PasswordResetToken).where(
            and_(
                PasswordResetToken.token == token,
                PasswordResetToken.used_at.is_(None),
                PasswordResetToken.expires_at > datetime.utcnow()
            )
        )
        result = await db.execute(stmt)
        reset_token = result.scalar_one_or_none()
        
        if not reset_token:
            logger.warning("Invalid or expired password reset token", token=token[:8] + "...")
            return None
            
        # Get the user
        stmt = select(User).where(User.id == reset_token.user_id)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            logger.error("User not found for password reset token", user_id=str(reset_token.user_id))
            return None
            
        return user
        
    async def reset_password(self, token: str, new_password: str, db: AsyncSession) -> Optional[User]:
        """Reset user's password using a valid token"""
        # Find the token
        stmt = select(PasswordResetToken).where(
            and_(
                PasswordResetToken.token == token,
                PasswordResetToken.used_at.is_(None),
                PasswordResetToken.expires_at > datetime.utcnow()
            )
        )
        result = await db.execute(stmt)
        reset_token = result.scalar_one_or_none()
        
        if not reset_token:
            logger.warning("Invalid or expired password reset token", token=token[:8] + "...")
            return None
            
        # Get the user
        stmt = select(User).where(User.id == reset_token.user_id)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            logger.error("User not found for password reset token", user_id=str(reset_token.user_id))
            return None
            
        # Update password
        user.password_hash = get_password_hash(new_password)
        
        # Mark token as used
        reset_token.used_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(user)
        
        logger.info("Password reset successfully", user_id=str(user.id), email=user.email)
        
        return user
        
    async def send_reset_email(self, user: User, db: AsyncSession) -> bool:
        """Send password reset email to user"""
        # Create reset token
        token = await self.create_reset_token(user.id, db)
        
        # Commit to save the token
        await db.commit()
        
        # Build reset URL
        frontend_url = settings.frontend_url.rstrip('/')
        reset_url = f"{frontend_url}/reset-password?token={token}"
        
        # Send email
        subject = "Reset your SmartyCrop password"
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #1a202c; background-color: #f7fafc; margin: 0; padding: 0; }}
                .email-wrapper {{ background-color: #f7fafc; padding: 40px 20px; }}
                .email-container {{ max-width: 600px; margin: 0 auto; background-color: white; border-radius: 16px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07); overflow: hidden; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px 30px; text-align: center; }}
                .logo {{ font-size: 32px; font-weight: bold; color: white; text-decoration: none; display: inline-block; }}
                .content {{ padding: 40px 30px; }}
                .button {{ 
                    display: inline-block; 
                    padding: 14px 32px; 
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white; 
                    text-decoration: none; 
                    border-radius: 8px;
                    font-weight: 600;
                    font-size: 16px;
                    margin: 24px 0;
                    box-shadow: 0 4px 6px rgba(102, 126, 234, 0.3);
                }}
                .button:hover {{ 
                    background: linear-gradient(135deg, #5a67d8 0%, #6b46c1 100%);
                    box-shadow: 0 6px 8px rgba(102, 126, 234, 0.4);
                }}
                .warning-box {{
                    background-color: #fef3c7;
                    border: 1px solid #f59e0b;
                    border-radius: 8px;
                    padding: 16px;
                    margin: 20px 0;
                }}
                .warning-text {{ color: #92400e; font-size: 14px; margin: 0; }}
                .footer {{ 
                    padding: 30px;
                    background-color: #f9fafb;
                    text-align: center;
                    font-size: 14px;
                    color: #718096;
                    border-top: 1px solid #e2e8f0;
                }}
                .link-text {{ 
                    word-break: break-all; 
                    color: #667eea; 
                    font-size: 14px;
                    background-color: #f7fafc;
                    padding: 12px;
                    border-radius: 6px;
                    font-family: monospace;
                }}
                h2 {{ color: #2d3748; margin-bottom: 8px; }}
                p {{ color: #4a5568; margin: 16px 0; }}
                .social-links {{ margin-top: 20px; }}
                .social-links a {{ text-decoration: none; margin: 0 10px; }}
            </style>
        </head>
        <body>
            <div class="email-wrapper">
                <div class="email-container">
                    <div class="header">
                        <a href="{frontend_url}" class="logo">SmartyCrop</a>
                    </div>
                    <div class="content">
                        <h2>Password Reset Request</h2>
                        
                        <p>Hi{f" {user.full_name}" if user.full_name else ""},</p>
                        
                        <p>We received a request to reset the password for your SmartyCrop account. If you made this request, click the button below to set a new password:</p>
                        
                        <div style="text-align: center;">
                            <a href="{reset_url}" class="button">Reset Password</a>
                        </div>
                        
                        <p>Or copy and paste this link into your browser:</p>
                        <div class="link-text">{reset_url}</div>
                        
                        <div class="warning-box">
                            <p class="warning-text">⚠️ <strong>This link expires in 1 hour</strong> for security reasons.</p>
                        </div>
                        
                        <p>If you didn't request a password reset, you can safely ignore this email. Your password won't be changed.</p>
                        
                        <p>For security tips on creating a strong password, visit our <a href="{frontend_url}/security" style="color: #667eea;">security guide</a>.</p>
                    </div>
                    <div class="footer">
                        <p>© 2024 SmartyCrop. All rights reserved.</p>
                        <p>Professional AI-powered image processing</p>
                        <div class="social-links">
                            <a href="#" style="color: #718096;">Twitter</a>
                            <a href="#" style="color: #718096;">LinkedIn</a>
                            <a href="#" style="color: #718096;">Support</a>
                        </div>
                        <p style="margin-top: 20px; font-size: 12px;">
                            This is an automated email. Please do not reply to this message.
                        </p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
        
        try:
            success = await self.email_service.send_email(
                to_email=user.email,
                subject=subject,
                html_content=html_content,
                db=db
            )
            
            if success:
                logger.info("Password reset email sent", user_id=str(user.id), email=user.email)
            else:
                logger.error("Failed to send password reset email", user_id=str(user.id), email=user.email)
                
            return success
            
        except Exception as e:
            logger.error("Error sending password reset email", 
                        user_id=str(user.id), 
                        email=user.email, 
                        error=str(e))
            return False
            
    async def can_request_reset(self, email: str) -> Tuple[bool, Optional[datetime]]:
        """Check if user can request password reset (rate limiting)"""
        redis = await get_redis()
        
        # Check cooldown
        cooldown_key = f"password_reset_cooldown:{email}"
        cooldown_ttl = await redis.ttl(cooldown_key)
        
        if cooldown_ttl > 0:
            next_allowed = datetime.utcnow() + timedelta(seconds=cooldown_ttl)
            return False, next_allowed
            
        # Check hourly limit
        hourly_key = f"password_reset_hourly:{email}"
        hourly_count = await redis.get(hourly_key)
        
        if hourly_count and int(hourly_count) >= self.max_requests_per_hour:
            # Get TTL for hourly limit
            hourly_ttl = await redis.ttl(hourly_key)
            next_allowed = datetime.utcnow() + timedelta(seconds=hourly_ttl)
            return False, next_allowed
            
        return True, None
        
    async def record_reset_attempt(self, email: str) -> None:
        """Record a password reset attempt for rate limiting"""
        redis = await get_redis()
        
        # Set cooldown
        cooldown_key = f"password_reset_cooldown:{email}"
        await redis.setex(cooldown_key, self.resend_cooldown_seconds, "1")
        
        # Increment hourly counter
        hourly_key = f"password_reset_hourly:{email}"
        await redis.incr(hourly_key)
        await redis.expire(hourly_key, 3600)  # 1 hour
        
    async def cleanup_expired_tokens(self, db: AsyncSession) -> int:
        """Clean up expired password reset tokens"""
        stmt = delete(PasswordResetToken).where(
            PasswordResetToken.expires_at < datetime.utcnow()
        )
        result = await db.execute(stmt)
        await db.commit()
        
        deleted_count = result.rowcount
        if deleted_count > 0:
            logger.info("Cleaned up expired password reset tokens", count=deleted_count)
            
        return deleted_count