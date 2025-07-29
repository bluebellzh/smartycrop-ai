#!/bin/bash

echo "SmartyCrop Email Setup Script"
echo "=============================="
echo ""

# Check if running with docker-compose
if ! docker-compose ps | grep -q "mail"; then
    echo "❌ Mail service not running. Please start it first:"
    echo "   docker-compose up -d mail"
    exit 1
fi

echo "✅ Mail service is running"
echo ""

# Wait for mail service to be ready
echo "⏳ Waiting for mail service to be ready..."
sleep 5

# Check mail service health
if docker-compose exec mail postfix status > /dev/null 2>&1; then
    echo "✅ Postfix is healthy"
else
    echo "❌ Postfix is not healthy. Check logs:"
    echo "   docker-compose logs mail"
    exit 1
fi

echo ""
echo "📧 Generating DKIM keys for smartycrop.com..."
docker-compose exec mail setup-dkim smartycrop.com

echo ""
echo "📋 DNS Records to Add:"
echo "====================="
echo ""
echo "1. MX Record:"
echo "   Type: MX"
echo "   Name: @"
echo "   Value: mail.smartycrop.com"
echo "   Priority: 10"
echo ""
echo "2. A Record (for mail subdomain):"
echo "   Type: A"
echo "   Name: mail"
echo "   Value: YOUR_SERVER_IP"
echo ""
echo "3. SPF Record:"
echo "   Type: TXT"
echo "   Name: @"
echo "   Value: \"v=spf1 a mx ip4:YOUR_SERVER_IP -all\""
echo ""
echo "4. DKIM Record:"
echo "   Type: TXT"
echo "   Name: mail._domainkey"
echo "   Value: (see below)"
echo ""
echo "DKIM Public Key:"
echo "================"
docker-compose exec mail cat /etc/opendkim/keys/smartycrop.com/mail.txt 2>/dev/null || echo "DKIM key not found"

echo ""
echo "📝 Environment Variables:"
echo "========================"
echo ""
echo "Add these to your .env file:"
echo ""
echo "SMTP_HOST=mail"
echo "SMTP_PORT=587"
echo "SMTP_USER="
echo "SMTP_PASSWORD="
echo "SMTP_FROM_ADDRESS=noreply@smartycrop.com"
echo "SMTP_FROM_NAME=SmartyCrop"

echo ""
echo "🧪 Testing Email Sending:"
echo "========================"
echo ""
echo "To test email sending from the API:"
echo ""
echo "1. Restart the API service:"
echo "   docker-compose restart api"
echo ""
echo "2. Access the admin panel and use the 'Test Email' feature"
echo ""
echo "3. Or run this command to test directly:"
echo '   docker-compose exec api python -c "'
echo '   from app.services.email_service import EmailService'
echo '   from app.core.config import get_settings'
echo '   import asyncio'
echo '   '
echo '   async def test():'
echo '       settings = get_settings()'
echo '       service = EmailService('
echo '           smtp_host=settings.smtp_host,'
echo '           smtp_port=settings.smtp_port,'
echo '           smtp_user=settings.smtp_user,'
echo '           smtp_password=settings.smtp_password,'
echo '           from_email=settings.smtp_from_address,'
echo '           from_name=settings.smtp_from_name'
echo '       )'
echo '       await service.send_email('
echo '           \"test@example.com\",'
echo '           \"Test Email\",'
echo '           \"<h1>Test</h1><p>This is a test email from SmartyCrop.</p>\"'
echo '       )'
echo '       print(\"Email sent successfully!\")'
echo '   '
echo '   asyncio.run(test())'
echo '   "'

echo ""
echo "✅ Email setup complete!"
echo ""
echo "⚠️  Important Notes:"
echo "- Replace YOUR_SERVER_IP with your actual server IP address"
echo "- DNS changes can take 24-48 hours to propagate"
echo "- Check mail logs: docker-compose logs -f mail"
echo "- Monitor email stats in admin panel: /admin/email/stats"