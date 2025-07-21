#!/bin/bash

# Quick Fix for Extraction Issue
# ==============================
# Applies the simple enhanced extractor that works with existing dependencies

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${YELLOW}🔧 Applying Quick Fix for Extraction${NC}"
echo "===================================="
echo ""

# Check if running in production mode
if [ "$1" == "--production" ]; then
    COMPOSE_FILE="docker-compose.production.yml"
    WORKER_SERVICE="celery_worker"
else
    COMPOSE_FILE="docker-compose.yml"
    WORKER_SERVICE="worker"
fi

# Step 1: Check if services are running
echo -e "${YELLOW}🔍 Checking services...${NC}"

# Get the worker container ID using docker ps directly
WORKER_CONTAINER=$(docker ps --filter "name=${WORKER_SERVICE}" --format "{{.ID}}" | head -1)

if [ -z "$WORKER_CONTAINER" ]; then
    echo -e "${RED}❌ Worker container not found or not running.${NC}"
    echo "Please ensure services are running with:"
    echo "  docker-compose -f $COMPOSE_FILE up -d"
    exit 1
fi

echo -e "${GREEN}✅ Worker container found: ${WORKER_CONTAINER:0:12}${NC}"

# Step 2: Copy the new simple enhanced extractor to container
echo -e "${YELLOW}📦 Copying simple enhanced extractor...${NC}"

# Check if source files exist
if [ ! -f "api/pure_ai_icon_extractor_simple_enhanced.py" ]; then
    echo -e "${RED}❌ Source file not found: api/pure_ai_icon_extractor_simple_enhanced.py${NC}"
    exit 1
fi

if [ ! -f "api/worker/tasks/extraction.py" ]; then
    echo -e "${RED}❌ Source file not found: api/worker/tasks/extraction.py${NC}"
    exit 1
fi

# Copy the files with error handling
echo "Copying pure_ai_icon_extractor_simple_enhanced.py..."
if docker cp api/pure_ai_icon_extractor_simple_enhanced.py $WORKER_CONTAINER:/app/pure_ai_icon_extractor_simple_enhanced.py; then
    echo -e "${GREEN}✅ Enhanced extractor copied${NC}"
else
    echo -e "${RED}❌ Failed to copy enhanced extractor${NC}"
    exit 1
fi

echo "Copying worker/tasks/extraction.py..."
if docker cp api/worker/tasks/extraction.py $WORKER_CONTAINER:/app/worker/tasks/extraction.py; then
    echo -e "${GREEN}✅ Extraction task updated${NC}"
else
    echo -e "${RED}❌ Failed to copy extraction task${NC}"
    exit 1
fi

echo -e "${GREEN}✅ All files copied successfully${NC}"

# Step 2: Restart worker to apply changes
echo -e "${YELLOW}🔄 Restarting worker...${NC}"
docker-compose -f $COMPOSE_FILE restart $WORKER_SERVICE

# Wait for worker to start
echo -e "${YELLOW}⏳ Waiting for worker to restart...${NC}"
sleep 10

# Step 3: Verify the fix
echo -e "${YELLOW}🔍 Verifying fix...${NC}"

# Check logs for simple enhanced extractor
if docker-compose -f $COMPOSE_FILE logs --tail=50 $WORKER_SERVICE | grep -q "simple enhanced"; then
    echo -e "${GREEN}✅ Simple enhanced extractor loaded successfully${NC}"
else
    echo -e "${YELLOW}⚠️  Could not confirm enhanced extractor in logs${NC}"
    echo "Checking fallback..."
    
    if docker-compose -f $COMPOSE_FILE logs --tail=50 $WORKER_SERVICE | grep -q "Using original"; then
        echo -e "${YELLOW}⚠️  Using original extractor (fallback)${NC}"
    fi
fi

# Summary
echo ""
echo -e "${GREEN}✨ Quick Fix Applied!${NC}"
echo "===================="
echo ""
echo "The extraction should now work properly with:"
echo "  • Enhanced edge processing"
echo "  • Better black background handling"
echo "  • No additional dependencies required"
echo ""
echo "Test the extraction again through the UI."
echo ""

if [ "$1" == "--production" ]; then
    echo "Monitor with: docker-compose -f docker-compose.production.yml logs -f celery_worker"
else
    echo "Monitor with: docker-compose logs -f worker"
fi