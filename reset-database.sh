#!/bin/bash

# Reset Database
# ==============
# Completely resets the database (USE WITH CAUTION)

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${RED}⚠️  DATABASE RESET UTILITY${NC}"
echo "========================="
echo ""
echo -e "${YELLOW}WARNING: This will DELETE all data!${NC}"
echo ""

# Require confirmation
read -p "Are you sure you want to reset the database? (type 'yes' to confirm): " CONFIRM

if [ "$CONFIRM" != "yes" ]; then
    echo "Cancelled."
    exit 0
fi

# Determine compose file
COMPOSE_FILE="docker-compose.yml"
if [ "$1" == "--production" ]; then
    COMPOSE_FILE="docker-compose.production.yml"
    echo -e "${RED}⚠️  PRODUCTION MODE - Be extra careful!${NC}"
    read -p "Type 'RESET PRODUCTION' to confirm: " PROD_CONFIRM
    if [ "$PROD_CONFIRM" != "RESET PRODUCTION" ]; then
        echo "Cancelled."
        exit 0
    fi
fi

echo ""
echo -e "${YELLOW}🔄 Starting database reset...${NC}"

# Step 1: Stop services
echo "1. Stopping services..."
docker-compose -f $COMPOSE_FILE stop api worker celery_worker 2>/dev/null || true

# Step 2: Drop and recreate database
echo "2. Dropping existing database..."
docker-compose -f $COMPOSE_FILE exec -T postgres psql -U postgres -c "DROP DATABASE IF EXISTS iconextractor;" || true

echo "3. Creating fresh database..."
docker-compose -f $COMPOSE_FILE exec -T postgres psql -U postgres -c "CREATE DATABASE iconextractor;" || true

# Step 3: Run init script if exists
if [ -f "init-db-v2.sql" ]; then
    echo "4. Running init-db-v2.sql..."
    docker-compose -f $COMPOSE_FILE exec -T postgres psql -U postgres -d iconextractor < init-db-v2.sql || true
fi

# Step 4: Run migrations
echo "5. Running migrations..."
docker-compose -f $COMPOSE_FILE run --rm api alembic upgrade head

# Step 5: Create default API key (development only)
if [ "$1" != "--production" ]; then
    echo "6. Creating default API key..."
    
    cat > /tmp/create_api_key.py << 'EOF'
import asyncio
import sys
sys.path.append('/app')

from app.core.database import get_async_db
from app.models.database import APIKey
from app.core.security import create_api_key
import uuid

async def create_default_key():
    async with get_async_db() as session:
        # Check if any keys exist
        existing = await session.execute("SELECT COUNT(*) FROM api_keys")
        count = existing.scalar()
        
        if count == 0:
            # Create a default key
            key_value = f"test_{uuid.uuid4().hex}"
            api_key = APIKey(
                key=create_api_key(key_value),
                name="Default Test Key",
                is_active=True
            )
            session.add(api_key)
            await session.commit()
            print(f"Created API key: {key_value}")
        else:
            print(f"API keys already exist: {count}")

asyncio.run(create_default_key())
EOF

    docker cp /tmp/create_api_key.py $(docker-compose -f $COMPOSE_FILE ps -q api):/tmp/create_api_key.py 2>/dev/null || true
    docker-compose -f $COMPOSE_FILE exec -T api python /tmp/create_api_key.py 2>/dev/null || echo "Could not create API key"
    rm -f /tmp/create_api_key.py
fi

# Step 6: Start services
echo "7. Starting services..."
docker-compose -f $COMPOSE_FILE up -d api worker || docker-compose -f $COMPOSE_FILE up -d api celery_worker

# Step 7: Wait and verify
echo "8. Waiting for services to start..."
sleep 10

# Final health check
echo ""
echo -e "${YELLOW}🔍 Verifying database health...${NC}"

HEALTH=$(curl -s http://localhost:8000/api/v1/health | python -m json.tool 2>/dev/null || echo "{}")

if echo "$HEALTH" | grep -q '"database":"healthy"'; then
    echo -e "${GREEN}✅ Database reset successful!${NC}"
else
    echo -e "${RED}❌ Database might still have issues${NC}"
fi

echo ""
echo "$HEALTH" | sed 's/^/   /'

echo ""
echo -e "${GREEN}✨ Database reset complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Test the application"
echo "2. Create new API keys if needed"
echo "3. Monitor logs: docker-compose logs -f"