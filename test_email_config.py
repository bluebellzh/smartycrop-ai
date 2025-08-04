#!/usr/bin/env python3
"""
Test email configuration and SMTP connection
"""
import os
import sys
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_smtp_connection():
    """Test SMTP connection and configuration"""
    smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', '587'))
    smtp_user = os.getenv('SMTP_USER')
    smtp_password = os.getenv('SMTP_PASSWORD')
    from_email = os.getenv('FROM_EMAIL', smtp_user)
    from_name = os.getenv('FROM_NAME', 'SmartyCrop')
    
    print("Testing email configuration...")
    print(f"SMTP Host: {smtp_host}")
    print(f"SMTP Port: {smtp_port}")
    print(f"SMTP User: {smtp_user}")
    print(f"From Email: {from_email}")
    print(f"From Name: {from_name}")
    print(f"Password configured: {'Yes' if smtp_password else 'No'}")
    
    if not smtp_user or not smtp_password:
        print("\n❌ ERROR: SMTP credentials not configured!")
        print("Please set SMTP_USER and SMTP_PASSWORD in your .env file")
        return False
    
    try:
        print("\nConnecting to SMTP server...")
        server = smtplib.SMTP(smtp_host, smtp_port)
        server.set_debuglevel(1)  # Enable debug output
        
        print("Starting TLS...")
        server.starttls()
        
        print("Logging in...")
        server.login(smtp_user, smtp_password)
        
        print("✅ SMTP connection successful!")
        
        # Send a test email
        test_email = input("\nEnter email address to send test email (or press Enter to skip): ")
        if test_email:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = "SmartyCrop Email Test"
            msg['From'] = f"{from_name} <{from_email}>"
            msg['To'] = test_email
            
            html_content = """
            <h2>SmartyCrop Email Test</h2>
            <p>This is a test email from SmartyCrop to verify email configuration.</p>
            <p>If you received this email, your SMTP settings are working correctly!</p>
            """
            
            msg.attach(MIMEText(html_content, 'html'))
            
            print(f"\nSending test email to {test_email}...")
            server.send_message(msg)
            print("✅ Test email sent successfully!")
        
        server.quit()
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"\n❌ Authentication failed: {e}")
        print("Please check your SMTP credentials")
        return False
    except Exception as e:
        print(f"\n❌ Connection failed: {e}")
        return False

def check_env_file():
    """Check if .env file exists and has email configuration"""
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("Please copy .env.example to .env and configure it")
        return False
    
    with open('.env', 'r') as f:
        content = f.read()
        
    required_vars = ['SMTP_HOST', 'SMTP_PORT', 'SMTP_USER', 'SMTP_PASSWORD']
    missing = []
    
    for var in required_vars:
        if var not in content:
            missing.append(var)
    
    if missing:
        print(f"❌ Missing required email variables in .env: {', '.join(missing)}")
        return False
    
    return True

if __name__ == "__main__":
    print("SmartyCrop Email Configuration Test")
    print("=" * 40)
    
    if not check_env_file():
        sys.exit(1)
    
    if test_smtp_connection():
        print("\n✅ Email configuration is working correctly!")
    else:
        print("\n❌ Email configuration test failed!")
        print("\nTroubleshooting steps:")
        print("1. Verify SMTP credentials in .env file")
        print("2. For Gmail, ensure 'Less secure app access' is enabled or use an App Password")
        print("3. Check if your SMTP server requires specific security settings")
        print("4. Verify network connectivity to SMTP server")