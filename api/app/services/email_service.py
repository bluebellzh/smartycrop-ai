"""
Email service for sending emails
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional, List
import structlog
from jinja2 import Template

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
        from_name: str = "SmartCrop AI",
        use_tls: bool = True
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
        bcc: Optional[List[str]] = None
    ) -> bool:
        """Send an email"""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            
            if cc:
                msg['Cc'] = ', '.join(cc)
                
            # Add plain text part
            if plain_content:
                text_part = MIMEText(plain_content, 'plain')
                msg.attach(text_part)
            else:
                # Generate plain text from HTML
                import re
                plain_content = re.sub('<[^<]+?>', '', html_content)
                text_part = MIMEText(plain_content, 'plain')
                msg.attach(text_part)
                
            # Add HTML part
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Connect to SMTP server
            server = smtplib.SMTP(self.smtp_host, self.smtp_port)
            
            if self.use_tls:
                server.starttls()
                
            # Login if credentials provided
            if self.smtp_user and self.smtp_password:
                server.login(self.smtp_user, self.smtp_password)
                
            # Send email
            recipients = [to_email]
            if cc:
                recipients.extend(cc)
            if bcc:
                recipients.extend(bcc)
                
            server.send_message(msg, self.from_email, recipients)
            server.quit()
            
            logger.info("Email sent successfully", to=to_email, subject=subject)
            return True
            
        except Exception as e:
            logger.error("Failed to send email", error=str(e), to=to_email, subject=subject)
            raise
            
    async def send_welcome_email(self, to_email: str, user_name: str) -> bool:
        """Send welcome email to new user"""
        subject = "Welcome to SmartCrop AI!"
        html_content = f"""
        <h2>Welcome to SmartCrop AI, {user_name}!</h2>
        <p>Thank you for creating an account with us. We're excited to have you on board!</p>
        <p>With SmartCrop AI, you can:</p>
        <ul>
            <li>Extract icons from images with AI precision</li>
            <li>Remove backgrounds from portraits and objects</li>
            <li>Apply professional backgrounds and effects</li>
            <li>Export in multiple formats</li>
        </ul>
        <p>Get started by uploading your first image!</p>
        <p>If you have any questions, feel free to contact our support team.</p>
        <br>
        <p>Best regards,<br>The SmartCrop AI Team</p>
        """
        return await self.send_email(to_email, subject, html_content)
        
    async def send_password_reset_email(self, to_email: str, reset_token: str) -> bool:
        """Send password reset email"""
        subject = "Reset your SmartCrop AI password"
        reset_url = f"https://smartcrop.ai/reset-password?token={reset_token}"
        html_content = f"""
        <h2>Password Reset Request</h2>
        <p>We received a request to reset your password for your SmartCrop AI account.</p>
        <p>Click the link below to reset your password:</p>
        <p><a href="{reset_url}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">Reset Password</a></p>
        <p>Or copy and paste this link into your browser:</p>
        <p>{reset_url}</p>
        <p>This link will expire in 1 hour for security reasons.</p>
        <p>If you didn't request a password reset, please ignore this email.</p>
        <br>
        <p>Best regards,<br>The SmartCrop AI Team</p>
        """
        return await self.send_email(to_email, subject, html_content)
        
    async def send_extraction_complete_email(
        self, 
        to_email: str, 
        job_id: str,
        extraction_type: str,
        result_url: str
    ) -> bool:
        """Send email when extraction is complete"""
        subject = "Your SmartCrop AI extraction is ready!"
        html_content = f"""
        <h2>Extraction Complete!</h2>
        <p>Your {extraction_type} extraction has been completed successfully.</p>
        <p>Job ID: <code>{job_id}</code></p>
        <p><a href="{result_url}" style="background-color: #2196F3; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">View Results</a></p>
        <p>Your results will be available for download for the next 30 days.</p>
        <br>
        <p>Thank you for using SmartCrop AI!</p>
        <p>Best regards,<br>The SmartCrop AI Team</p>
        """
        return await self.send_email(to_email, subject, html_content)