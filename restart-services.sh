#!/bin/bash

# Quick Service Restart Script
# ============================
# Restarts services to fix 503 errors

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔄 Restarting Icon Extractor Services${NC}"
echo "====================================="
echo ""

# Determine compose file
COMPOSE_FILE="docker-compose.yml"
WORKER_SERVICE="worker"

if [ "$1" == "--production" ]; then
    COMPOSE_FILE="docker-compose.production.yml"
    WORKER_SERVICE="celery_worker"
    echo -e "${YELLOW}Production mode${NC}"
else
    echo -e "${YELLOW}Development mode${NC}"
fi

# Step 1: Stop services gracefully
echo -e "${YELLOW}⏸️  Stopping services...${NC}"
docker-compose -f $COMPOSE_FILE stop api $WORKER_SERVICE

# Step 2: Ensure database and Redis are running
echo -e "${YELLOW}🔍 Checking dependencies...${NC}"

# Start postgres if not running
if ! docker-compose -f $COMPOSE_FILE ps postgres | grep -q "Up"; then
    echo "Starting PostgreSQL..."
    docker-compose -f $COMPOSE_FILE up -d postgres
    sleep 5
fi

# Start redis if not running
if ! docker-compose -f $COMPOSE_FILE ps redis | grep -q "Up"; then
    echo "Starting Redis..."
    docker-compose -f $COMPOSE_FILE up -d redis
    sleep 3
fi

# Step 3: Clear any stale celery data
echo -e "${YELLOW}🧹 Clearing stale data...${NC}"
docker-compose -f $COMPOSE_FILE exec -T redis redis-cli FLUSHDB || echo "Could not flush Redis"

# Step 4: Start API service
echo -e "${YELLOW}🚀 Starting API service...${NC}"
docker-compose -f $COMPOSE_FILE up -d api

# Wait for API to be ready
echo "Waiting for API to start..."
for i in {1..30}; do
    if curl -f -s http://localhost:8000/api/v1/health >/dev/null 2>&1; then
        echo -e "${GREEN}✅ API is ready${NC}"
        break
    fi
    sleep 1
done

# Step 5: Start worker service
echo -e "${YELLOW}🚀 Starting worker service...${NC}"
docker-compose -f $COMPOSE_FILE up -d $WORKER_SERVICE

# Step 6: Verify services
echo ""
echo -e "${YELLOW}🔍 Verifying services...${NC}"

sleep 5

# Check API
if curl -f -s http://localhost:8000/api/v1/health >/dev/null; then
    echo -e "${GREEN}✅ API is responding${NC}"
    
    # Show API health
    HEALTH=$(curl -s http://localhost:8000/api/v1/health | grep -o '"status":"[^"]*"' | cut -d'"' -f4)
    echo "   Status: $HEALTH"
else
    echo -e "${RED}❌ API is not responding${NC}"
fi

# Check worker
WORKER_RUNNING=$(docker-compose -f $COMPOSE_FILE ps $WORKER_SERVICE | grep -c "Up" || echo "0")
if [ "$WORKER_RUNNING" -gt 0 ]; then
    echo -e "${GREEN}✅ Worker is running${NC}"
    
    # Check for extraction capability
    EXTRACTOR_LOG=$(docker-compose -f $COMPOSE_FILE logs --tail=20 $WORKER_SERVICE 2>&1 | grep -i "extractor\|celery.*ready" | tail -1 || true)
    if [ ! -z "$EXTRACTOR_LOG" ]; then
        echo "   Recent: $EXTRACTOR_LOG"
    fi
else
    echo -e "${RED}❌ Worker is not running${NC}"
fi

# Step 7: Quick health check
echo ""
echo -e "${YELLOW}📊 Quick Health Check:${NC}"

# Database connections
DB_CONN=$(docker-compose -f $COMPOSE_FILE exec -T postgres psql -U postgres -d iconextractor -c "SELECT count(*) FROM pg_stat_activity;" 2>/dev/null | grep -o '[0-9]*' | head -1 || echo "?")
echo "   Database connections: $DB_CONN"

# Redis info
REDIS_KEYS=$(docker-compose -f $COMPOSE_FILE exec -T redis redis-cli DBSIZE 2>/dev/null | grep -o '[0-9]*' || echo "?")
echo "   Redis keys: $REDIS_KEYS"

# Summary
echo ""
echo -e "${GREEN}✨ Service restart complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Try uploading an image again"
echo "2. Monitor logs: docker-compose -f $COMPOSE_FILE logs -f"
echo "3. If issues persist, run: ./debug-503-error.sh"
echo ""

# Optional: Show recent logs
if [ "$2" == "--logs" ]; then
    echo -e "${BLUE}📋 Recent logs:${NC}"
    docker-compose -f $COMPOSE_FILE logs --tail=20 api $WORKER_SERVICE | grep -vE "INFO|DEBUG"
fi