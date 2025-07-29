#!/bin/bash

# Docker Volume Migration Script
# This script helps migrate docker volumes from iconextractor to smartycrop naming

echo "🔄 Docker Volume Migration Tool"
echo "==============================="
echo ""
echo "This script will help you migrate Docker volumes from 'iconextractor_*' to 'smartycrop_*' naming."
echo ""

# Color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running. Please start Docker first.${NC}"
    exit 1
fi

# List existing volumes
echo "📦 Current Docker volumes with 'iconextractor' prefix:"
docker volume ls | grep iconextractor || echo "No iconextractor volumes found"

echo ""
echo "📦 Current Docker volumes with 'smartycrop' prefix:"
docker volume ls | grep smartycrop || echo "No smartycrop volumes found"

echo ""
echo -e "${YELLOW}⚠️  WARNING: Volume migration will require stopping all containers.${NC}"
echo -e "${YELLOW}⚠️  This is irreversible. Make sure to backup important data first!${NC}"
echo ""

read -p "Do you want to proceed with volume migration? (yes/no): " -n 3 -r
echo ""

if [[ ! $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
    echo "Migration cancelled."
    exit 0
fi

# Stop all containers using these volumes
echo ""
echo "🛑 Stopping containers..."
docker-compose down

# Function to migrate a volume
migrate_volume() {
    local old_name=$1
    local new_name=$2
    
    # Check if source volume exists
    if docker volume inspect "$old_name" > /dev/null 2>&1; then
        # Check if target volume already exists
        if docker volume inspect "$new_name" > /dev/null 2>&1; then
            echo -e "${YELLOW}⚠️  Volume $new_name already exists. Skipping $old_name${NC}"
        else
            echo -n "Migrating $old_name to $new_name... "
            
            # Create new volume
            docker volume create "$new_name"
            
            # Copy data using a temporary container
            docker run --rm \
                -v "$old_name:/source:ro" \
                -v "$new_name:/target" \
                alpine sh -c "cp -av /source/. /target/"
            
            if [ $? -eq 0 ]; then
                echo -e "${GREEN}✅ Success${NC}"
                
                # Remove old volume
                docker volume rm "$old_name" > /dev/null 2>&1
            else
                echo -e "${RED}❌ Failed${NC}"
            fi
        fi
    else
        echo -e "${YELLOW}⏭️  Volume $old_name not found, skipping${NC}"
    fi
}

# Migrate each volume
echo ""
echo "🔄 Migrating volumes..."

# Get all iconextractor volumes
for volume in $(docker volume ls -q | grep "^iconextractor_"); do
    new_volume=$(echo "$volume" | sed 's/^iconextractor_/smartycrop_/')
    migrate_volume "$volume" "$new_volume"
done

# Special case for the ai_models volume (keep as external reference)
echo ""
echo -e "${YELLOW}📌 Note: The ai_models volume is kept as 'iconextractor_ai_models' since it's an external volume with downloaded models.${NC}"
echo -e "${YELLOW}   To rename it, you'll need to manually create 'smartycrop_ai_models' and copy the data.${NC}"

echo ""
echo "✅ Migration complete!"
echo ""
echo "📝 Next steps:"
echo "1. Update docker-compose.yml to use the new volume names"
echo "2. Start your containers with: docker-compose up -d"
echo ""

# Show final state
echo "📦 Final Docker volumes:"
docker volume ls | grep -E "iconextractor|smartycrop" || echo "No volumes found"