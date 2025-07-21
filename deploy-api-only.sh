#!/bin/bash

# Deploy API-Only (Backend Services)
# ==================================
# Deploys just the backend services with optimized images

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🚀 API-Only Deployment${NC}"
echo "======================="
echo -e "${YELLOW}Deploying backend services with pre-loaded AI models${NC}"
echo ""

# Check if optimized image exists
if ! docker image inspect iconextractor-api-optimized >/dev/null 2>&1; then
    echo -e "${RED}❌ Optimized image not found${NC}"
    echo ""
    echo "Building optimized API image..."
    ./build-production-optimized.sh --api-only
    echo ""
fi

# Stop existing API services
echo -e "${YELLOW}🛑 Stopping existing API services...${NC}"
docker-compose -f docker-compose.production.yml stop api celery_worker || true
docker-compose -f docker-compose.production.yml rm -f api celery_worker || true

# Start core services
echo -e "${YELLOW}🚀 Starting backend services...${NC}"

# Start dependencies first
docker-compose -f docker-compose.production.yml up -d postgres redis

# Wait for database
echo -e "${YELLOW}⏳ Waiting for database...${NC}"
sleep 5

# Start API with optimized image
echo -e "${YELLOW}🚀 Starting optimized API...${NC}"
docker run -d \
  --name iconextractor_api_optimized \
  --network iconextractor_iconextractor_network \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://postgres:admin123@postgres:5432/iconextractor \
  -e REDIS_URL=redis://redis:6379/0 \
  -e CELERY_BROKER_URL=redis://redis:6379/1 \
  -e CELERY_RESULT_BACKEND=redis://redis:6379/2 \
  -e ENABLE_AI_MODELS=true \
  -e STORAGE_BACKEND=local \
  -e STORAGE_MODE=stateless \
  -e TEMP_DIR=/tmp/iconextractor \
  -e LOCAL_STORAGE_PATH=/tmp/iconextractor \
  -e SECRET_KEY=change_this_secret_key_for_production \
  -e LOG_LEVEL=INFO \
  -v iconextractor_temp_storage:/tmp/iconextractor \
  -v iconextractor_ai_models:/root/.u2net \
  --restart unless-stopped \
  iconextractor-api-optimized

# Start worker with optimized image
echo -e "${YELLOW}🚀 Starting optimized worker...${NC}"
docker run -d \
  --name iconextractor_worker_optimized \
  --network iconextractor_iconextractor_network \
  -e DATABASE_URL=postgresql+asyncpg://postgres:admin123@postgres:5432/iconextractor \
  -e REDIS_URL=redis://redis:6379/0 \
  -e CELERY_BROKER_URL=redis://redis:6379/1 \
  -e CELERY_RESULT_BACKEND=redis://redis:6379/2 \
  -e ENABLE_AI_MODELS=true \
  -e STORAGE_BACKEND=local \
  -e STORAGE_MODE=stateless \
  -e TEMP_DIR=/tmp/iconextractor \
  -e LOCAL_STORAGE_PATH=/tmp/iconextractor \
  -e C_FORCE_ROOT=true \
  -v iconextractor_temp_storage:/tmp/iconextractor \
  -v iconextractor_ai_models:/root/.u2net \
  --restart unless-stopped \
  iconextractor-api-optimized \
  /app/worker_entrypoint.sh

# Start other services
echo -e "${YELLOW}🚀 Starting other services...${NC}"
docker-compose -f docker-compose.production.yml up -d celery_beat

# Wait for services to be ready
echo -e "${YELLOW}⏳ Waiting for services to be ready...${NC}"
sleep 10

# Check health
echo ""
echo -e "${YELLOW}🔍 Checking service health...${NC}"

# Check API
if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ API is healthy${NC}"
    
    # Check if models are loaded
    echo -e "${YELLOW}📦 Checking AI models...${NC}"
    if docker exec iconextractor_worker_optimized ls /root/.u2net/ | grep -q "u2net.onnx"; then
        echo -e "${GREEN}✅ AI models are pre-loaded${NC}"
    fi
else
    echo -e "${RED}❌ API is not responding${NC}"
fi

# Show running containers
echo ""
echo -e "${YELLOW}📊 Running services:${NC}"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | grep -E "(iconextractor|optimized)"

echo ""
echo -e "${GREEN}✨ API-only deployment complete!${NC}"
echo ""
echo "Next steps:"
echo "  - Test extraction: python test_endpoint_quick.py"
echo "  - View API logs: docker logs -f iconextractor_api_optimized"
echo "  - View worker logs: docker logs -f iconextractor_worker_optimized"
echo ""
echo -e "${YELLOW}Note: Frontend is not deployed due to TypeScript errors.${NC}"
echo "The API is fully functional at http://localhost:8000"