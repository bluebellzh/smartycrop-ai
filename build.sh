#!/bin/bash

# Comprehensive build script for Icon Extractor
set -e

echo "=== Icon Extractor Build Script ==="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Parse arguments
CLEAN_BUILD=false
SKIP_DB=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --clean)
            CLEAN_BUILD=true
            shift
            ;;
        --skip-db)
            SKIP_DB=true
            shift
            ;;
        *)
            echo "Unknown option: $1"
            echo "Usage: $0 [--clean] [--skip-db]"
            exit 1
            ;;
    esac
done

# Clean build
if [ "$CLEAN_BUILD" = true ]; then
    echo -e "\n${YELLOW}Performing clean build...${NC}"
    docker-compose down -v
    docker system prune -f
fi

# Build images
echo -e "\n${YELLOW}Building Docker images...${NC}"

# Build custom Postgres image if Dockerfile exists
if [ -f "Dockerfile.postgres" ]; then
    echo "Building custom Postgres image..."
    docker build -f Dockerfile.postgres -t iconextractor-postgres:latest .
fi

# Build main application image
echo "Building application image..."
docker build -f Dockerfile -t iconextractor-api:latest .

# Use docker-compose to build all services
echo -e "\n${YELLOW}Building all services with docker-compose...${NC}"
docker-compose build

# Start services
echo -e "\n${YELLOW}Starting services...${NC}"
docker-compose up -d

# Wait for services to be healthy
echo -e "\n${YELLOW}Waiting for services to be healthy...${NC}"

# Wait for PostgreSQL
echo -n "Waiting for PostgreSQL... "
for i in {1..30}; do
    if docker-compose exec -T postgres pg_isready -U postgres > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC}"
        break
    fi
    sleep 1
done

# Wait for Redis
echo -n "Waiting for Redis... "
for i in {1..30}; do
    if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC}"
        break
    fi
    sleep 1
done

# Wait for API
echo -n "Waiting for API... "
for i in {1..30}; do
    if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC}"
        break
    fi
    sleep 1
done

# Initialize database (unless skipped)
if [ "$SKIP_DB" = false ]; then
    echo -e "\n${YELLOW}Initializing database...${NC}"
    # The database should be initialized automatically by the Postgres container
    # But we can verify it's set up correctly
    docker-compose exec -T postgres psql -U postgres -d iconextractor -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public';" > /dev/null 2>&1
    echo -e "${GREEN}Database initialized${NC}"
fi

# Show service status
echo -e "\n${YELLOW}Service Status:${NC}"
docker-compose ps

# Show logs tail
echo -e "\n${YELLOW}Recent logs:${NC}"
docker-compose logs --tail=10

echo -e "\n${GREEN}=== Build complete! ===${NC}"
echo ""
echo "Services are running at:"
echo "  - Frontend: http://localhost:3000"
echo "  - API: http://localhost:8000"
echo "  - API Docs: http://localhost:8000/api/docs"
echo "  - PostgreSQL: localhost:5432"
echo "  - Redis: localhost:6379"
echo "  - Flower (Celery monitoring): http://localhost:5555"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop services: docker-compose down"
echo "To rebuild: ./build.sh --clean"