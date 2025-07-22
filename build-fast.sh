#!/bin/bash
set -e

echo "🚀 Fast Docker Build for Icon Extractor"
echo "======================================"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Parse arguments
DOWNLOAD_MODELS=false
COMPOSE_FILE="docker-compose.yml"

while [[ $# -gt 0 ]]; do
    case $1 in
        --download-models)
            DOWNLOAD_MODELS=true
            shift
            ;;
        --production)
            COMPOSE_FILE="docker-compose.production.yml"
            shift
            ;;
        *)
            echo "Unknown option: $1"
            echo "Usage: $0 [--download-models] [--production]"
            exit 1
            ;;
    esac
done

# Ensure models are available
echo -e "${YELLOW}🔍 Checking AI models...${NC}"
./download-models-to-volume.sh

# Build with or without models
if [ "$DOWNLOAD_MODELS" = true ]; then
    echo -e "${YELLOW}📥 Building WITH model downloads (slower)...${NC}"
    docker-compose -f $COMPOSE_FILE build --build-arg DOWNLOAD_MODELS=true
else
    echo -e "${GREEN}⚡ Building WITHOUT model downloads (fast!)...${NC}"
    docker-compose -f $COMPOSE_FILE build --build-arg DOWNLOAD_MODELS=false
fi

echo -e "${GREEN}✅ Build complete!${NC}"
echo ""
echo "Next steps:"
echo "  docker-compose up -d        # Start services"
echo "  docker-compose logs -f      # View logs"