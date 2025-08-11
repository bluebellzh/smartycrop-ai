"""
Email service for sending emails with monitoring
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import make_msgid
from typing import Optional, List
import structlog
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.email_monitor import email_monitor
from app.core.dependencies import get_db

logger = structlog.get_logger()


class EmailService:
    """Service for sending emails via SMTP"""

    def __init__(
        self,
        smtp_host: str,
        smtp_port: int,
        smtp_user: str,
        smtp_password: str,
        from_email: str,
        from_name: str = "SmartyCrop",
        use_tls: bool = True,
    ):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_user = smtp_user
        self.smtp_password = smtp_password
        self.from_email = from_email
        self.from_name = from_name
        self.use_tls = use_tls

    async def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        plain_content: Optional[str] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        db: Optional[AsyncSession] = None,
    ) -> bool:
        """Send an email with monitoring"""
        message_id = None
        try:
            # Create message
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"{self.from_name} <{self.from_email}>"
            msg["To"] = to_email

            # Generate message ID for tracking
            message_id = make_msgid(
                domain=self.from_email.split("@")[1]
                if "@" in self.from_email
                else "localhost"
            )
            msg["Message-ID"] = message_id

            if cc:
                msg["Cc"] = ", ".join(cc)

            # Add plain text part
            if plain_content:
                text_part = MIMEText(plain_content, "plain")
                msg.attach(text_part)
            else:
                # Generate plain text from HTML
                import re

                plain_content = re.sub("<[^<]+?>", "", html_content)
                text_part = MIMEText(plain_content, "plain")
                msg.attach(text_part)

            # Add HTML part
            html_part = MIMEText(html_content, "html")
            msg.attach(html_part)

            # Connect to SMTP server
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)

            if self.use_tls:
                try:
                    server.starttls()
                    logger.info("STARTTLS enabled successfully")
                except Exception as e:
                    logger.warning(
                        "STARTTLS failed, continuing without TLS", error=str(e)
                    )
                    # Continue without STARTTLS for now

            # Login if credentials provided
            if self.smtp_user and self.smtp_password:
                try:
                    server.login(self.smtp_user, self.smtp_password)
                    logger.info("SMTP authentication successful")
                except Exception as e:
                    logger.warning(
                        "SMTP authentication failed, continuing without auth",
                        error=str(e),
                    )
                    # Continue without authentication for now

            # Send email
            recipients = [to_email]
            if cc:
                recipients.extend(cc)
            if bcc:
                recipients.extend(bcc)

            server.send_message(msg, self.from_email, recipients)
            server.quit()

            # Log successful send to monitor
            await email_monitor.log_email_sent(
                to=to_email, subject=subject, message_id=message_id, db=db
            )

            logger.info(
                "Email sent successfully",
                to=to_email,
                subject=subject,
                message_id=message_id,
            )
            return True

        except Exception as e:
            # Log failure to monitor
            await email_monitor.log_email_failed(
                to=to_email, subject=subject, error=str(e), db=db
            )

            logger.error(
                "Failed to send email", error=str(e), to=to_email, subject=subject
            )
            raise

    async def send_welcome_email(
        self, to_email: str, user_name: str, db: Optional[AsyncSession] = None
    ) -> bool:
        """Send welcome email to new user"""
        subject = "Welcome to SmartyCrop!"
        html_content = f"""
        <h2>Welcome to SmartyCrop, {user_name}!</h2>
        <p>Thank you for creating an account with us. We're excited to have you on board!</p>
        <p>With SmartyCrop, you can:</p>
        <ul>
            <li>Extract icons from images with AI precision</li>
            <li>Remove backgrounds from portraits and objects</li>
            <li>Apply professional backgrounds and effects</li>
            <li>Export in multiple formats</li>
        </ul>
        <p>Get started by uploading your first image!</p>
        <p>If you have any questions, feel free to contact our support team.</p>
        <br>
        <p>Best regards,<br>The SmartyCrop Team</p>
        """
        return await self.send_email(to_email, subject, html_content, db=db)

    async def send_password_reset_email(
        self, to_email: str, reset_token: str, db: Optional[AsyncSession] = None
    ) -> bool:
        """Send password reset email"""
        subject = "Reset your SmartyCrop password"
        reset_url = f"https://smartycrop.com/reset-password?token={reset_token}"
        html_content = f"""
        <h2>Password Reset Request</h2>
        <p>We received a request to reset your password for your SmartyCrop account.</p>
        <p>Click the link below to reset your password:</p>
        <p><a href="{reset_url}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">Reset Password</a></p>
        <p>Or copy and paste this link into your browser:</p>
        <p>{reset_url}</p>
        <p>This link will expire in 1 hour for security reasons.</p>
        <p>If you didn't request a password reset, please ignore this email.</p>
        <br>
        <p>Best regards,<br>The SmartyCrop Team</p>
        """
        return await self.send_email(to_email, subject, html_content, db=db)

    async def send_extraction_complete_email(
        self,
        to_email: str,
        job_id: str,
        extraction_type: str,
        result_url: str,
        db: Optional[AsyncSession] = None,
    ) -> bool:
        """Send email when extraction is complete"""
        subject = "Your SmartyCrop extraction is ready!"
        html_content = f"""
        <h2>Extraction Complete!</h2>
        <p>Your {extraction_type} extraction has been completed successfully.</p>
        <p>Job ID: <code>{job_id}</code></p>
        <p><a href="{result_url}" style="background-color: #2196F3; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">View Results</a></p>
        <p>Your results will be available for download for the next 30 days.</p>
        <br>
        <p>Thank you for using SmartyCrop!</p>
        <p>Best regards,<br>The SmartyCrop Team</p>
        """
        return await self.send_email(to_email, subject, html_content, db=db)
