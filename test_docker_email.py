#!/usr/bin/env python3
"""
Test email sending from inside Docker container
"""
import asyncio
import sys
import os

# Add the API app to the path
sys.path.append('/app')

from app.services.email_service import EmailService
from app.core.config import get_settings

async def test_email():
    """Test sending email using the app's email service"""
    settings = get_settings()
    
    print("Email Configuration:")
    print(f"SMTP Host: {settings.smtp_host}")
    print(f"SMTP Port: {settings.smtp_port}")
    print(f"SMTP User: {settings.smtp_user}")
    print(f"From Email: {settings.smtp_from_address}")
    print(f"From Name: {settings.smtp_from_name}")
    print(f"Frontend URL: {settings.frontend_url}")
    
    # Get test email address
    test_email = input("\nEnter email address to send test to: ")
    if not test_email:
        print("No email provided, exiting.")
        return
    
    # Initialize email service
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
        print(f"\nSending test email to {test_email}...")
        
        html_content = """
        <h2>SmartyCrop Test Email</h2>
        <p>This is a test email sent from the SmartyCrop Docker container.</p>
        <p>If you receive this email, your email configuration is working correctly!</p>
        <p>The verification emails should now work properly.</p>
        """
        
        success = await email_service.send_email(
            to_email=test_email,
            subject="SmartyCrop Docker Email Test",
            html_content=html_content
        )
        
        if success:
            print("✅ Email sent successfully!")
        else:
            print("❌ Failed to send email")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_email())