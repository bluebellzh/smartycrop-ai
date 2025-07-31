"""
Email verification service for user registration
"""
import secrets
from datetime import datetime, timedelta
from typing import Optional, Tuple
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, delete
import structlog

from app.models.database import EmailVerificationToken, User, PointsTransaction
from app.services.email_service import EmailService
from app.core.config import get_settings
from app.core.redis import get_redis

logger = structlog.get_logger()
settings = get_settings()


class EmailVerificationService:
    """Service for handling email verification tokens and verification process"""
    
    def __init__(self, email_service: EmailService):
        self.email_service = email_service
        self.token_expiry_hours = 24
        self.resend_cooldown_seconds = 60
        self.max_resend_per_hour = 5
        
    async def create_verification_token(self, user_id: UUID, db: AsyncSession) -> str:
        """Create a new verification token for a user"""
        # Generate secure token
        token = secrets.token_urlsafe(32)
        
        # Calculate expiration
        expires_at = datetime.utcnow() + timedelta(hours=self.token_expiry_hours)
        
        # Create token record
        verification_token = EmailVerificationToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at
        )
        
        db.add(verification_token)
        # Don't commit here - let the caller handle the transaction
        
        logger.info("Created verification token", user_id=str(user_id), expires_at=expires_at)
        
        return token
        
    async def verify_token(self, token: str, db: AsyncSession) -> Optional[User]:
        """Verify a token and activate the user account"""
        # Find the token
        stmt = select(EmailVerificationToken).where(
            and_(
                EmailVerificationToken.token == token,
                EmailVerificationToken.used_at.is_(None),
                EmailVerificationToken.expires_at > datetime.utcnow()
            )
        )
        result = await db.execute(stmt)
        verification_token = result.scalar_one_or_none()
        
        if not verification_token:
            logger.warning("Invalid or expired verification token", token=token[:8] + "...")
            return None
            
        # Get the user
        stmt = select(User).where(User.id == verification_token.user_id)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            logger.error("User not found for verification token", user_id=str(verification_token.user_id))
            return None
            
        # Check if already verified
        if user.email_verified:
            logger.info("User already verified", user_id=str(user.id))
            return user
            
        # Mark user as verified
        user.email_verified = True
        
        # Award signup bonus points
        user.points_balance += settings.signup_bonus_credits
        
        # Create points transaction
        points_transaction = PointsTransaction(
            user_id=user.id,
            type="bonus",
            amount=settings.signup_bonus_credits,
            balance_after=user.points_balance,
            description="Welcome bonus - Email verified",
            reference_type="email_verification",
            reference_id=verification_token.id
        )
        db.add(points_transaction)
        
        # Mark token as used
        verification_token.used_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(user)
        
        logger.info("Email verified successfully", 
                   user_id=str(user.id), 
                   email=user.email,
                   points_awarded=settings.signup_bonus_credits)
        
        return user
        
    async def send_verification_email(self, user: User, db: AsyncSession) -> bool:
        """Send verification email to user"""
        # Create verification token
        token = await self.create_verification_token(user.id, db)
        
        # Build verification URL
        frontend_url = settings.frontend_url.rstrip('/')
        verification_url = f"{frontend_url}/verify-email?token={token}"
        
        # Send email
        subject = "Verify your SmartyCrop account"
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .logo {{ font-size: 28px; font-weight: bold; color: #2563eb; }}
                .content {{ background-color: #f9fafb; padding: 30px; border-radius: 8px; }}
                .button {{ 
                    display: inline-block; 
                    padding: 12px 30px; 
                    background-color: #2563eb; 
                    color: white; 
                    text-decoration: none; 
                    border-radius: 6px;
                    font-weight: bold;
                    margin: 20px 0;
                }}
                .button:hover {{ background-color: #1d4ed8; }}
                .footer {{ margin-top: 30px; font-size: 12px; color: #666; text-align: center; }}
                .link-text {{ word-break: break-all; color: #2563eb; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <div class="logo">SmartyCrop</div>
                </div>
                <div class="content">
                    <h2>Welcome to SmartyCrop{f", {user.full_name}" if user.full_name else ""}!</h2>
                    
                    <p>Thank you for creating an account. To get started and receive your <strong>10 free credits</strong>, please verify your email address by clicking the button below:</p>
                    
                    <div style="text-align: center;">
                        <a href="{verification_url}" class="button">Verify Email Address</a>
                    </div>
                    
                    <p>Or copy and paste this link into your browser:</p>
                    <p class="link-text">{verification_url}</p>
                    
                    <p><strong>This link will expire in 24 hours.</strong></p>
                    
                    <p>After verification, you'll receive 10 free credits to start creating with SmartyCrop!</p>
                    
                    <p>If you didn't create an account with SmartyCrop, please ignore this email.</p>
                </div>
                <div class="footer">
                    <p>© 2024 SmartyCrop. All rights reserved.</p>
                    <p>This is an automated email, please do not reply.</p>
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
                logger.info("Verification email sent", user_id=str(user.id), email=user.email)
            else:
                logger.error("Failed to send verification email", user_id=str(user.id), email=user.email)
                
            return success
            
        except Exception as e:
            logger.error("Error sending verification email", 
                        user_id=str(user.id), 
                        email=user.email, 
                        error=str(e))
            return False
            
    async def can_resend_email(self, email: str, db: AsyncSession) -> Tuple[bool, Optional[datetime]]:
        """Check if user can resend verification email"""
        redis = await get_redis()
        
        # Check cooldown
        cooldown_key = f"email_verify_resend:{email}"
        cooldown_ttl = await redis.ttl(cooldown_key)
        
        if cooldown_ttl > 0:
            next_allowed = datetime.utcnow() + timedelta(seconds=cooldown_ttl)
            return False, next_allowed
            
        # Check hourly limit
        hourly_key = f"email_verify_resend_hourly:{email}"
        hourly_count = await redis.get(hourly_key)
        
        if hourly_count and int(hourly_count) >= self.max_resend_per_hour:
            # Get TTL for hourly limit
            hourly_ttl = await redis.ttl(hourly_key)
            next_allowed = datetime.utcnow() + timedelta(seconds=hourly_ttl)
            return False, next_allowed
            
        return True, None
        
    async def record_resend_attempt(self, email: str) -> None:
        """Record a resend attempt for rate limiting"""
        redis = await get_redis()
        
        # Set cooldown
        cooldown_key = f"email_verify_resend:{email}"
        await redis.setex(cooldown_key, self.resend_cooldown_seconds, "1")
        
        # Increment hourly counter
        hourly_key = f"email_verify_resend_hourly:{email}"
        await redis.incr(hourly_key)
        await redis.expire(hourly_key, 3600)  # 1 hour
        
    async def cleanup_expired_tokens(self, db: AsyncSession) -> int:
        """Clean up expired verification tokens"""
        stmt = delete(EmailVerificationToken).where(
            EmailVerificationToken.expires_at < datetime.utcnow()
        )
        result = await db.execute(stmt)
        await db.commit()
        
        deleted_count = result.rowcount
        if deleted_count > 0:
            logger.info("Cleaned up expired verification tokens", count=deleted_count)
            
        return deleted_count