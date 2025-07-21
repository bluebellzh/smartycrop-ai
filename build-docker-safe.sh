#!/bin/bash

# Safe Docker Build Script
# ========================
# Builds Docker image with better error handling

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🐳 Safe Docker Build${NC}"
echo "===================="
echo ""

# Parse command line arguments
COMPOSE_FILE="docker-compose.yml"
USE_PRODUCTION=false
BUILD_API_ONLY=false
NO_CACHE=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --production)
            USE_PRODUCTION=true
            COMPOSE_FILE="docker-compose.production.yml"
            shift
            ;;
        --api-only)
            BUILD_API_ONLY=true
            shift
            ;;
        --no-cache)
            NO_CACHE=true
            shift
            ;;
        --help)
            echo "Usage: $0 [options]"
            echo "Options:"
            echo "  --production  Use production configuration with optimized Dockerfile"
            echo "  --api-only    Build only API/worker (useful if frontend fails)"
            echo "  --no-cache    Build without using cache"
            echo "  --help        Show this help message"
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            echo "Use --help for available options"
            exit 1
            ;;
    esac
done

if [ "$USE_PRODUCTION" = true ]; then
    echo -e "${YELLOW}Using production configuration with AI model pre-loading${NC}"
    
    # For production, prefer the optimized build script
    if [ -f "./build-production-optimized.sh" ]; then
        echo -e "${BLUE}Redirecting to optimized production build script...${NC}"
        echo ""
        
        # Pass through the options
        OPTS=""
        if [ "$BUILD_API_ONLY" = true ]; then
            OPTS="$OPTS --api-only"
        fi
        if [ "$NO_CACHE" = true ]; then
            OPTS="$OPTS --no-cache"
        fi
        
        exec ./build-production-optimized.sh $OPTS
    fi
fi

# Step 1: Clean up any dangling images
echo -e "${YELLOW}🧹 Cleaning up old images...${NC}"
docker image prune -f

# Step 2: Try to pull base image first
echo -e "${YELLOW}📥 Pulling base Python image...${NC}"
docker pull python:3.11-slim || echo "Warning: Could not pull base image"

# Step 3: Build with increased timeout
echo -e "${YELLOW}🔨 Building API image...${NC}"
echo "This may take a few minutes..."

# Export build args for longer timeouts
export DOCKER_BUILDKIT=1
export COMPOSE_DOCKER_CLI_BUILD=1

# Determine what to build
BUILD_SERVICES="api"
if [ "$BUILD_API_ONLY" = true ]; then
    BUILD_SERVICES="api worker"
fi

BUILD_ARGS=""
if [ "$NO_CACHE" = true ]; then
    BUILD_ARGS="--no-cache"
fi

# Build with compose
if docker-compose -f $COMPOSE_FILE build $BUILD_ARGS \
    --build-arg PIP_TIMEOUT=600 \
    --build-arg PIP_RETRIES=5 \
    $BUILD_SERVICES; then
    echo -e "${GREEN}✅ Build successful!${NC}"
else
    echo -e "${RED}❌ Build failed${NC}"
    echo ""
    echo "Troubleshooting tips:"
    echo "1. Check your internet connection"
    echo "2. Try running: docker system prune -a (warning: removes all unused images)"
    echo "3. Check if you have enough disk space"
    echo "4. Try building with --no-cache flag: $0 --no-cache"
    echo "5. For production build: $0 --production"
    echo "6. Build only API: $0 --api-only"
    exit 1
fi

# Step 4: Verify the image
echo -e "${YELLOW}🔍 Verifying build...${NC}"

# Get image name
IMAGE_NAME=$(docker-compose -f $COMPOSE_FILE config | grep -A2 "api:" | grep "image:" | awk '{print $2}' || echo "iconextractor_api")

if [ -z "$IMAGE_NAME" ]; then
    IMAGE_NAME="iconextractor-api"
fi

# Check if image exists
if docker image inspect $IMAGE_NAME >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Image verified: $IMAGE_NAME${NC}"
    
    # Show image size
    SIZE=$(docker image inspect $IMAGE_NAME --format='{{.Size}}' | awk '{print $1/1024/1024 " MB"}')
    echo -e "   Size: $SIZE"
else
    echo -e "${YELLOW}⚠️  Could not verify image${NC}"
fi

echo ""
echo -e "${GREEN}✨ Build complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Start services: docker-compose up -d"
echo "2. Check logs: docker-compose logs -f"
echo ""

# Optional: Show package versions that were installed
if [ "$2" == "--show-packages" ]; then
    echo -e "${BLUE}📦 Checking installed packages...${NC}"
    docker-compose -f $COMPOSE_FILE run --rm api pip list | grep -E "(click|celery|uvicorn|numpy|opencv|rembg)"
fi