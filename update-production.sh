#!/bin/bash

# Icon Extractor Pro - Production Update Script
# Zero-downtime deployment with rolling updates

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}Icon Extractor Pro - Production Update${NC}"
echo "======================================"

# Configuration
HEALTH_CHECK_RETRIES=30
HEALTH_CHECK_DELAY=2

# Load environment
load_env() {
    if [ -f ".env.production" ]; then
        set -a
        source .env.production
        set +a
    fi
}

# Check if services are running
check_services() {
    echo -e "${YELLOW}Checking current services...${NC}"
    
    if ! docker-compose -f docker-compose.production.yml ps | grep -q "Up"; then
        echo -e "${RED}No services are running. Please use deploy-production.sh for initial deployment.${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}Services are running!${NC}"
}

# Create backup before update
create_backup() {
    echo -e "${YELLOW}Creating pre-update backup...${NC}"
    
    if [ -f "./backup-production.sh" ]; then
        ./backup-production.sh
        echo -e "${GREEN}Backup created!${NC}"
    else
        echo -e "${YELLOW}Warning: Backup script not found. Skipping backup.${NC}"
    fi
}

# Pull latest code
pull_latest() {
    echo -e "${YELLOW}Pulling latest code...${NC}"
    
    # Check for uncommitted changes
    if [ -n "$(git status --porcelain)" ]; then
        echo -e "${YELLOW}Warning: Uncommitted changes detected${NC}"
        echo -e "${YELLOW}Stash changes? (y/N)${NC}"
        read -r response
        
        if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
            git stash push -m "Pre-update stash $(date +%Y%m%d_%H%M%S)"
            echo -e "${GREEN}Changes stashed!${NC}"
        fi
    fi
    
    # Pull latest changes
    git pull origin main || {
        echo -e "${RED}Failed to pull latest code. Please resolve conflicts manually.${NC}"
        exit 1
    }
    
    echo -e "${GREEN}Code updated!${NC}"
}

# Build new images
build_images() {
    echo -e "${YELLOW}Building new Docker images...${NC}"
    
    docker-compose -f docker-compose.production.yml build --no-cache api celery_worker
    
    echo -e "${GREEN}Images built!${NC}"
}

# Run database migrations
run_migrations() {
    echo -e "${YELLOW}Running database migrations...${NC}"
    
    docker-compose -f docker-compose.production.yml run --rm api \
        python -m alembic upgrade head
    
    echo -e "${GREEN}Migrations completed!${NC}"
}

# Update Celery workers (rolling update)
update_workers() {
    echo -e "${YELLOW}Updating Celery workers...${NC}"
    
    # Scale down workers gradually
    current_workers=$(docker-compose -f docker-compose.production.yml ps -q celery_worker | wc -l)
    
    if [ "$current_workers" -gt 1 ]; then
        # Rolling update for multiple workers
        for i in $(seq 1 $current_workers); do
            echo "Updating worker $i/$current_workers..."
            
            # Stop one worker
            docker-compose -f docker-compose.production.yml stop celery_worker
            
            # Start with new image
            docker-compose -f docker-compose.production.yml up -d --scale celery_worker=$i celery_worker
            
            # Wait for health
            sleep 5
        done
        
        # Scale back to original count
        docker-compose -f docker-compose.production.yml up -d --scale celery_worker=$current_workers celery_worker
    else
        # Simple restart for single worker
        docker-compose -f docker-compose.production.yml restart celery_worker
    fi
    
    echo -e "${GREEN}Workers updated!${NC}"
}

# Update API service (rolling update)
update_api() {
    echo -e "${YELLOW}Updating API service...${NC}"
    
    # Start new API container
    docker-compose -f docker-compose.production.yml up -d --no-deps --scale api=2 api
    
    # Wait for new container to be healthy
    echo "Waiting for new API container to be healthy..."
    for i in $(seq 1 $HEALTH_CHECK_RETRIES); do
        if docker-compose -f docker-compose.production.yml exec -T api curl -f http://localhost:8000/health >/dev/null 2>&1; then
            echo -e "${GREEN}New API container is healthy!${NC}"
            break
        fi
        
        if [ $i -eq $HEALTH_CHECK_RETRIES ]; then
            echo -e "${RED}New API container failed health check!${NC}"
            # Rollback
            docker-compose -f docker-compose.production.yml up -d --no-deps --scale api=1 api
            exit 1
        fi
        
        sleep $HEALTH_CHECK_DELAY
    done
    
    # Remove old container
    docker-compose -f docker-compose.production.yml up -d --no-deps --scale api=1 api
    
    echo -e "${GREEN}API service updated!${NC}"
}

# Update other services
update_other_services() {
    echo -e "${YELLOW}Updating other services...${NC}"
    
    # Update Celery Beat
    docker-compose -f docker-compose.production.yml up -d --no-deps celery_beat
    
    # Update Flower
    docker-compose -f docker-compose.production.yml up -d --no-deps flower
    
    # Update cleanup service
    docker-compose -f docker-compose.production.yml up -d --no-deps cleanup
    
    # Update Nginx
    docker-compose -f docker-compose.production.yml up -d --no-deps nginx
    
    echo -e "${GREEN}Other services updated!${NC}"
}

# Update monitoring stack
update_monitoring() {
    if [ "${ENABLE_MONITORING}" = "true" ]; then
        echo -e "${YELLOW}Updating monitoring services...${NC}"
        
        docker-compose -f docker-compose.monitoring.yml pull
        docker-compose -f docker-compose.monitoring.yml up -d
        
        echo -e "${GREEN}Monitoring services updated!${NC}"
    fi
}

# Clean up old images
cleanup() {
    echo -e "${YELLOW}Cleaning up old images...${NC}"
    
    docker image prune -f
    
    echo -e "${GREEN}Cleanup completed!${NC}"
}

# Verify update
verify_update() {
    echo -e "${YELLOW}Verifying update...${NC}"
    
    # Check API health
    if ! curl -f http://localhost:8000/health >/dev/null 2>&1; then
        echo -e "${RED}API health check failed!${NC}"
        exit 1
    fi
    
    # Check all services are running
    if docker-compose -f docker-compose.production.yml ps | grep -q "Exit"; then
        echo -e "${RED}Some services have exited!${NC}"
        docker-compose -f docker-compose.production.yml ps
        exit 1
    fi
    
    echo -e "${GREEN}Update verified successfully!${NC}"
}

# Show update summary
show_summary() {
    echo ""
    echo -e "${GREEN}Update completed successfully!${NC}"
    echo "================================="
    echo ""
    
    # Get version info
    if [ -f "api/app/__init__.py" ]; then
        VERSION=$(grep "__version__" api/app/__init__.py | cut -d'"' -f2 || echo "unknown")
        echo "Version: $VERSION"
    fi
    
    # Show running services
    echo ""
    echo "Running services:"
    docker-compose -f docker-compose.production.yml ps --format "table {{.Name}}\t{{.Status}}"
    
    echo ""
    echo "Post-update checklist:"
    echo "1. ✓ Test API endpoints"
    echo "2. ✓ Verify job processing"
    echo "3. ✓ Check monitoring dashboards"
    echo "4. ✓ Review logs for errors"
}

# Main execution
main() {
    load_env
    check_services
    
    echo ""
    echo -e "${YELLOW}This will update the production deployment with zero downtime.${NC}"
    echo -e "${YELLOW}Continue? (y/N)${NC}"
    read -r response
    
    if [[ ! "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        echo "Update cancelled."
        exit 0
    fi
    
    create_backup
    pull_latest
    build_images
    run_migrations
    update_workers
    update_api
    update_other_services
    update_monitoring
    cleanup
    verify_update
    show_summary
}

# Run main function
main