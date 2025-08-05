#!/bin/bash

# SSL Certificate Initialization Script for SmartyCrop
# This script obtains Let's Encrypt SSL certificates for production domains

set -e

# Configuration
DOMAINS="smartycrop.com,www.smartycrop.com"
EMAIL="${SSL_EMAIL:-admin@smartycrop.com}"
STAGING="${USE_STAGING:-false}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== SmartyCrop SSL Certificate Initialization ===${NC}"

# Check if email is provided
if [ "$EMAIL" = "admin@smartycrop.com" ]; then
    echo -e "${YELLOW}Warning: Using default email. Set SSL_EMAIL environment variable for production.${NC}"
fi

# Create required directories
echo "Creating certificate directories..."
mkdir -p ./certbot/conf
mkdir -p ./certbot/www
mkdir -p ./certbot/logs

# Generate strong DH parameters if not exists
if [ ! -f "./certbot/conf/dhparam.pem" ]; then
    echo "Generating DH parameters (this may take a few minutes)..."
    openssl dhparam -out ./certbot/conf/dhparam.pem 2048
fi

# Start nginx with temporary configuration for domain validation
echo "Starting nginx for domain validation..."
docker compose -f docker-compose.prod.yml up -d nginx

# Wait for nginx to be ready
echo "Waiting for nginx to be ready..."
sleep 10

# Determine if we're using staging or production
if [ "$STAGING" = "true" ]; then
    echo -e "${YELLOW}Using Let's Encrypt STAGING environment (for testing)${NC}"
    STAGING_FLAG="--staging"
else
    echo -e "${GREEN}Using Let's Encrypt PRODUCTION environment${NC}"
    STAGING_FLAG=""
fi

# Request certificates
echo "Requesting SSL certificates for domains: $DOMAINS"
docker run --rm \
    -v "$(pwd)/certbot/conf:/etc/letsencrypt" \
    -v "$(pwd)/certbot/www:/var/www/certbot" \
    -v "$(pwd)/certbot/logs:/var/log/letsencrypt" \
    --network smartycrop_network \
    certbot/certbot:latest certonly \
    --webroot \
    --webroot-path=/var/www/certbot \
    --email "$EMAIL" \
    --agree-tos \
    --no-eff-email \
    --force-renewal \
    $STAGING_FLAG \
    -d "$DOMAINS"

# Check if certificates were obtained successfully
if [ $? -eq 0 ]; then
    echo -e "${GREEN}SSL certificates obtained successfully!${NC}"
    
    # Update nginx configuration to use SSL
    echo "Updating nginx configuration for SSL..."
    docker compose -f docker-compose.prod.yml -f docker-compose.ssl.yml down
    
    # Start all services with SSL configuration
    echo "Starting services with SSL configuration..."
    docker compose -f docker-compose.prod.yml -f docker-compose.ssl.yml up -d
    
    echo -e "${GREEN}SSL configuration complete!${NC}"
    echo ""
    echo "Your SmartyCrop application is now available at:"
    echo "  - https://www.smartycrop.com (main site)"
    echo "  - https://smartycrop.com (redirects to www)"
    echo ""
    echo "Certificate renewal is automated and will check weekly (certificates last 90 days)."
else
    echo -e "${RED}Failed to obtain SSL certificates!${NC}"
    echo "Please check:"
    echo "  1. Your domains are pointing to this server"
    echo "  2. Ports 80 and 443 are open"
    echo "  3. No other services are using these ports"
    exit 1
fi
