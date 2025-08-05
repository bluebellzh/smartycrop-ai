#!/bin/bash

# SSL Certificate Renewal Script for SmartyCrop
# This script should be run periodically to renew certificates

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== SmartyCrop SSL Certificate Renewal ===${NC}"

# Check if Certbot container is running
if docker ps | grep -q smartycrop_certbot; then
    echo "Certbot container is running, attempting renewal..."
    
    # Run renewal
    docker exec smartycrop_certbot certbot renew --quiet
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}Certificate renewal check completed successfully${NC}"
        
        # Reload nginx to pick up any renewed certificates
        echo "Reloading nginx configuration..."
        docker exec smartycrop_nginx nginx -s reload
        
        echo -e "${GREEN}Nginx reloaded successfully${NC}"
    else
        echo -e "${RED}Certificate renewal failed!${NC}"
        exit 1
    fi
else
    echo -e "${YELLOW}Certbot container is not running${NC}"
    echo "Starting Certbot service..."
    docker-compose -f docker-compose.prod.yml -f docker-compose.ssl.yml up -d certbot
    sleep 5
    
    # Retry renewal
    docker exec smartycrop_certbot certbot renew --quiet
fi

echo -e "${GREEN}Renewal process completed${NC}"