#!/bin/bash

# Check API Database Connection Issue
# ===================================
# Diagnoses why API can't connect to database

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔍 Checking API Database Connection${NC}"
echo "===================================="
echo ""

# Step 1: Check API logs for database errors
echo -e "${YELLOW}1. Checking API logs for database errors...${NC}"

API_DB_ERRORS=$(docker-compose logs --tail=100 api 2>&1 | grep -iE "database|asyncpg|sqlalchemy|connection" | grep -iE "error|failed|exception" | tail -10 || true)

if [ ! -z "$API_DB_ERRORS" ]; then
    echo -e "${RED}Recent database errors in API:${NC}"
    echo "$API_DB_ERRORS" | sed 's/^/   /'
else
    echo -e "${GREEN}No recent database errors found${NC}"
fi

# Step 2: Check DATABASE_URL configuration
echo ""
echo -e "${YELLOW}2. Checking DATABASE_URL configuration...${NC}"

# Get the DATABASE_URL from the running container
DB_URL=$(docker-compose exec -T api printenv DATABASE_URL 2>/dev/null || echo "NOT SET")

echo "   DATABASE_URL: $DB_URL"

if [[ "$DB_URL" == *"postgresql+asyncpg"* ]]; then
    echo -e "   ${GREEN}✅ Using correct async driver (asyncpg)${NC}"
else
    echo -e "   ${RED}❌ Incorrect database URL format${NC}"
fi

# Step 3: Test raw asyncpg connection
echo ""
echo -e "${YELLOW}3. Testing raw asyncpg connection...${NC}"

cat > /tmp/test_asyncpg.py << 'EOF'
import asyncio
import asyncpg
import os

async def test_connection():
    # Parse DATABASE_URL
    db_url = os.getenv('DATABASE_URL', 'postgresql+asyncpg://postgres:postgres@postgres/iconextractor')
    
    # Convert to asyncpg format
    if db_url.startswith('postgresql+asyncpg://'):
        asyncpg_url = db_url.replace('postgresql+asyncpg://', 'postgresql://')
    else:
        asyncpg_url = db_url
    
    print(f"Testing connection to: {asyncpg_url}")
    
    try:
        # Test raw asyncpg connection
        conn = await asyncpg.connect(asyncpg_url)
        result = await conn.fetchval('SELECT 1')
        print(f"✅ Raw asyncpg connection successful! Result: {result}")
        await conn.close()
    except Exception as e:
        print(f"❌ Raw asyncpg connection failed: {e}")

asyncio.run(test_connection())
EOF

docker cp /tmp/test_asyncpg.py $(docker-compose ps -q api):/tmp/test_asyncpg.py
ASYNCPG_TEST=$(docker-compose exec -T api python /tmp/test_asyncpg.py 2>&1 || echo "FAILED")
echo "$ASYNCPG_TEST" | grep -E "✅|❌|Testing" | sed 's/^/   /'

# Step 4: Test SQLAlchemy connection
echo ""
echo -e "${YELLOW}4. Testing SQLAlchemy async connection...${NC}"

cat > /tmp/test_sqlalchemy.py << 'EOF'
import asyncio
import os
import sys
sys.path.append('/app')

from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

async def test_connection():
    db_url = os.getenv('DATABASE_URL', 'postgresql+asyncpg://postgres:postgres@postgres/iconextractor')
    print(f"Testing SQLAlchemy connection to: {db_url}")
    
    try:
        # Create engine with proper settings
        engine = create_async_engine(
            db_url,
            echo=True,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=10
        )
        
        # Test connection
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            value = result.scalar()
            print(f"✅ SQLAlchemy connection successful! Result: {value}")
        
        await engine.dispose()
    except Exception as e:
        print(f"❌ SQLAlchemy connection failed: {e}")
        import traceback
        traceback.print_exc()

asyncio.run(test_connection())
EOF

docker cp /tmp/test_sqlalchemy.py $(docker-compose ps -q api):/tmp/test_sqlalchemy.py
SQLALCHEMY_TEST=$(docker-compose exec -T api python /tmp/test_sqlalchemy.py 2>&1 || echo "FAILED")
echo "$SQLALCHEMY_TEST" | grep -E "✅|❌|Testing" | tail -20 | sed 's/^/   /'

# Step 5: Check health check implementation
echo ""
echo -e "${YELLOW}5. Checking health check implementation...${NC}"

# Look for the health check code
HEALTH_FILE=$(docker-compose exec -T api find /app -name "*.py" -type f -exec grep -l "health.*database" {} \; 2>/dev/null | head -1 || echo "")

if [ ! -z "$HEALTH_FILE" ]; then
    echo "   Health check file: $HEALTH_FILE"
    
    # Check the implementation
    HEALTH_CODE=$(docker-compose exec -T api grep -A 10 -B 5 "database.*health" "$HEALTH_FILE" 2>/dev/null | head -20 || echo "")
    
    if echo "$HEALTH_CODE" | grep -q "SELECT 1"; then
        echo -e "   ${YELLOW}Found SELECT 1 in health check${NC}"
        
        # Check if it's using text() wrapper
        if echo "$HEALTH_CODE" | grep -q "text.*SELECT 1"; then
            echo -e "   ${GREEN}✅ Using text() wrapper correctly${NC}"
        else
            echo -e "   ${RED}❌ Not using text() wrapper - this is the issue!${NC}"
        fi
    fi
fi

# Step 6: Fix the health check
echo ""
echo -e "${YELLOW}6. Attempting to fix health check...${NC}"

# Find and fix the health check
cat > /tmp/fix_health_check.py << 'EOF'
import os
import re

# Find health check files
for root, dirs, files in os.walk('/app'):
    for file in files:
        if file.endswith('.py'):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r') as f:
                    content = f.read()
                
                # Look for the health check with SELECT 1
                if 'SELECT 1' in content and 'health' in content.lower():
                    print(f"Found health check in: {filepath}")
                    
                    # Check if it needs fixing
                    if 'execute("SELECT 1")' in content or "execute('SELECT 1')" in content:
                        print("  ❌ Found raw SQL execution without text() wrapper")
                        
                        # Fix it
                        fixed_content = content
                        fixed_content = re.sub(
                            r'execute\((["\'"])SELECT 1\1\)',
                            r'execute(text("SELECT 1"))',
                            fixed_content
                        )
                        
                        # Add import if needed
                        if 'from sqlalchemy import text' not in fixed_content:
                            # Add import after other sqlalchemy imports
                            fixed_content = re.sub(
                                r'(from sqlalchemy[^\n]*\n)',
                                r'\1from sqlalchemy import text\n',
                                fixed_content,
                                count=1
                            )
                        
                        # Write fixed content
                        with open(filepath, 'w') as f:
                            f.write(fixed_content)
                        
                        print("  ✅ Fixed! Added text() wrapper")
                    else:
                        print("  ✅ Already using proper text() wrapper")
                        
            except Exception as e:
                pass

print("\nHealth check fix attempt complete!")
EOF

docker cp /tmp/fix_health_check.py $(docker-compose ps -q api):/tmp/fix_health_check.py
FIX_OUTPUT=$(docker-compose exec -T api python /tmp/fix_health_check.py 2>&1 || echo "Fix failed")
echo "$FIX_OUTPUT" | sed 's/^/   /'

# Step 7: Restart API and test
echo ""
echo -e "${YELLOW}7. Restarting API to apply fix...${NC}"

docker-compose restart api
echo "Waiting for API to restart..."
sleep 10

# Final test
echo ""
echo -e "${YELLOW}8. Final health check...${NC}"

HEALTH=$(curl -s http://localhost:8000/api/v1/health 2>/dev/null | python -m json.tool || echo "{}")

if echo "$HEALTH" | grep -q '"database":"healthy"'; then
    echo -e "${GREEN}✅ Database is now HEALTHY!${NC}"
else
    echo -e "${RED}❌ Database is still unhealthy${NC}"
    
    echo ""
    echo "Manual fix required. The issue is in the health check code."
    echo "Look for a line like: await conn.execute('SELECT 1')"
    echo "Change it to: await conn.execute(text('SELECT 1'))"
    echo "And add: from sqlalchemy import text"
fi

echo ""
echo "Health status:"
echo "$HEALTH" | sed 's/^/   /'

# Cleanup
rm -f /tmp/test_asyncpg.py /tmp/test_sqlalchemy.py /tmp/fix_health_check.py