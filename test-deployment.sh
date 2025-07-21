#!/bin/bash

set -e

echo "Testing deployment..."

# Stop any existing containers
echo "Stopping existing containers..."
docker-compose -f docker-compose.production.yml down --volumes 2>/dev/null || true

# Build images
echo "Building images..."
docker-compose -f docker-compose.production.yml build --no-cache

# Start postgres
echo "Starting PostgreSQL..."
docker-compose -f docker-compose.production.yml up -d postgres

# Wait for postgres
echo "Waiting for PostgreSQL to be ready..."
sleep 10

# Run migrations
echo "Running database migrations..."
docker-compose -f docker-compose.production.yml run --rm api python -m alembic upgrade head

echo "Migration completed!"