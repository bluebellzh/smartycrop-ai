#!/bin/bash

# Fix 502 Bad Gateway errors by ensuring proper container connectivity
set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}Fixing 502 Bad Gateway Error${NC}"
echo "============================="

# Restart nginx to ensure it has current container IPs
echo -e "${YELLOW}Restarting nginx to refresh container connections...${NC}"
docker-compose -f docker-compose.production.yml restart nginx

# Wait for nginx to be ready
echo -e "${YELLOW}Waiting for nginx to start...${NC}"
sleep 5

# Test connectivity
echo -e "${YELLOW}Testing connectivity...${NC}"

# Test frontend
if curl -I http://localhost/ 2>&1 | grep -q "200 OK"; then
    echo -e "${GREEN}✓ Frontend is accessible${NC}"
else
    echo -e "${RED}✗ Frontend is not accessible${NC}"
fi

# Test API
if curl -f http://localhost/api/v1/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ API is accessible${NC}"
else
    echo -e "${RED}✗ API is not accessible${NC}"
fi

# Show container status
echo -e "\n${YELLOW}Container Status:${NC}"
docker-compose -f docker-compose.production.yml ps --format "table {{.Name}}\t{{.Status}}"

echo -e "\n${GREEN}502 Bad Gateway fix applied!${NC}"
echo ""
echo "The application should now be accessible at: http://localhost"
echo ""
echo "If you still see 502 errors, try:"
echo "1. docker-compose -f docker-compose.production.yml down"
echo "2. docker-compose -f docker-compose.production.yml up -d"