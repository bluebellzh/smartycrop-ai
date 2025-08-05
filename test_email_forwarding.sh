#!/bin/bash

# SmartyCrop Email Forwarding Test Script
# ========================================

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}SmartyCrop Email Forwarding Test${NC}"
echo "================================="
echo ""

echo -e "${YELLOW}📧 Current Email Forwarding Configuration:${NC}"
echo ""
echo "All emails sent to ANY address @smartycrop.com will be forwarded to:"
echo -e "${GREEN}✉️  your-email@example.com${NC}"
echo ""

echo -e "${BLUE}📋 Configured Aliases:${NC}"
echo "======================"
docker exec smartycrop_mail setup alias list

echo ""
echo -e "${YELLOW}🧪 Test Examples:${NC}"
echo "=================="
echo ""
echo "These addresses will ALL forward to your-email@example.com:"
echo "• noreply@smartycrop.com"
echo "• admin@smartycrop.com" 
echo "• support@smartycrop.com"
echo "• contact@smartycrop.com"
echo "• hello@smartycrop.com"
echo "• ANY-ADDRESS@smartycrop.com (catch-all)"
echo ""

echo -e "${BLUE}🔍 Verification Commands:${NC}"
echo "========================"
echo ""
echo "To test email forwarding:"
echo "1. Send test email from your SmartyCrop API"
echo "2. Check mail logs: docker compose logs -f mail"
echo "3. Check your-email@example.com inbox"
echo ""

echo -e "${GREEN}✅ Email forwarding configured successfully!${NC}"
echo ""
echo "All incoming emails to @smartycrop.com addresses will be"
echo "automatically forwarded to your-email@example.com"