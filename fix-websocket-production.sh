#!/bin/bash

# Fix WebSocket issues in production deployment
set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Fixing WebSocket issues in production deployment...${NC}"

# Stop current deployment
echo -e "${YELLOW}Stopping current deployment...${NC}"
docker-compose -f docker-compose.production.yml down

# Clean up old images
echo -e "${YELLOW}Cleaning up old images...${NC}"
docker rmi iconextractor_frontend:latest 2>/dev/null || true

# Rebuild frontend with WebSocket disabled
echo -e "${YELLOW}Rebuilding frontend with WebSocket disabled...${NC}"
docker-compose -f docker-compose.production.yml build frontend --no-cache

# Start all services
echo -e "${YELLOW}Starting services...${NC}"
docker-compose -f docker-compose.production.yml up -d

# Wait for services to be ready
echo -e "${YELLOW}Waiting for services to start...${NC}"
sleep 10

# Check health
echo -e "${YELLOW}Checking service health...${NC}"
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}API is healthy!${NC}"
else
    echo -e "${RED}API health check failed!${NC}"
fi

echo -e "${GREEN}WebSocket fix completed!${NC}"
echo ""
echo "The frontend is now built with WebSocket disabled."
echo "You should no longer see WebSocket connection errors."
echo ""
echo "To view logs: docker-compose -f docker-compose.production.yml logs -f"