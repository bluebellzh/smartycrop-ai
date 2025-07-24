#!/bin/bash

# Database initialization script
# This script helps initialize or migrate the database

set -e

echo "=== Database Initialization Script ==="

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
DB_HOST="${DB_HOST:-localhost}"
DB_PORT="${DB_PORT:-5432}"
DB_USER="${DB_USER:-postgres}"
DB_PASS="${DB_PASS:-postgres}"
DB_NAME="${DB_NAME:-iconextractor}"

# Check if running in Docker
if [ -f /.dockerenv ]; then
    DB_HOST="postgres"
fi

echo "Database connection: $DB_USER@$DB_HOST:$DB_PORT/$DB_NAME"

# Function to run SQL file
run_sql() {
    local sql_file=$1
    local description=$2
    
    echo -n "Running $description... "
    
    if PGPASSWORD=$DB_PASS psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -f $sql_file -v ON_ERROR_STOP=1 > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC}"
        return 0
    else
        echo -e "${RED}✗${NC}"
        return 1
    fi
}

# Check if database exists
echo -n "Checking if database exists... "
if PGPASSWORD=$DB_PASS psql -h $DB_HOST -p $DB_PORT -U $DB_USER -lqt | cut -d \| -f 1 | grep -qw $DB_NAME; then
    echo -e "${GREEN}✓${NC}"
    DB_EXISTS=true
else
    echo -e "${YELLOW}Database does not exist${NC}"
    DB_EXISTS=false
    
    # Create database
    echo -n "Creating database... "
    if PGPASSWORD=$DB_PASS psql -h $DB_HOST -p $DB_PORT -U $DB_USER -c "CREATE DATABASE $DB_NAME;" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC}"
    else
        echo -e "${RED}✗${NC}"
        exit 1
    fi
fi

# Run initialization scripts
echo -e "\n${YELLOW}Running initialization scripts...${NC}"

# Main schema
if run_sql "init-db-v3.sql" "main schema"; then
    echo "Main schema initialized successfully"
else
    echo "Warning: Main schema might already exist"
fi

# Migrations
echo -e "\n${YELLOW}Running migrations...${NC}"

for migration in migrations/*.sql; do
    if [ -f "$migration" ]; then
        run_sql "$migration" "$(basename $migration)"
    fi
done

# Verify tables exist
echo -e "\n${YELLOW}Verifying database tables...${NC}"

TABLES=(
    "users"
    "points_transactions"
    "payments"
    "subscriptions"
    "extraction_jobs"
    "api_keys"
)

for table in "${TABLES[@]}"; do
    echo -n "Checking table '$table'... "
    if PGPASSWORD=$DB_PASS psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -c "SELECT 1 FROM $table LIMIT 0;" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC}"
    else
        echo -e "${RED}✗${NC}"
    fi
done

# Check for required columns in problematic tables
echo -e "\n${YELLOW}Verifying required columns...${NC}"

echo -n "Checking points_transactions columns... "
MISSING_COLS=$(PGPASSWORD=$DB_PASS psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -t -c "
    SELECT string_agg(col, ', ')
    FROM (
        VALUES ('reference_type'), ('reference_id'), ('payment_amount'), 
               ('currency'), ('stripe_payment_intent_id'), ('transaction_metadata')
    ) AS required(col)
    WHERE NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'points_transactions' 
        AND column_name = col
    );
")

if [ -z "$MISSING_COLS" ] || [ "$MISSING_COLS" = " " ]; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC} Missing: $MISSING_COLS"
fi

echo -n "Checking subscriptions columns... "
MISSING_COLS=$(PGPASSWORD=$DB_PASS psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -t -c "
    SELECT string_agg(col, ', ')
    FROM (
        VALUES ('plan_id'), ('points_per_period'), ('points_remaining')
    ) AS required(col)
    WHERE NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'subscriptions' 
        AND column_name = col
    );
")

if [ -z "$MISSING_COLS" ] || [ "$MISSING_COLS" = " " ]; then
    echo -e "${GREEN}✓${NC}"
else
    echo -e "${RED}✗${NC} Missing: $MISSING_COLS"
fi

echo -e "\n${GREEN}=== Database initialization complete ===${NC}"