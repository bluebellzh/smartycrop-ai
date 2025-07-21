#!/bin/bash

# Rebuild frontend with fixes
set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}Rebuilding frontend with fixes...${NC}"

# Stop frontend container
echo -e "${YELLOW}Stopping frontend container...${NC}"
docker-compose -f docker-compose.production.yml stop frontend

# Remove old frontend image
echo -e "${YELLOW}Removing old frontend image...${NC}"
docker rmi iconextractor-frontend:latest 2>/dev/null || true

# Rebuild frontend
echo -e "${YELLOW}Building frontend with latest changes...${NC}"
docker-compose -f docker-compose.production.yml build frontend --no-cache

# Start frontend
echo -e "${YELLOW}Starting frontend...${NC}"
docker-compose -f docker-compose.production.yml up -d frontend

# Wait for frontend to be ready
echo -e "${YELLOW}Waiting for frontend to start...${NC}"
sleep 10

# Check if frontend is healthy
if docker-compose -f docker-compose.production.yml ps frontend | grep -q "Up"; then
    echo -e "${GREEN}✓ Frontend is running${NC}"
else
    echo -e "${RED}✗ Frontend failed to start${NC}"
    docker-compose -f docker-compose.production.yml logs frontend --tail 50
fi

echo -e "${GREEN}Frontend rebuild complete!${NC}"
echo ""
echo "The application should now handle job submissions properly without 'undefined' errors."
echo "Access the app at: http://localhost"