#!/bin/bash

# Icon Extractor Pro - Production Restore Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check arguments
if [ $# -eq 0 ]; then
    echo -e "${RED}Usage: $0 <backup_name>${NC}"
    echo "Example: $0 iconextractor_backup_20240115_120000"
    exit 1
fi

BACKUP_NAME=$1
BACKUP_DIR="./backups"

echo -e "${GREEN}Icon Extractor Pro - Production Restore${NC}"
echo "======================================="
echo -e "${YELLOW}Restoring from backup: ${BACKUP_NAME}${NC}"

# Verify backup files exist
verify_backup() {
    echo -e "${YELLOW}Verifying backup files...${NC}"
    
    if [ ! -f "${BACKUP_DIR}/${BACKUP_NAME}_postgres.sql.gz" ]; then
        echo -e "${RED}PostgreSQL backup not found!${NC}"
        exit 1
    fi
    
    if [ ! -f "${BACKUP_DIR}/${BACKUP_NAME}_redis.rdb" ]; then
        echo -e "${RED}Redis backup not found!${NC}"
        exit 1
    fi
    
    if [ ! -f "${BACKUP_DIR}/${BACKUP_NAME}_config.tar.gz" ]; then
        echo -e "${YELLOW}Warning: Configuration backup not found${NC}"
    fi
    
    echo -e "${GREEN}Backup files verified!${NC}"
}

# Load environment
load_env() {
    if [ -f ".env.production" ]; then
        set -a
        source .env.production
        set +a
    fi
}

# Restore configuration
restore_config() {
    if [ -f "${BACKUP_DIR}/${BACKUP_NAME}_config.tar.gz" ]; then
        echo -e "${YELLOW}Restoring configuration...${NC}"
        
        # Extract config backup
        tar -xzf "${BACKUP_DIR}/${BACKUP_NAME}_config.tar.gz" -C "${BACKUP_DIR}"
        
        # Prompt before overwriting
        echo -e "${YELLOW}Restore configuration files? This will overwrite existing config. (y/N)${NC}"
        read -r response
        
        if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
            cp "${BACKUP_DIR}/${BACKUP_NAME}_config/.env.production" . 2>/dev/null || true
            cp -r "${BACKUP_DIR}/${BACKUP_NAME}_config/alerts" . 2>/dev/null || true
            cp "${BACKUP_DIR}/${BACKUP_NAME}_config/prometheus.yml" . 2>/dev/null || true
            cp "${BACKUP_DIR}/${BACKUP_NAME}_config/grafana-dashboard.json" . 2>/dev/null || true
            echo -e "${GREEN}Configuration restored!${NC}"
        else
            echo -e "${YELLOW}Skipping configuration restore${NC}"
        fi
        
        # Clean up
        rm -rf "${BACKUP_DIR}/${BACKUP_NAME}_config"
    fi
}

# Start required services
start_services() {
    echo -e "${YELLOW}Starting required services...${NC}"
    
    # Start only postgres and redis for restore
    docker-compose -f docker-compose.production.yml up -d postgres redis
    
    # Wait for services to be ready
    echo "Waiting for services to be ready..."
    sleep 10
    
    echo -e "${GREEN}Services started!${NC}"
}

# Restore PostgreSQL database
restore_database() {
    echo -e "${YELLOW}Restoring PostgreSQL database...${NC}"
    
    # Drop existing database and recreate
    docker-compose -f docker-compose.production.yml exec -T postgres \
        psql -U ${DB_USER:-postgres} -c "DROP DATABASE IF EXISTS ${DB_NAME:-iconextractor};"
    
    docker-compose -f docker-compose.production.yml exec -T postgres \
        psql -U ${DB_USER:-postgres} -c "CREATE DATABASE ${DB_NAME:-iconextractor};"
    
    # Restore from backup
    gunzip -c "${BACKUP_DIR}/${BACKUP_NAME}_postgres.sql.gz" | \
        docker-compose -f docker-compose.production.yml exec -T postgres \
        psql -U ${DB_USER:-postgres} ${DB_NAME:-iconextractor}
    
    echo -e "${GREEN}Database restored!${NC}"
}

# Restore Redis data
restore_redis() {
    echo -e "${YELLOW}Restoring Redis data...${NC}"
    
    # Stop Redis to replace dump file
    docker-compose -f docker-compose.production.yml stop redis
    
    # Copy backup file to Redis volume
    docker-compose -f docker-compose.production.yml cp \
        "${BACKUP_DIR}/${BACKUP_NAME}_redis.rdb" redis:/data/dump.rdb
    
    # Start Redis
    docker-compose -f docker-compose.production.yml start redis
    
    # Wait for Redis to load data
    sleep 5
    
    echo -e "${GREEN}Redis data restored!${NC}"
}

# Verify restoration
verify_restore() {
    echo -e "${YELLOW}Verifying restoration...${NC}"
    
    # Check PostgreSQL
    if docker-compose -f docker-compose.production.yml exec -T postgres \
        pg_isready -U ${DB_USER:-postgres} >/dev/null 2>&1; then
        echo -e "${GREEN}PostgreSQL: OK${NC}"
    else
        echo -e "${RED}PostgreSQL: FAILED${NC}"
        exit 1
    fi
    
    # Check Redis
    if docker-compose -f docker-compose.production.yml exec -T redis \
        redis-cli ping | grep -q PONG; then
        echo -e "${GREEN}Redis: OK${NC}"
    else
        echo -e "${RED}Redis: FAILED${NC}"
        exit 1
    fi
    
    # Check table count in database
    table_count=$(docker-compose -f docker-compose.production.yml exec -T postgres \
        psql -U ${DB_USER:-postgres} ${DB_NAME:-iconextractor} -t -c \
        "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';")
    
    echo -e "${GREEN}Database tables: ${table_count}${NC}"
}

# Main execution
main() {
    verify_backup
    
    echo ""
    echo -e "${RED}WARNING: This will restore the database and Redis data from backup.${NC}"
    echo -e "${RED}All current data will be lost!${NC}"
    echo -e "${YELLOW}Continue? (y/N)${NC}"
    read -r response
    
    if [[ ! "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        echo "Restore cancelled."
        exit 0
    fi
    
    load_env
    restore_config
    start_services
    restore_database
    restore_redis
    verify_restore
    
    echo ""
    echo -e "${GREEN}Restore completed successfully!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Review the restored configuration"
    echo "2. Start all services: ./deploy-production.sh"
    echo "3. Verify application functionality"
}

# Run main function
main