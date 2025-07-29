#!/bin/bash
# Script to apply database migrations

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${YELLOW}SmartyCrop Database Migration Tool${NC}"
echo "===================================="

# Check if DATABASE_URL is set
if [ -z "$DATABASE_URL" ]; then
    echo -e "${RED}ERROR: DATABASE_URL environment variable is not set${NC}"
    echo "Please set it to your PostgreSQL connection string"
    exit 1
fi

# Function to run SQL file
run_sql() {
    local file=$1
    local description=$2
    echo -e "\n${YELLOW}Applying: ${description}${NC}"
    echo "File: $file"
    
    if psql "$DATABASE_URL" -f "$file" -v ON_ERROR_STOP=1; then
        echo -e "${GREEN}✓ Success${NC}"
    else
        echo -e "${RED}✗ Failed${NC}"
        exit 1
    fi
}

# Apply Alembic migrations
echo -e "\n${YELLOW}1. Applying Alembic migrations...${NC}"
cd api
if command -v alembic &> /dev/null; then
    alembic upgrade head
    echo -e "${GREEN}✓ Alembic migrations complete${NC}"
else
    echo -e "${YELLOW}⚠ Alembic not found. Skipping Python migrations.${NC}"
fi
cd ..

# Apply SQL migrations
echo -e "\n${YELLOW}2. Applying SQL migrations...${NC}"

# Check which migrations need to be applied
if [ -f "migrations/001_add_missing_columns.sql" ]; then
    run_sql "migrations/001_add_missing_columns.sql" "Add missing columns to points_transactions"
fi

if [ -f "migrations/005_make_mode_optional.sql" ]; then
    run_sql "migrations/005_make_mode_optional.sql" "Make extraction_jobs.mode optional"
fi

# Ask about post-deployment migrations
echo -e "\n${YELLOW}3. Post-deployment migrations (optional)${NC}"
echo "These migrations add performance enhancements but may take time on large databases."
read -p "Apply post-deployment migrations? (y/N) " -n 1 -r
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    if [ -f "migrations/post-deployment/003_partition_extraction_jobs.sql" ]; then
        run_sql "migrations/post-deployment/003_partition_extraction_jobs.sql" "Partition extraction_jobs table"
    fi
    
    if [ -f "migrations/post-deployment/004_add_cleanup_analytics.sql" ]; then
        run_sql "migrations/post-deployment/004_add_cleanup_analytics.sql" "Add analytics tables"
    fi
fi

echo -e "\n${GREEN}Migration complete!${NC}"