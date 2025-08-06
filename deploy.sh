#!/bin/bash

# SmartyCrop Deployment Script
# Ensures consistent Docker network configuration across rebuilds

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
NETWORK_NAME="smartycrop_network"
PROJECT_NAME="smartycrop"

echo -e "${GREEN}🚀 SmartyCrop Deployment Script${NC}"
echo "================================"

# Function to check if network exists
check_network() {
    if docker network ls | grep -q "$NETWORK_NAME"; then
        echo -e "${GREEN}✅ Network '$NETWORK_NAME' exists${NC}"
        return 0
    else
        echo -e "${YELLOW}⚠️  Network '$NETWORK_NAME' does not exist${NC}"
        return 1
    fi
}

# Function to create network if needed
create_network() {
    if ! check_network; then
        echo -e "${YELLOW}📡 Creating network '$NETWORK_NAME'...${NC}"
        docker network create --driver bridge "$NETWORK_NAME"
        echo -e "${GREEN}✅ Network '$NETWORK_NAME' created${NC}"
    fi
}

# Function to ensure all containers are on the same network
ensure_network_consistency() {
    echo -e "${YELLOW}🔗 Ensuring network consistency...${NC}"
    
    # Get all containers from both compose files
    local containers=$(docker ps --format "{{.Names}}" | grep "^smartycrop_")
    
    for container in $containers; do
        # Check if container is connected to our network
        if ! docker inspect "$container" --format '{{range $net, $config := .NetworkSettings.Networks}}{{$net}} {{end}}' | grep -q "$NETWORK_NAME"; then
            echo -e "${YELLOW}⚡ Connecting $container to $NETWORK_NAME...${NC}"
            docker network connect "$NETWORK_NAME" "$container" 2>/dev/null || echo -e "${RED}❌ Failed to connect $container${NC}"
        else
            echo -e "${GREEN}✅ $container is connected to $NETWORK_NAME${NC}"
        fi
    done
}

# Function to deploy with specified compose file
deploy() {
    local compose_file=$1
    local mode=$2
    
    echo -e "${GREEN}🐳 Deploying with $compose_file ($mode mode)...${NC}"
    
    # Create network first
    create_network
    
    # Stop existing containers
    echo -e "${YELLOW}🛑 Stopping existing containers...${NC}"
    docker-compose -f "$compose_file" down || true
    
    # Pull latest images
    echo -e "${YELLOW}📥 Pulling latest images...${NC}"
    docker-compose -f "$compose_file" pull
    
    # Build and start services
    echo -e "${YELLOW}🔨 Building and starting services...${NC}"
    docker-compose -f "$compose_file" up --build -d
    
    # Ensure network consistency
    sleep 5
    ensure_network_consistency
    
    # Show status
    echo -e "${GREEN}📊 Container status:${NC}"
    docker-compose -f "$compose_file" ps
    
    echo -e "${GREEN}✅ Deployment complete!${NC}"
}

# Function to show help
show_help() {
    echo "Usage: $0 [dev|prod|status|network-fix]"
    echo ""
    echo "Commands:"
    echo "  dev          Deploy development environment"
    echo "  prod         Deploy production environment"
    echo "  status       Show current container status"
    echo "  network-fix  Fix network connectivity issues"
    echo "  help         Show this help message"
}

# Function to show status
show_status() {
    echo -e "${GREEN}📊 Current Status${NC}"
    echo "=================="
    
    echo -e "${YELLOW}Networks:${NC}"
    docker network ls | grep smartycrop || echo "No SmartyCrop networks found"
    
    echo -e "${YELLOW}\\nContainers:${NC}"
    docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}" | grep smartycrop || echo "No SmartyCrop containers running"
    
    echo -e "${YELLOW}\\nNetwork Connections:${NC}"
    for container in $(docker ps --format "{{.Names}}" | grep "^smartycrop_"); do
        echo -n "$container: "
        docker inspect "$container" --format '{{range $net, $config := .NetworkSettings.Networks}}{{$net}} {{end}}'
    done
}

# Function to fix network issues
network_fix() {
    echo -e "${GREEN}🔧 Fixing Network Issues${NC}"
    echo "========================="
    
    create_network
    ensure_network_consistency
    
    echo -e "${GREEN}✅ Network fix complete!${NC}"
}

# Main script logic
case "${1:-help}" in
    "dev")
        deploy "docker-compose.yml" "development"
        ;;
    "prod")
        deploy "docker-compose.prod.yml" "production"
        ;;
    "status")
        show_status
        ;;
    "network-fix")
        network_fix
        ;;
    "help"|*)
        show_help
        ;;
esac