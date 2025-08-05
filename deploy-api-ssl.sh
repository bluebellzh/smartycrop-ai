#!/bin/bash

# Production Deployment Script with SSL for api.smartycrop.com
# This script deploys the API with SSL support

set -e

echo "========================================="
echo "Production API Deployment with SSL"
echo "========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env.production exists
if [ ! -f ".env.production" ]; then
    echo -e "${RED}Error: .env.production file not found!${NC}"
    echo "Please create .env.production with your production settings"
    exit 1
fi

# Check if SSL certificates exist
if [ ! -f "./certbot/conf/live/api.smartycrop.com/fullchain.pem" ]; then
    echo -e "${YELLOW}SSL certificates not found. Run ./setup-api-ssl.sh first!${NC}"
    exit 1
fi

# Create Docker network if it doesn't exist
echo -e "${GREEN}Creating Docker network...${NC}"
docker network create smartycrop_network 2>/dev/null || true

# Stop existing containers
echo -e "${GREEN}Stopping existing containers...${NC}"
docker compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml down

# Pull latest images
echo -e "${GREEN}Pulling latest images...${NC}"
docker compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml pull

# Build images
echo -e "${GREEN}Building images...${NC}"
docker compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml build

# Start services
echo -e "${GREEN}Starting services...${NC}"
docker compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml up -d

# Wait for services to be healthy
echo -e "${GREEN}Waiting for services to be healthy...${NC}"
sleep 30

# Check service health
echo -e "${GREEN}Checking service health...${NC}"
curl -f https://api.smartycrop.com/api/v1/health || echo -e "${YELLOW}Warning: Health check failed${NC}"

# Show running containers
echo -e "${GREEN}Running containers:${NC}"
docker compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml ps

echo ""
echo -e "${GREEN}Deployment completed!${NC}"
echo ""
echo "API is available at: https://api.smartycrop.com"
echo ""
echo "Monitor logs with:"
echo "docker-compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml logs -f"

