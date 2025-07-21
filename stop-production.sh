#!/bin/bash

# Icon Extractor Pro - Stop Production Services

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Stopping Icon Extractor Pro production services...${NC}"

# Stop monitoring if running
if docker-compose -f docker-compose.monitoring.yml ps -q 2>/dev/null; then
    echo -e "${YELLOW}Stopping monitoring services...${NC}"
    docker-compose -f docker-compose.monitoring.yml down
fi

# Stop main services
echo -e "${YELLOW}Stopping main services...${NC}"
docker-compose -f docker-compose.production.yml down

# Optional: Remove volumes (uncomment if needed)
# echo -e "${YELLOW}Remove volumes? (y/N)${NC}"
# read -r response
# if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
#     docker-compose -f docker-compose.production.yml down -v
#     echo -e "${RED}Volumes removed!${NC}"
# fi

echo -e "${GREEN}All services stopped!${NC}"