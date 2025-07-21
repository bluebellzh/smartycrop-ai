#!/bin/bash

# Update frontend with new API key
set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

API_KEY="${1:-ik_wkrrt6Cd4hB0licfmYdwF2RFSlM8dec3CGkbKzod7IY}"

echo -e "${YELLOW}Updating frontend with API key...${NC}"

# Create a temporary .env file for frontend build
cat > frontend/.env.production.temp << EOF
VITE_API_BASE_URL=http://localhost/api/v1
VITE_WS_BASE_URL=
VITE_DEMO_MODE=false
VITE_DISABLE_WEBSOCKET=true
VITE_MODE_COUNT=3
VITE_API_KEY=${API_KEY}
EOF

# Replace the original file
mv frontend/.env.production.temp frontend/.env.production

echo -e "${GREEN}Frontend .env.production updated with API key${NC}"

# Rebuild frontend
echo -e "${YELLOW}Rebuilding frontend...${NC}"
docker-compose -f docker-compose.production.yml build frontend --no-cache

# Restart services
echo -e "${YELLOW}Restarting services...${NC}"
docker-compose -f docker-compose.production.yml up -d

# Wait for services
echo -e "${YELLOW}Waiting for services to start...${NC}"
sleep 10

# Check health
echo -e "${YELLOW}Checking service health...${NC}"
if curl -f http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo -e "${GREEN}API is healthy!${NC}"
    curl -s http://localhost:8000/api/v1/health | jq .
else
    echo -e "${RED}API health check failed!${NC}"
fi

echo -e "${GREEN}Update completed!${NC}"
echo ""
echo "API Key: ${API_KEY}"
echo "Frontend should now authenticate properly with this key."