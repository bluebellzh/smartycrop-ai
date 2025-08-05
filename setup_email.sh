#!/bin/bash

echo "SmartyCrop Email Setup Script"
echo "=============================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if running with docker-compose
echo "🔍 Checking mail service status..."
if ! docker compose ps | grep -q "smartycrop_mail.*Up"; then
    echo -e "${RED}❌ Mail service not running. Please start it first:${NC}"
    echo "   docker compose up -d mail"
    exit 1
fi

echo -e "${GREEN}✅ Mail service is running${NC}"
echo ""

# Wait for mail service to be ready
echo -e "${YELLOW}⏳ Waiting for mail service to be ready...${NC}"
sleep 10

# Check mail service health
echo "🔍 Checking mail service health..."
if docker exec smartycrop_mail supervisorctl status postfix | grep -q "RUNNING"; then
    echo -e "${GREEN}✅ Postfix is healthy${NC}"
else
    echo -e "${RED}❌ Postfix is not healthy. Check logs:${NC}"
    echo "   docker compose logs mail"
    exit 1
fi

echo ""
echo -e "${BLUE}📧 Setting up DKIM keys for smartycrop.com...${NC}"
docker exec smartycrop_mail setup config dkim domain smartycrop.com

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
echo -e "${BLUE}DKIM Public Key:${NC}"
echo "================"
echo "Getting DKIM key from mail server..."
docker exec smartycrop_mail cat /tmp/docker-mailserver/opendkim/keys/smartycrop.com/mail.txt 2>/dev/null || {
    echo -e "${YELLOW}⚠️  DKIM key not found yet. This is normal for first setup.${NC}"
    echo "   The key will be generated automatically when the service starts."
    echo "   Run this script again after the mail service is fully initialized."
}

echo ""
echo -e "${BLUE}📝 Environment Variables:${NC}"
echo "========================"
echo ""
echo "Your .env file should contain:"
echo ""
echo -e "${GREEN}SMTP_HOST=mail${NC}"
echo -e "${GREEN}SMTP_PORT=587${NC}"
echo -e "${GREEN}SMTP_USER=noreply@smartycrop.com${NC}"
echo -e "${GREEN}SMTP_PASSWORD=YOUR_SMTP_PASSWORD${NC}"
echo -e "${GREEN}SMTP_FROM_ADDRESS=noreply@smartycrop.com${NC}"
echo -e "${GREEN}SMTP_FROM_NAME=SmartyCrop${NC}"
echo -e "${GREEN}SMTP_USE_TLS=true${NC}"

echo ""
echo -e "${BLUE}📧 Email Account Setup:${NC}"
echo "======================="
echo ""
echo "Creating email accounts..."
docker exec smartycrop_mail setup email add noreply@smartycrop.com YOUR_SMTP_PASSWORD
docker exec smartycrop_mail setup email add postmaster@smartycrop.com YOUR_SMTP_PASSWORD
docker exec smartycrop_mail setup email add admin@smartycrop.com YOUR_SMTP_PASSWORD

echo ""
echo "🧪 Testing Email Sending:"
echo "========================"
echo ""
echo "To test email sending from the API:"
echo ""
echo "1. Restart the API service:"
echo "   docker compose restart api"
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
echo -e "${GREEN}✅ Email setup complete!${NC}"
echo ""
echo -e "${YELLOW}⚠️  Important Next Steps:${NC}"
echo "========================="
echo ""
echo "1. 🌐 DNS Configuration:"
echo "   - Replace YOUR_SERVER_IP with your actual server IP address in the DNS records above"
echo "   - Add all the DNS records to your domain registrar"
echo "   - DNS changes can take 24-48 hours to propagate"
echo ""
echo "2. 🔧 Server Configuration:"
echo "   - Ensure ports 25, 587, 143, 993 are open in your firewall"
echo "   - Consider getting a proper SSL certificate for mail.smartycrop.com"
echo ""
echo "3. 🧪 Testing:"
echo "   - Test email sending: docker exec smartycrop_mail setup debug fetchmail"
echo "   - Check mail logs: docker compose logs -f mail"
echo "   - Monitor email stats in admin panel: /admin/email/stats"
echo ""
echo "4. 📊 Monitoring:"
echo "   - Mail service status: docker exec smartycrop_mail supervisorctl status"
echo "   - Postfix queue: docker exec smartycrop_mail mailq"
echo "   - Mail logs: docker exec smartycrop_mail tail -f /var/log/mail/mail.log"
echo ""
echo -e "${BLUE}📧 Email Forwarding Configuration:${NC}"
echo "=================================="
echo ""
echo -e "${GREEN}✉️  ALL incoming emails to @smartycrop.com are forwarded to:${NC}"
echo -e "${YELLOW}   your-email@example.com${NC}"
echo ""
echo "This includes:"
echo "• noreply@smartycrop.com → your-email@example.com"
echo "• admin@smartycrop.com → your-email@example.com"
echo "• support@smartycrop.com → your-email@example.com"
echo "• ANY-ADDRESS@smartycrop.com → your-email@example.com (catch-all)"
echo ""
echo -e "${BLUE}🚀 Ready to send emails!${NC}"
echo ""
echo "Your SmartyCrop application is now configured to use the self-hosted mail server."
echo "Restart your API service to pick up the new email configuration:"
echo "   docker compose restart api"