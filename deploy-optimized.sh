#!/bin/bash

# Optimized Deployment Script
# ===========================
# Easy deployment with pre-loaded AI models

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

# Default values
ACTION="deploy"
COMPOSE_FILE="docker-compose.production.yml"
BUILD_FIRST=false
RESTART_ONLY=false

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --build)
            BUILD_FIRST=true
            shift
            ;;
        --restart)
            RESTART_ONLY=true
            shift
            ;;
        --dev)
            COMPOSE_FILE="docker-compose.yml"
            shift
            ;;
        --status)
            ACTION="status"
            shift
            ;;
        --logs)
            ACTION="logs"
            shift
            ;;
        --stop)
            ACTION="stop"
            shift
            ;;
        --help)
            echo "Usage: $0 [options]"
            echo ""
            echo "Deployment options:"
            echo "  --build       Build images before deploying"
            echo "  --restart     Just restart services (no rebuild)"
            echo "  --dev         Use development configuration"
            echo ""
            echo "Management options:"
            echo "  --status      Show service status"
            echo "  --logs        Show service logs"
            echo "  --stop        Stop all services"
            echo "  --help        Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0                    # Deploy with existing images"
            echo "  $0 --build            # Build and deploy"
            echo "  $0 --build --dev      # Build and deploy dev environment"
            echo "  $0 --restart          # Restart services"
            echo "  $0 --status           # Check service status"
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            echo "Use --help for available options"
            exit 1
            ;;
    esac
done

# Function to check if services are healthy
check_health() {
    echo -e "${YELLOW}🔍 Checking service health...${NC}"
    
    # Check API health
    if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
        echo -e "${GREEN}✅ API is healthy${NC}"
    else
        echo -e "${RED}❌ API is not responding${NC}"
    fi
    
    # Check worker status
    WORKER_STATUS=$(docker-compose -f $COMPOSE_FILE ps celery_worker 2>/dev/null | grep "Up" || echo "")
    if [ -n "$WORKER_STATUS" ]; then
        echo -e "${GREEN}✅ Worker is running${NC}"
    else
        echo -e "${RED}❌ Worker is not running${NC}"
    fi
}

# Main logic
case $ACTION in
    deploy)
        echo -e "${BLUE}🚀 Deploying Icon Extractor${NC}"
        echo "================================"
        
        if [ "$COMPOSE_FILE" = "docker-compose.production.yml" ]; then
            echo -e "${YELLOW}Using production configuration with optimized images${NC}"
        else
            echo -e "${YELLOW}Using development configuration${NC}"
        fi
        echo ""
        
        # Build if requested
        if [ "$BUILD_FIRST" = true ]; then
            echo -e "${YELLOW}🔨 Building images...${NC}"
            if [ "$COMPOSE_FILE" = "docker-compose.production.yml" ]; then
                # Use optimized build for production
                ./build-production-optimized.sh --api-only
            else
                ./build-docker-safe.sh
            fi
            echo ""
        fi
        
        # Stop existing services
        if [ "$RESTART_ONLY" = false ]; then
            echo -e "${YELLOW}🛑 Stopping existing services...${NC}"
            docker-compose -f $COMPOSE_FILE down
            echo ""
        fi
        
        # Start services
        echo -e "${YELLOW}🚀 Starting services...${NC}"
        docker-compose -f $COMPOSE_FILE up -d
        
        # Wait for services to be ready
        echo ""
        echo -e "${YELLOW}⏳ Waiting for services to be ready...${NC}"
        sleep 10
        
        # Check health
        echo ""
        check_health
        
        echo ""
        echo -e "${GREEN}✨ Deployment complete!${NC}"
        echo ""
        echo "Next steps:"
        echo "  - View logs: $0 --logs"
        echo "  - Check status: $0 --status"
        echo "  - Test endpoint: python test_endpoint_quick.py"
        ;;
        
    status)
        echo -e "${BLUE}📊 Service Status${NC}"
        echo "=================="
        echo ""
        
        # Show running containers
        docker-compose -f $COMPOSE_FILE ps
        
        echo ""
        check_health
        
        # Show image info
        echo ""
        echo -e "${YELLOW}📦 Image Information:${NC}"
        if docker image inspect iconextractor-api-optimized >/dev/null 2>&1; then
            SIZE=$(docker image inspect iconextractor-api-optimized --format='{{.Size}}' | awk '{print $1/1024/1024}')
            echo -e "  Optimized API image: ${SIZE:.0f}MB"
            
            # Check if models are pre-loaded
            if docker run --rm iconextractor-api-optimized ls /root/.u2net/ 2>/dev/null | grep -q "u2net.onnx"; then
                echo -e "  ${GREEN}✅ AI models pre-loaded${NC}"
            else
                echo -e "  ${YELLOW}⚠️  AI models not pre-loaded${NC}"
            fi
        fi
        ;;
        
    logs)
        echo -e "${BLUE}📄 Service Logs${NC}"
        echo "================"
        echo ""
        echo "Showing logs (Ctrl+C to exit)..."
        echo ""
        docker-compose -f $COMPOSE_FILE logs -f --tail=100
        ;;
        
    stop)
        echo -e "${BLUE}🛑 Stopping Services${NC}"
        echo "===================="
        echo ""
        docker-compose -f $COMPOSE_FILE down
        echo ""
        echo -e "${GREEN}✅ All services stopped${NC}"
        ;;
esac