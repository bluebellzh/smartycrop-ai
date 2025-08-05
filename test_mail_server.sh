#!/bin/bash

# SmartyCrop Mail Server Test Script
# ==================================

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}SmartyCrop Mail Server Test${NC}"
echo "=========================="
echo ""

# Test 1: Check if mail container is running
echo -e "${YELLOW}🔍 Test 1: Checking mail container status...${NC}"
if docker ps | grep -q "smartycrop_mail"; then
    echo -e "${GREEN}✅ Mail container is running${NC}"
else
    echo -e "${RED}❌ Mail container is not running${NC}"
    echo "   Start it with: docker-compose up -d mail"
    exit 1
fi

# Test 2: Check if mail ports are listening
echo ""
echo -e "${YELLOW}🔍 Test 2: Checking mail ports...${NC}"
for port in 25 587 143 993; do
    if docker exec smartycrop_mail ss -lntp | grep -q ":$port "; then
        echo -e "${GREEN}✅ Port $port is listening${NC}"
    else
        echo -e "${RED}❌ Port $port is not listening${NC}"
    fi
done

# Test 3: Check Postfix status
echo ""
echo -e "${YELLOW}🔍 Test 3: Checking Postfix status...${NC}"
if docker exec smartycrop_mail supervisorctl status postfix | grep -q "RUNNING"; then
    echo -e "${GREEN}✅ Postfix is running${NC}"
else
    echo -e "${RED}❌ Postfix is not running${NC}"
fi

# Test 4: Check Dovecot status
echo ""
echo -e "${YELLOW}🔍 Test 4: Checking Dovecot status...${NC}"
if docker exec smartycrop_mail supervisorctl status dovecot | grep -q "RUNNING"; then
    echo -e "${GREEN}✅ Dovecot is running${NC}"
else
    echo -e "${RED}❌ Dovecot is not running${NC}"
fi

# Test 5: Check email accounts
echo ""
echo -e "${YELLOW}🔍 Test 5: Checking email accounts...${NC}"
if docker exec smartycrop_mail setup email list | grep -q "noreply@smartycrop.com"; then
    echo -e "${GREEN}✅ Email accounts are configured${NC}"
else
    echo -e "${YELLOW}⚠️  Email accounts not found. Run setup_email.sh to create them.${NC}"
fi

# Test 6: Test SMTP connection
echo ""
echo -e "${YELLOW}🔍 Test 6: Testing SMTP connection...${NC}"
if timeout 10 docker exec smartycrop_mail telnet localhost 587 2>/dev/null | grep -q "220"; then
    echo -e "${GREEN}✅ SMTP service is responding${NC}"
else
    echo -e "${RED}❌ SMTP service is not responding${NC}"
fi

# Test 7: Check log files
echo ""
echo -e "${YELLOW}🔍 Test 7: Checking log files...${NC}"
if docker exec smartycrop_mail ls /var/log/mail/ 2>/dev/null | grep -q "mail.log"; then
    echo -e "${GREEN}✅ Mail logs are being created${NC}"
    echo "   Recent log entries:"
    docker exec smartycrop_mail tail -5 /var/log/mail/mail.log 2>/dev/null | sed 's/^/   /' || echo "   No recent log entries"
else
    echo -e "${YELLOW}⚠️  Mail logs not found yet${NC}"
fi

echo ""
echo -e "${BLUE}📊 Test Summary${NC}"
echo "==============="
echo ""
echo "Mail server testing complete. If you see any ❌ errors above,"
echo "check the mail service logs with:"
echo "   docker-compose logs -f mail"
echo ""
echo "To send a test email through your API, restart the API service:"
echo "   docker-compose restart api"