#!/bin/bash

# Fix Database Health Issues
# ==========================
# Diagnoses and fixes PostgreSQL health problems

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔧 Fixing Database Health Issues${NC}"
echo "================================="
echo ""

# Determine compose file
COMPOSE_FILE="docker-compose.yml"
if [ "$1" == "--production" ]; then
    COMPOSE_FILE="docker-compose.production.yml"
fi

# Step 1: Check if PostgreSQL container is running
echo -e "${YELLOW}1. Checking PostgreSQL container...${NC}"

PG_STATUS=$(docker-compose -f $COMPOSE_FILE ps postgres 2>/dev/null | grep -c "Up" || echo "0")

if [ "$PG_STATUS" -gt 0 ]; then
    echo -e "${GREEN}✅ PostgreSQL container is running${NC}"
else
    echo -e "${RED}❌ PostgreSQL container is NOT running${NC}"
    echo "Starting PostgreSQL..."
    docker-compose -f $COMPOSE_FILE up -d postgres
    sleep 10
fi

# Step 2: Check PostgreSQL logs for errors
echo ""
echo -e "${YELLOW}2. Checking PostgreSQL logs...${NC}"

PG_ERRORS=$(docker-compose -f $COMPOSE_FILE logs --tail=50 postgres 2>&1 | grep -iE "error|fatal|failed|could not" | tail -5 || true)

if [ -z "$PG_ERRORS" ]; then
    echo -e "${GREEN}✅ No recent errors in PostgreSQL logs${NC}"
else
    echo -e "${RED}❌ Recent PostgreSQL errors:${NC}"
    echo "$PG_ERRORS" | sed 's/^/   /'
fi

# Step 3: Test database connection
echo ""
echo -e "${YELLOW}3. Testing database connection...${NC}"

# Get database credentials from compose file or environment
DB_NAME="iconextractor"
DB_USER="postgres"
DB_PASS="postgres"

# Test connection
DB_TEST=$(docker-compose -f $COMPOSE_FILE exec -T postgres psql -U $DB_USER -d $DB_NAME -c "SELECT version();" 2>&1 || echo "FAILED")

if echo "$DB_TEST" | grep -q "PostgreSQL"; then
    echo -e "${GREEN}✅ Database connection successful${NC}"
    echo "   PostgreSQL version: $(echo "$DB_TEST" | grep PostgreSQL | head -1)"
else
    echo -e "${RED}❌ Database connection failed${NC}"
    echo "   Error: $DB_TEST"
fi

# Step 4: Check if database exists
echo ""
echo -e "${YELLOW}4. Checking if database exists...${NC}"

DB_EXISTS=$(docker-compose -f $COMPOSE_FILE exec -T postgres psql -U $DB_USER -lqt 2>/dev/null | grep -c "iconextractor" || echo "0")

if [ "$DB_EXISTS" -gt 0 ]; then
    echo -e "${GREEN}✅ Database 'iconextractor' exists${NC}"
else
    echo -e "${RED}❌ Database 'iconextractor' does NOT exist${NC}"
    echo "Creating database..."
    docker-compose -f $COMPOSE_FILE exec -T postgres psql -U $DB_USER -c "CREATE DATABASE iconextractor;" || true
fi

# Step 5: Check database tables
echo ""
echo -e "${YELLOW}5. Checking database tables...${NC}"

TABLES=$(docker-compose -f $COMPOSE_FILE exec -T postgres psql -U $DB_USER -d $DB_NAME -c "\dt" 2>/dev/null | grep -c "rows" || echo "0")

if [ "$TABLES" -gt 0 ]; then
    echo -e "${GREEN}✅ Database has tables${NC}"
    
    # List tables
    echo "   Tables found:"
    docker-compose -f $COMPOSE_FILE exec -T postgres psql -U $DB_USER -d $DB_NAME -c "\dt" 2>/dev/null | grep -E "public\." | awk '{print "     - " $3}' | head -10
else
    echo -e "${RED}❌ No tables found in database${NC}"
    echo "Running migrations..."
fi

# Step 6: Run migrations
echo ""
echo -e "${YELLOW}6. Running database migrations...${NC}"

# Check if alembic is available
if docker-compose -f $COMPOSE_FILE exec -T api which alembic >/dev/null 2>&1; then
    echo "Running Alembic migrations..."
    
    # First, check current revision
    CURRENT_REV=$(docker-compose -f $COMPOSE_FILE exec -T api alembic current 2>/dev/null | grep -o "[a-f0-9]\{12\}" | head -1 || echo "none")
    echo "   Current revision: $CURRENT_REV"
    
    # Run migrations
    MIGRATION_OUTPUT=$(docker-compose -f $COMPOSE_FILE exec -T api alembic upgrade head 2>&1)
    
    if echo "$MIGRATION_OUTPUT" | grep -q "Running upgrade"; then
        echo -e "${GREEN}✅ Migrations applied successfully${NC}"
    elif echo "$MIGRATION_OUTPUT" | grep -q "already up to date"; then
        echo -e "${GREEN}✅ Database is already up to date${NC}"
    else
        echo -e "${YELLOW}⚠️  Migration output:${NC}"
        echo "$MIGRATION_OUTPUT" | sed 's/^/   /' | head -20
    fi
else
    echo -e "${YELLOW}⚠️  Alembic not found, skipping migrations${NC}"
fi

# Step 7: Test database connectivity from API
echo ""
echo -e "${YELLOW}7. Testing database connection from API...${NC}"

# Create a test script
cat > /tmp/test_db.py << 'EOF'
import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine

async def test_connection():
    db_url = os.getenv('DATABASE_URL', 'postgresql+asyncpg://postgres:postgres@postgres/iconextractor')
    print(f"Testing connection to: {db_url}")
    
    try:
        engine = create_async_engine(db_url)
        async with engine.connect() as conn:
            result = await conn.execute("SELECT 1")
            print("✅ Connection successful!")
            await conn.close()
        await engine.dispose()
    except Exception as e:
        print(f"❌ Connection failed: {e}")

asyncio.run(test_connection())
EOF

# Copy and run test script
docker cp /tmp/test_db.py $(docker-compose -f $COMPOSE_FILE ps -q api):/tmp/test_db.py
DB_API_TEST=$(docker-compose -f $COMPOSE_FILE exec -T api python /tmp/test_db.py 2>&1 || echo "FAILED")

echo "$DB_API_TEST" | grep -E "✅|❌" | sed 's/^/   /'

# Step 8: Check connection pool
echo ""
echo -e "${YELLOW}8. Checking database connections...${NC}"

CONN_COUNT=$(docker-compose -f $COMPOSE_FILE exec -T postgres psql -U $DB_USER -d $DB_NAME -c "SELECT count(*) FROM pg_stat_activity WHERE datname='iconextractor';" 2>/dev/null | grep -o '[0-9]*' | head -1 || echo "0")

echo "   Active connections: $CONN_COUNT"

if [ "$CONN_COUNT" -gt 50 ]; then
    echo -e "${YELLOW}⚠️  High number of connections detected${NC}"
    echo "   Terminating idle connections..."
    docker-compose -f $COMPOSE_FILE exec -T postgres psql -U $DB_USER -d $DB_NAME -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='iconextractor' AND state='idle' AND state_change < CURRENT_TIMESTAMP - INTERVAL '5 minutes';" >/dev/null 2>&1
fi

# Step 9: Restart API to reset connections
echo ""
echo -e "${YELLOW}9. Restarting API service...${NC}"

docker-compose -f $COMPOSE_FILE restart api
echo "Waiting for API to restart..."
sleep 10

# Step 10: Final health check
echo ""
echo -e "${YELLOW}10. Final health check...${NC}"

HEALTH_CHECK=$(curl -s http://localhost:8000/api/v1/health 2>/dev/null || echo "{}")

if echo "$HEALTH_CHECK" | grep -q '"database":"healthy"'; then
    echo -e "${GREEN}✅ Database is now HEALTHY!${NC}"
    echo "   Full health status:"
    echo "$HEALTH_CHECK" | python -m json.tool 2>/dev/null | sed 's/^/   /' || echo "$HEALTH_CHECK"
else
    echo -e "${RED}❌ Database is still unhealthy${NC}"
    echo "   Health status: $HEALTH_CHECK"
    
    echo ""
    echo -e "${YELLOW}Additional troubleshooting steps:${NC}"
    echo "1. Check DATABASE_URL in .env or docker-compose.yml"
    echo "2. Verify PostgreSQL container has enough memory"
    echo "3. Check disk space: df -h"
    echo "4. Review full logs: docker-compose logs postgres api"
fi

# Cleanup
rm -f /tmp/test_db.py

echo ""
echo -e "${BLUE}📊 Summary:${NC}"
echo "==========="
echo "Database container: $([ "$PG_STATUS" -gt 0 ] && echo "✅ Running" || echo "❌ Not running")"
echo "Database exists: $([ "$DB_EXISTS" -gt 0 ] && echo "✅ Yes" || echo "❌ No")"
echo "Tables present: $([ "$TABLES" -gt 0 ] && echo "✅ Yes" || echo "❌ No")"
echo "Connections: $CONN_COUNT active"
echo ""
echo "For more details, check logs:"
echo "  docker-compose -f $COMPOSE_FILE logs postgres"
echo "  docker-compose -f $COMPOSE_FILE logs api"