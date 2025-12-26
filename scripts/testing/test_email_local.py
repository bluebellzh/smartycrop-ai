#!/usr/bin/env python3
"""Test email configuration with Mailhog"""

import asyncio
import sys
sys.path.append('./api')

from app.services.email_service import EmailService
from app.core.config import get_settings

async def test_email():
    settings = get_settings()
    
    print(f"Email Configuration:")
    print(f"  SMTP Host: {settings.smtp_host}")
    print(f"  SMTP Port: {settings.smtp_port}")
    print(f"  SMTP User: {settings.smtp_user}")
    print(f"  SMTP From: {settings.smtp_from_address}")
    print(f"  Use TLS: {settings.smtp_use_tls}")
    
    # Create email service instance
    email_service = EmailService(
        smtp_host=settings.smtp_host,
        smtp_port=settings.smtp_port,
        smtp_user=settings.smtp_user,
        smtp_password=settings.smtp_password,
        from_email=settings.smtp_from_address,
        from_name=settings.smtp_from_name,
        use_tls=settings.smtp_use_tls
    )
    
    # Send test email
    try:
        print("\nSending test email...")
        result = await email_service.send_email(
            to_email="test@example.com",
            subject="Test Email from SmartyCrop",
            html_content="<h1>Test Email</h1><p>This is a test email to verify email configuration is working correctly.</p>",
            plain_content="Test Email\n\nThis is a test email to verify email configuration is working correctly."
        )
        
        if result:
            print("✅ Email sent successfully!")
            print("\n🔍 Check Mailhog UI at http://localhost:8025 to see the email")
        else:
            print("❌ Failed to send email")
            
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_email())