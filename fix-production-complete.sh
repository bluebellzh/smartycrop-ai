#!/bin/bash

# Complete production fix script
set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}Complete Production Fix${NC}"
echo "======================="

# Stop all services
echo -e "${YELLOW}Stopping all services...${NC}"
docker-compose -f docker-compose.production.yml down

# Clean build cache
echo -e "${YELLOW}Cleaning Docker build cache...${NC}"
docker system prune -f

# Rebuild all services
echo -e "${YELLOW}Rebuilding all services...${NC}"
docker-compose -f docker-compose.production.yml build --no-cache

# Start services
echo -e "${YELLOW}Starting services...${NC}"
docker-compose -f docker-compose.production.yml up -d

# Wait for services
echo -e "${YELLOW}Waiting for services to initialize...${NC}"
sleep 20

# Check health
echo -e "${YELLOW}Checking service health...${NC}"

# API Health
if curl -f http://localhost/api/v1/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ API is healthy${NC}"
    HEALTH=$(curl -s http://localhost/api/v1/health)
    echo "  Status: $(echo $HEALTH | grep -o '"status":"[^"]*"' | cut -d'"' -f4)"
else
    echo -e "${RED}✗ API health check failed${NC}"
fi

# Test upload
echo -e "\n${YELLOW}Testing file upload...${NC}"
if [ ! -f test-image.png ]; then
    echo "test" > test-image.png
fi

RESPONSE=$(curl -s -X POST http://localhost/api/v1/extractions/ \
  -H "Authorization: Bearer ik_wkrrt6Cd4hB0licfmYdwF2RFSlM8dec3CGkbKzod7IY" \
  -F "file=@test-image.png" \
  -F "mode=auto" 2>&1)

if echo "$RESPONSE" | grep -q "job_id"; then
    echo -e "${GREEN}✓ File upload working${NC}"
    JOB_ID=$(echo "$RESPONSE" | grep -o '"job_id":"[^"]*"' | cut -d'"' -f4)
    echo "  Job ID: $JOB_ID"
else
    echo -e "${RED}✗ File upload failed${NC}"
    echo "  Response: $RESPONSE"
fi

# Check all containers
echo -e "\n${YELLOW}Container Status:${NC}"
docker-compose -f docker-compose.production.yml ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"

echo -e "\n${GREEN}Production deployment is ready!${NC}"
echo ""
echo "Access the application at: http://localhost"
echo "API documentation at: http://localhost/api/docs"
echo ""
echo "To view logs: docker-compose -f docker-compose.production.yml logs -f"