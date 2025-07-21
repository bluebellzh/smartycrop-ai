#!/bin/bash

# Icon Extractor Pro - Production Deployment Script
# This script deploys the application in stateless production mode

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}Icon Extractor Pro - Production Deployment${NC}"
echo "=========================================="

# Check prerequisites
check_prerequisites() {
    echo -e "${YELLOW}Checking prerequisites...${NC}"
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}Docker is not installed. Please install Docker first.${NC}"
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        echo -e "${RED}Docker Compose is not installed. Please install Docker Compose first.${NC}"
        exit 1
    fi
    
    # Check if .env.production exists
    if [ ! -f ".env.production" ]; then
        echo -e "${RED}.env.production file not found. Creating from template...${NC}"
        cp .env.example .env.production
        echo -e "${YELLOW}Please update .env.production with your production settings before continuing.${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}Prerequisites check passed!${NC}"
}

# Create necessary directories
create_directories() {
    echo -e "${YELLOW}Creating necessary directories...${NC}"
    mkdir -p storage/temp
    mkdir -p logs
    mkdir -p backups
    echo -e "${GREEN}Directories created!${NC}"
}

# Load environment variables
load_env() {
    echo -e "${YELLOW}Loading environment variables...${NC}"
    
    # Load environment variables more safely
    set -a
    source .env.production
    set +a
    
    echo -e "${GREEN}Environment loaded!${NC}"
}

# Build Docker images
build_images() {
    echo -e "${YELLOW}Building Docker images...${NC}"
    
    # Stop existing containers if running
    docker-compose -f docker-compose.production.yml down 2>/dev/null || true
    
    # Build with no cache to ensure fresh build
    docker-compose -f docker-compose.production.yml build --no-cache
    
    echo -e "${GREEN}Images built successfully!${NC}"
}

# Initialize database
init_database() {
    echo -e "${YELLOW}Initializing database...${NC}"
    
    # Start only postgres service
    docker-compose -f docker-compose.production.yml up -d postgres
    
    # Wait for postgres to be ready
    echo "Waiting for PostgreSQL to be ready..."
    sleep 10
    
    # Drop and recreate database to ensure clean state
    echo -e "${YELLOW}Recreating database for clean state...${NC}"
    docker-compose -f docker-compose.production.yml exec -T postgres psql -U postgres -c "DROP DATABASE IF EXISTS iconextractor;"
    docker-compose -f docker-compose.production.yml exec -T postgres psql -U postgres -c "CREATE DATABASE iconextractor;"
    
    # Run migrations
    docker-compose -f docker-compose.production.yml run --rm api python -m alembic upgrade head
    
    echo -e "${GREEN}Database initialized!${NC}"
}

# Start services
start_services() {
    echo -e "${YELLOW}Starting production services...${NC}"
    
    # Create network if not exists
    docker network create iconextractor_network 2>/dev/null || true
    
    # Start core services
    docker-compose -f docker-compose.production.yml up -d
    
    # Scale Celery workers
    echo -e "${YELLOW}Scaling Celery workers to ${CELERY_WORKERS:-2}...${NC}"
    docker-compose -f docker-compose.production.yml up -d --scale celery_worker=${CELERY_WORKERS:-2}
    
    # Start monitoring if enabled
    if [ "${ENABLE_MONITORING}" = "true" ]; then
        echo -e "${YELLOW}Starting monitoring services...${NC}"
        docker-compose -f docker-compose.monitoring.yml up -d
    fi
    
    echo -e "${GREEN}All services started!${NC}"
}

# Health check
health_check() {
    echo -e "${YELLOW}Performing health check...${NC}"
    
    # Wait for services to be ready
    sleep 20
    
    # Check API health
    if curl -f http://localhost:8000/api/v1/health > /dev/null 2>&1; then
        echo -e "${GREEN}API health check passed!${NC}"
    else
        echo -e "${RED}API health check failed!${NC}"
        echo "Check logs with: docker-compose -f docker-compose.production.yml logs api"
        exit 1
    fi
    
    # Check Redis
    if docker-compose -f docker-compose.production.yml exec -T redis redis-cli ping | grep -q PONG; then
        echo -e "${GREEN}Redis health check passed!${NC}"
    else
        echo -e "${RED}Redis health check failed!${NC}"
        exit 1
    fi
    
    # Check PostgreSQL
    if docker-compose -f docker-compose.production.yml exec -T postgres pg_isready -U postgres | grep -q "accepting connections"; then
        echo -e "${GREEN}PostgreSQL health check passed!${NC}"
    else
        echo -e "${RED}PostgreSQL health check failed!${NC}"
        exit 1
    fi
}

# Create initial API key
create_api_key() {
    echo -e "${YELLOW}Creating initial API key...${NC}"
    
    # Create API key
    docker-compose -f docker-compose.production.yml exec -T api python manage_api_keys.py create "production-key" --rate-limit 1000
    
    echo -e "${GREEN}API key created! Save it securely.${NC}"
}

# Show deployment info
show_info() {
    echo ""
    echo -e "${GREEN}Deployment completed successfully!${NC}"
    echo "======================================"
    echo ""
    echo "Service URLs:"
    echo "- API: http://localhost:8000"
    echo "- API Docs: http://localhost:8000/api/docs"
    echo "- Flower (Celery): http://localhost:5555"
    
    if [ "${ENABLE_MONITORING}" = "true" ]; then
        echo ""
        echo "Monitoring URLs:"
        echo "- Prometheus: http://localhost:9090"
        echo "- Grafana: http://localhost:3000 (admin/admin)"
        echo "- Alertmanager: http://localhost:9093"
    fi
    
    echo ""
    echo "Useful commands:"
    echo "- View logs: docker-compose -f docker-compose.production.yml logs -f"
    echo "- Stop services: ./stop-production.sh"
    echo "- Backup data: ./backup-production.sh"
    echo "- Update deployment: ./update-production.sh"
}

# Main execution
main() {
    check_prerequisites
    create_directories
    load_env
    build_images
    init_database
    start_services
    health_check
    
    # Only create API key on first deployment
    if [ "$1" = "--init" ]; then
        create_api_key
    fi
    
    show_info
}

# Run main function
main "$@"