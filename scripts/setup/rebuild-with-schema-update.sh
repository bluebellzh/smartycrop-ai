#!/bin/bash

echo "🔄 Rebuilding Icon Extractor with schema updates..."

# Stop existing containers
echo "📦 Stopping existing containers..."
docker-compose down

# Remove old database volume if requested
if [ "$1" == "--clean-db" ]; then
    echo "🗑️  Removing old database volume..."
    docker volume rm iconextractor_postgres_data || true
else
    echo "ℹ️  Keeping existing database (migrations will be applied)"
fi

# Rebuild images
echo "🏗️  Building images..."
docker-compose build --no-cache api

# Start services
echo "🚀 Starting services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check health
echo "🏥 Checking service health..."
docker-compose ps

# Show logs
echo "📋 Recent API logs:"
docker-compose logs --tail=50 api

echo "✅ Rebuild complete!"
echo ""
echo "📝 Notes:"
echo "- Database migrations will run automatically on startup"
echo "- Check logs with: docker-compose logs -f api"
echo "- Access the API at: http://localhost:8000"
echo "- Access the frontend at: http://localhost:3001"