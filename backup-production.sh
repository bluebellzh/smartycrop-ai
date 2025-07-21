#!/bin/bash

# Icon Extractor Pro - Production Backup Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Configuration
BACKUP_DIR="./backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="iconextractor_backup_${TIMESTAMP}"

echo -e "${GREEN}Icon Extractor Pro - Production Backup${NC}"
echo "======================================"

# Create backup directory
mkdir -p "${BACKUP_DIR}"

# Load environment
if [ -f ".env.production" ]; then
    set -a
    source .env.production
    set +a
fi

# Backup database
backup_database() {
    echo -e "${YELLOW}Backing up PostgreSQL database...${NC}"
    
    docker-compose -f docker-compose.production.yml exec -T postgres \
        pg_dump -U ${DB_USER:-postgres} ${DB_NAME:-iconextractor} \
        > "${BACKUP_DIR}/${BACKUP_NAME}_postgres.sql"
    
    # Compress the backup
    gzip "${BACKUP_DIR}/${BACKUP_NAME}_postgres.sql"
    
    echo -e "${GREEN}Database backup completed!${NC}"
}

# Backup Redis
backup_redis() {
    echo -e "${YELLOW}Backing up Redis data...${NC}"
    
    # Trigger Redis backup
    docker-compose -f docker-compose.production.yml exec -T redis \
        redis-cli BGSAVE
    
    # Wait for backup to complete
    sleep 5
    
    # Copy Redis dump
    docker-compose -f docker-compose.production.yml cp \
        redis:/data/dump.rdb "${BACKUP_DIR}/${BACKUP_NAME}_redis.rdb"
    
    echo -e "${GREEN}Redis backup completed!${NC}"
}

# Backup API keys and configuration
backup_config() {
    echo -e "${YELLOW}Backing up configuration...${NC}"
    
    # Create config backup directory
    mkdir -p "${BACKUP_DIR}/${BACKUP_NAME}_config"
    
    # Copy important config files
    cp .env.production "${BACKUP_DIR}/${BACKUP_NAME}_config/" 2>/dev/null || true
    cp -r alerts "${BACKUP_DIR}/${BACKUP_NAME}_config/" 2>/dev/null || true
    cp prometheus.yml "${BACKUP_DIR}/${BACKUP_NAME}_config/" 2>/dev/null || true
    cp grafana-dashboard.json "${BACKUP_DIR}/${BACKUP_NAME}_config/" 2>/dev/null || true
    
    # Tar the config backup
    tar -czf "${BACKUP_DIR}/${BACKUP_NAME}_config.tar.gz" \
        -C "${BACKUP_DIR}" "${BACKUP_NAME}_config"
    
    # Remove uncompressed directory
    rm -rf "${BACKUP_DIR}/${BACKUP_NAME}_config"
    
    echo -e "${GREEN}Configuration backup completed!${NC}"
}

# Export metrics (optional)
backup_metrics() {
    if [ "${ENABLE_MONITORING}" = "true" ]; then
        echo -e "${YELLOW}Exporting Prometheus metrics...${NC}"
        
        # Create metrics export using Prometheus API
        curl -s "http://localhost:9090/api/v1/query?query=up" \
            > "${BACKUP_DIR}/${BACKUP_NAME}_metrics.json"
        
        echo -e "${GREEN}Metrics export completed!${NC}"
    fi
}

# Create backup summary
create_summary() {
    echo -e "${YELLOW}Creating backup summary...${NC}"
    
    cat > "${BACKUP_DIR}/${BACKUP_NAME}_summary.txt" <<EOF
Icon Extractor Pro Backup Summary
=================================
Timestamp: ${TIMESTAMP}
Backup Name: ${BACKUP_NAME}

Files included:
- ${BACKUP_NAME}_postgres.sql.gz (PostgreSQL database)
- ${BACKUP_NAME}_redis.rdb (Redis data)
- ${BACKUP_NAME}_config.tar.gz (Configuration files)
$([ "${ENABLE_MONITORING}" = "true" ] && echo "- ${BACKUP_NAME}_metrics.json (Prometheus metrics)")

Restore instructions:
1. Stop production services: ./stop-production.sh
2. Run restore script: ./restore-production.sh ${BACKUP_NAME}
3. Start production services: ./deploy-production.sh

Notes:
- Keep this backup in a secure location
- Test restore procedures regularly
- Verify backup integrity
EOF
    
    echo -e "${GREEN}Backup summary created!${NC}"
}

# Upload to cloud storage (optional)
upload_backup() {
    if [ -n "${BACKUP_S3_BUCKET}" ]; then
        echo -e "${YELLOW}Uploading backup to S3...${NC}"
        
        # Use AWS CLI to upload
        aws s3 cp "${BACKUP_DIR}/${BACKUP_NAME}_postgres.sql.gz" \
            "s3://${BACKUP_S3_BUCKET}/backups/${BACKUP_NAME}/"
        aws s3 cp "${BACKUP_DIR}/${BACKUP_NAME}_redis.rdb" \
            "s3://${BACKUP_S3_BUCKET}/backups/${BACKUP_NAME}/"
        aws s3 cp "${BACKUP_DIR}/${BACKUP_NAME}_config.tar.gz" \
            "s3://${BACKUP_S3_BUCKET}/backups/${BACKUP_NAME}/"
        aws s3 cp "${BACKUP_DIR}/${BACKUP_NAME}_summary.txt" \
            "s3://${BACKUP_S3_BUCKET}/backups/${BACKUP_NAME}/"
        
        echo -e "${GREEN}Backup uploaded to S3!${NC}"
    fi
}

# Clean old backups
clean_old_backups() {
    echo -e "${YELLOW}Cleaning old backups...${NC}"
    
    # Keep only last 7 backups
    cd "${BACKUP_DIR}"
    ls -t | grep "iconextractor_backup_" | tail -n +8 | xargs -r rm -rf
    cd ..
    
    echo -e "${GREEN}Old backups cleaned!${NC}"
}

# Main execution
main() {
    echo -e "${YELLOW}Starting backup process...${NC}"
    
    # Perform backups
    backup_database
    backup_redis
    backup_config
    backup_metrics
    
    # Create summary
    create_summary
    
    # Optional cloud upload
    upload_backup
    
    # Clean old backups
    clean_old_backups
    
    echo ""
    echo -e "${GREEN}Backup completed successfully!${NC}"
    echo "Backup location: ${BACKUP_DIR}/${BACKUP_NAME}_*"
    echo ""
    
    # Show backup sizes
    echo "Backup sizes:"
    ls -lh "${BACKUP_DIR}/${BACKUP_NAME}"* | awk '{print $9 ": " $5}'
}

# Run main function
main