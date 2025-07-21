#!/bin/bash

# Safe Docker Build Script - Improved
# ===================================
# Builds Docker image with better error handling and Docker daemon check

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🐳 Safe Docker Build - Improved${NC}"
echo "================================="
echo ""

# Function to check if Docker daemon is running
check_docker() {
    if ! docker info >/dev/null 2>&1; then
        return 1
    fi
    return 0
}

# Function to wait for Docker to be ready
wait_for_docker() {
    echo -e "${YELLOW}⏳ Waiting for Docker to be ready...${NC}"
    
    local max_attempts=30
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if check_docker; then
            echo -e "${GREEN}✅ Docker is ready!${NC}"
            return 0
        fi
        
        echo "Attempt $attempt/$max_attempts - Docker not ready yet..."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    echo -e "${RED}❌ Docker failed to start after $max_attempts attempts${NC}"
    echo "Please try:"
    echo "1. Start Docker Desktop manually"
    echo "2. Wait for it to fully load"
    echo "3. Run this script again"
    return 1
}

# Function to start Docker Desktop if not running
start_docker() {
    if ! check_docker; then
        echo -e "${YELLOW}🚀 Starting Docker Desktop...${NC}"
        
        # Try to start Docker Desktop
        if command -v open >/dev/null 2>&1; then
            # macOS
            open -a Docker
        elif command -v systemctl >/dev/null 2>&1; then
            # Linux with systemd
            sudo systemctl start docker
        else
            echo -e "${RED}❌ Cannot automatically start Docker on this system${NC}"
            echo "Please start Docker manually and run this script again"
            exit 1
        fi
        
        # Wait for Docker to be ready
        if ! wait_for_docker; then
            exit 1
        fi
    else
        echo -e "${GREEN}✅ Docker is already running${NC}"
    fi
}

# Check if we should use production compose file
COMPOSE_FILE="docker-compose.yml"
if [ "$1" == "--production" ]; then
    COMPOSE_FILE="docker-compose.production.yml"
    echo -e "${YELLOW}Using production configuration${NC}"
fi

# Step 0: Ensure Docker is running
start_docker

# Step 1: Clean up any dangling images
echo -e "${YELLOW}🧹 Cleaning up old images...${NC}"
docker image prune -f || echo "Warning: Could not clean images"

# Step 2: Try to pull base image first
echo -e "${YELLOW}📥 Pulling base Python image...${NC}"
docker pull python:3.11-slim || echo "Warning: Could not pull base image"

# Step 3: Build with increased timeout
echo -e "${YELLOW}🔨 Building API image...${NC}"
echo "This may take a few minutes..."

# Export build args for longer timeouts
export DOCKER_BUILDKIT=1
export COMPOSE_DOCKER_CLI_BUILD=1

# Build with compose
if docker-compose -f $COMPOSE_FILE build \
    --build-arg PIP_TIMEOUT=600 \
    --build-arg PIP_RETRIES=5 \
    api; then
    echo -e "${GREEN}✅ Build successful!${NC}"
    echo ""
    echo -e "${GREEN}Next steps:${NC}"
    echo "docker-compose -f $COMPOSE_FILE up"
else
    echo -e "${RED}❌ Build failed${NC}"
    echo ""
    echo -e "${YELLOW}Troubleshooting:${NC}"
    echo "1. Check your internet connection"
    echo "2. Try running: docker system prune -a"
    echo "3. Make sure you have enough disk space"
    exit 1
fi