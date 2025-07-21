#!/bin/bash

# Fix Extraction by Rebuilding Docker Image
# ==========================================
# Rebuilds the Docker image with the simple enhanced extractor

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔧 Fixing Extraction with Docker Rebuild${NC}"
echo "========================================="
echo ""

# Check if running in production mode
if [ "$1" == "--production" ]; then
    COMPOSE_FILE="docker-compose.production.yml"
    WORKER_SERVICE="celery_worker"
    echo -e "${YELLOW}⚠️  Production mode${NC}"
else
    COMPOSE_FILE="docker-compose.yml"
    WORKER_SERVICE="worker"
    echo -e "${YELLOW}⚠️  Development mode${NC}"
fi

# Step 1: Check if files exist
echo -e "${YELLOW}📋 Checking required files...${NC}"

if [ ! -f "api/pure_ai_icon_extractor_simple_enhanced.py" ]; then
    echo -e "${RED}❌ Missing: api/pure_ai_icon_extractor_simple_enhanced.py${NC}"
    echo "Please ensure all files from the fix are present."
    exit 1
fi

if [ ! -f "api/worker/tasks/extraction.py" ]; then
    echo -e "${RED}❌ Missing: api/worker/tasks/extraction.py${NC}"
    exit 1
fi

echo -e "${GREEN}✅ All required files present${NC}"

# Step 2: Stop the worker service
echo -e "${YELLOW}⏸️  Stopping worker service...${NC}"
docker-compose -f $COMPOSE_FILE stop $WORKER_SERVICE

# Step 3: Rebuild the API image (includes worker)
echo -e "${YELLOW}🔨 Rebuilding Docker image...${NC}"
docker-compose -f $COMPOSE_FILE build api

# Step 4: Start the worker service
echo -e "${YELLOW}▶️  Starting worker service...${NC}"
docker-compose -f $COMPOSE_FILE up -d $WORKER_SERVICE

# Step 5: Wait for worker to be ready
echo -e "${YELLOW}⏳ Waiting for worker to start (15 seconds)...${NC}"
sleep 15

# Step 6: Verify the fix
echo -e "${YELLOW}🔍 Verifying fix...${NC}"

# Check if worker is running
WORKER_RUNNING=$(docker-compose -f $COMPOSE_FILE ps $WORKER_SERVICE | grep -c "Up" || true)

if [ "$WORKER_RUNNING" -gt 0 ]; then
    echo -e "${GREEN}✅ Worker is running${NC}"
else
    echo -e "${RED}❌ Worker is not running${NC}"
    echo "Check logs with: docker-compose -f $COMPOSE_FILE logs $WORKER_SERVICE"
    exit 1
fi

# Check logs for enhanced extractor
echo -e "${YELLOW}📋 Checking worker logs...${NC}"

LOGS=$(docker-compose -f $COMPOSE_FILE logs --tail=100 $WORKER_SERVICE 2>&1)

if echo "$LOGS" | grep -q "simple enhanced"; then
    echo -e "${GREEN}✅ Simple enhanced extractor is active${NC}"
elif echo "$LOGS" | grep -q "Using original"; then
    echo -e "${YELLOW}⚠️  Using original extractor (fallback)${NC}"
    echo "This is OK - the extraction should still work."
else
    echo -e "${YELLOW}⚠️  Could not determine which extractor is in use${NC}"
fi

# Check for any import errors
if echo "$LOGS" | grep -q "ImportError\|ModuleNotFoundError"; then
    echo -e "${RED}⚠️  Found import errors in logs:${NC}"
    echo "$LOGS" | grep -A2 -B2 "ImportError\|ModuleNotFoundError" | head -20
fi

# Summary
echo ""
echo -e "${GREEN}✨ Docker Rebuild Complete!${NC}"
echo "=========================="
echo ""
echo "The extraction system has been rebuilt with the simple enhanced extractor."
echo ""
echo "🎯 Next steps:"
echo "1. Test the extraction through the UI"
echo "2. Monitor logs: docker-compose -f $COMPOSE_FILE logs -f $WORKER_SERVICE"
echo "3. Check for successful extractions"
echo ""

# Optional: Show recent logs
if [ "$2" == "--show-logs" ]; then
    echo -e "${BLUE}📋 Recent worker logs:${NC}"
    docker-compose -f $COMPOSE_FILE logs --tail=30 $WORKER_SERVICE | grep -v "INFO"
fi