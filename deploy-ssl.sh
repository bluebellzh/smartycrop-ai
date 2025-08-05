#!/bin/bash

# Quick SSL Deployment Script for SmartyCrop

set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}=== SmartyCrop SSL Deployment ===${NC}"

# Check if running as production
if [ "$1" = "production" ]; then
    echo -e "${GREEN}Deploying with PRODUCTION SSL certificates${NC}"
    export USE_STAGING=false
else
    echo -e "${YELLOW}Deploying with STAGING SSL certificates (for testing)${NC}"
    echo "To use production certificates, run: ./deploy-ssl.sh production"
    export USE_STAGING=true
fi

# Set email if not already set
if [ -z "$SSL_EMAIL" ]; then
    echo "Please enter your email for SSL certificate notifications:"
    read -r SSL_EMAIL
    export SSL_EMAIL
fi

# Run the SSL initialization
./init-ssl.sh

echo -e "${GREEN}Deployment complete!${NC}"