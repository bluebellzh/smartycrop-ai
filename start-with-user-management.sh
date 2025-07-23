#!/bin/bash

echo "Starting IconExtractor with User Management..."

# Create external volume for AI models if it doesn't exist
docker volume create iconextractor_ai_models 2>/dev/null || true

# Stop any running containers
docker-compose down

# Build the images
echo "Building Docker images..."
docker-compose build

# Start the database first
echo "Starting database..."
docker-compose up -d postgres redis

# Wait for database to be ready
echo "Waiting for database to be ready..."
sleep 10

# Run migrations
echo "Running database migrations..."
docker-compose run --rm api alembic upgrade head

# Start all services
echo "Starting all services..."
docker-compose up -d

# Wait for services to be ready
echo "Waiting for services to start..."
sleep 10

# Check service health
echo "Checking service health..."
docker-compose ps

# Show logs
echo "Showing API logs (press Ctrl+C to stop)..."
docker-compose logs -f api