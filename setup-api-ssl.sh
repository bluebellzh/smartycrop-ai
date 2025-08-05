#!/bin/bash

# SSL Setup Script for api.smartycrop.com
# This script obtains and configures SSL certificates for the API subdomain

set -e

echo "========================================="
echo "SSL Setup for api.smartycrop.com"
echo "========================================="

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo "Please run as root (use sudo)"
    exit 1
fi

# Configuration
DOMAIN="api.smartycrop.com"
EMAIL="${SSL_EMAIL:-admin@smartycrop.com}"
STAGING="${STAGING:-0}"  # Set to 1 for testing with Let's Encrypt staging server

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Domain:${NC} $DOMAIN"
echo -e "${YELLOW}Email:${NC} $EMAIL"
echo -e "${YELLOW}Staging:${NC} $STAGING"
echo ""

# Create necessary directories
echo -e "${GREEN}Creating directories...${NC}"
mkdir -p ./certbot/conf
mkdir -p ./certbot/www
mkdir -p ./certbot/logs

# Generate DH parameters if not exists
if [ ! -f "./certbot/conf/dhparam.pem" ]; then
    echo -e "${GREEN}Generating DH parameters (this may take a while)...${NC}"
    openssl dhparam -out ./certbot/conf/dhparam.pem 2048
fi

# Stop any existing nginx container
echo -e "${GREEN}Stopping any existing nginx container...${NC}"
docker stop smartycrop_nginx_api 2>/dev/null || true
docker rm smartycrop_nginx_api 2>/dev/null || true

# Start nginx with temporary configuration for certbot challenge
echo -e "${GREEN}Starting nginx for ACME challenge...${NC}"
docker compose -f docker-compose.api-temp.yml up -d nginx

# Wait for nginx to be ready
echo -e "${GREEN}Waiting for nginx to be ready...${NC}"
sleep 10

# Test ACME challenge path
echo -e "${GREEN}Testing ACME challenge path...${NC}"
echo "test" > ./certbot/www/test.txt
curl -f http://api.smartycrop.com/.well-known/acme-challenge/test.txt || echo -e "${YELLOW}Warning: Could not reach ACME challenge path${NC}"
rm -f ./certbot/www/test.txt

# Prepare certbot command
CERTBOT_CMD="certbot certonly --webroot -w /var/www/certbot"
CERTBOT_CMD="$CERTBOT_CMD --email $EMAIL"
CERTBOT_CMD="$CERTBOT_CMD --agree-tos"
CERTBOT_CMD="$CERTBOT_CMD --no-eff-email"
CERTBOT_CMD="$CERTBOT_CMD --force-renewal"
CERTBOT_CMD="$CERTBOT_CMD -d $DOMAIN"

if [ "$STAGING" -eq 1 ]; then
    CERTBOT_CMD="$CERTBOT_CMD --staging"
    echo -e "${YELLOW}Using Let's Encrypt staging server (for testing)${NC}"
fi

# Request certificate
echo -e "${GREEN}Requesting SSL certificate...${NC}"
docker run -it --rm \
    -v "$(pwd)/certbot/conf:/etc/letsencrypt" \
    -v "$(pwd)/certbot/www:/var/www/certbot" \
    -v "$(pwd)/certbot/logs:/var/log/letsencrypt" \
    certbot/certbot:latest \
    certonly --webroot -w /var/www/certbot \
    --email $EMAIL \
    --agree-tos \
    --no-eff-email \
    --force-renewal \
    -d $DOMAIN \
    $([ "$STAGING" -eq 1 ] && echo "--staging")

# Check if certificate was obtained successfully
if [ -f "./certbot/conf/live/$DOMAIN/fullchain.pem" ]; then
    echo -e "${GREEN}SSL certificate obtained successfully!${NC}"
else
    echo -e "${RED}Failed to obtain SSL certificate${NC}"
    exit 1
fi

# Stop temporary nginx
echo -e "${GREEN}Stopping temporary nginx...${NC}"
docker compose -f docker-compose.api-temp.yml down

# Start nginx with SSL configuration
echo -e "${GREEN}Starting nginx with SSL configuration...${NC}"
docker compose -f docker-compose.api-ssl.yml up -d nginx

# Start certbot for automatic renewal
echo -e "${GREEN}Starting certbot for automatic renewal...${NC}"
docker compose -f docker-compose.api-ssl.yml up -d certbot

echo ""
echo -e "${GREEN}SSL setup completed successfully!${NC}"
echo ""
echo "Next steps:"
echo "1. Update your DNS to point api.smartycrop.com to this server"
echo "2. Test the SSL configuration: https://api.smartycrop.com/api/v1/health"
echo "3. Monitor certificate renewal: docker logs smartycrop_certbot"
echo ""
echo "To deploy with SSL:"
echo "docker-compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml up -d"

