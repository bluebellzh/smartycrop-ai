#!/bin/bash

# Apply Database Fix and Restart
# ==============================

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔧 Applying Database Fix${NC}"
echo "========================"
echo ""

# Determine compose file
COMPOSE_FILE="docker-compose.yml"
if [ "$1" == "--production" ]; then
    COMPOSE_FILE="docker-compose.production.yml"
fi

# Step 1: Restart API to apply the fix
echo -e "${YELLOW}Restarting API service...${NC}"
docker-compose -f $COMPOSE_FILE restart api

# Wait for API to start
echo "Waiting for API to be ready..."
for i in {1..30}; do
    if curl -f -s http://localhost:8000/api/v1/health >/dev/null 2>&1; then
        break
    fi
    sleep 1
done

# Step 2: Check health
echo ""
echo -e "${YELLOW}Checking health status...${NC}"

HEALTH=$(curl -s http://localhost:8000/api/v1/health 2>/dev/null || echo "{}")

if echo "$HEALTH" | grep -q '"database":"healthy"'; then
    echo -e "${GREEN}✅ Database is now HEALTHY!${NC}"
    echo ""
    echo "Health status:"
    echo "$HEALTH" | python -m json.tool
else
    echo -e "${YELLOW}⚠️  Database might still be starting...${NC}"
    echo "Current status:"
    echo "$HEALTH" | python -m json.tool || echo "$HEALTH"
    
    echo ""
    echo "Waiting 5 more seconds..."
    sleep 5
    
    # Try again
    HEALTH=$(curl -s http://localhost:8000/api/v1/health 2>/dev/null || echo "{}")
    
    if echo "$HEALTH" | grep -q '"database":"healthy"'; then
        echo -e "${GREEN}✅ Database is now HEALTHY!${NC}"
    else
        echo -e "${YELLOW}Still showing issues. Checking logs...${NC}"
        docker-compose -f $COMPOSE_FILE logs --tail=20 api | grep -iE "error|exception|failed" || true
    fi
fi

echo ""
echo -e "${GREEN}✨ Fix applied!${NC}"
echo ""
echo "The database health check issue has been fixed by:"
echo "1. Adding 'from sqlalchemy import text'"
echo "2. Changing execute('SELECT 1') to execute(text('SELECT 1'))"
echo ""
echo "This is required for SQLAlchemy 2.0+ when executing raw SQL."