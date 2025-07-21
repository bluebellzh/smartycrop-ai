#!/bin/bash

# Fix production authentication and health check issues
set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}Fixing production authentication and health checks...${NC}"
echo "=================================================="

# Rebuild services with updated configs
echo -e "${YELLOW}Rebuilding services with fixes...${NC}"
docker-compose -f docker-compose.production.yml down
docker-compose -f docker-compose.production.yml build --no-cache

# Start services
echo -e "${YELLOW}Starting services...${NC}"
docker-compose -f docker-compose.production.yml up -d

# Wait for database to be ready
echo -e "${YELLOW}Waiting for database...${NC}"
sleep 10

# Check if API key exists, create if not
echo -e "${YELLOW}Checking API keys...${NC}"
KEY_COUNT=$(docker-compose -f docker-compose.production.yml exec -T postgres psql -U postgres -d iconextractor -t -c "SELECT COUNT(*) FROM api_keys;" | tr -d ' ')

if [ "$KEY_COUNT" -eq "0" ]; then
    echo -e "${YELLOW}No API keys found. Creating production key...${NC}"
    API_KEY=$(docker-compose -f docker-compose.production.yml exec -T api python manage_api_keys.py create "production-key" --rate-limit 1000 2>&1 | grep "Key:" | awk '{print $2}')
    echo -e "${GREEN}Created API key: ${API_KEY}${NC}"
else
    echo -e "${GREEN}API key already exists${NC}"
fi

# Wait for all services
echo -e "${YELLOW}Waiting for all services to start...${NC}"
sleep 20

# Health checks
echo -e "${YELLOW}Running health checks...${NC}"

# Check API health
if curl -f http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ API health check passed${NC}"
    curl -s http://localhost:8000/api/v1/health | jq .
else
    echo -e "${RED}✗ API health check failed${NC}"
fi

# Check nginx
if curl -f http://localhost/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Nginx proxy health check passed${NC}"
else
    echo -e "${RED}✗ Nginx proxy health check failed${NC}"
fi

# Test API authentication
echo -e "${YELLOW}Testing API authentication...${NC}"
if [ ! -z "$API_KEY" ]; then
    if curl -f -H "Authorization: Bearer ${API_KEY}" http://localhost/api/v1/extractions/ > /dev/null 2>&1; then
        echo -e "${GREEN}✓ API authentication working${NC}"
    else
        echo -e "${RED}✗ API authentication failed${NC}"
    fi
fi

echo ""
echo -e "${GREEN}Fix completed!${NC}"
echo ""
echo "If you're still having issues:"
echo "1. Check logs: docker-compose -f docker-compose.production.yml logs -f"
echo "2. Ensure the API key in frontend/.env.production matches the created key"
echo "3. Rebuild frontend after updating the API key"
echo ""
echo "Current API Key in frontend: ik_wkrrt6Cd4hB0licfmYdwF2RFSlM8dec3CGkbKzod7IY"