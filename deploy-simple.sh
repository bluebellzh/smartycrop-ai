#!/bin/bash

# Simple deployment script without complex shell features
set -e

echo "Starting simple deployment..."

# Load environment variables from .env.production
if [ -f ".env.production" ]; then
    echo "Loading environment variables from .env.production..."
    set -a
    source .env.production
    set +a
else
    echo "Warning: .env.production not found, using defaults..."
    export DATABASE_URL=postgresql://postgres:admin123@postgres:5432/iconextractor
    export REDIS_URL=redis://redis:6379/0
    export STORAGE_MODE=stateless
    export TEMP_DIR=/tmp/iconextractor
    export PROMETHEUS_ENABLED=true
    export LOG_LEVEL=INFO
    export SECRET_KEY=change_this_secret_key_for_production
    export DB_PASSWORD=admin123
fi

# Ensure critical variables are set
export DB_PASSWORD=${DB_PASSWORD:-admin123}
export DB_USER=${DB_USER:-postgres}
export DB_NAME=${DB_NAME:-iconextractor}

# Clean up any existing containers
docker-compose -f docker-compose.production.yml down --volumes || true

# Build images
docker-compose -f docker-compose.production.yml build --no-cache

# Start postgres
docker-compose -f docker-compose.production.yml up -d postgres

# Wait for postgres to be ready
echo "Waiting for PostgreSQL to be ready..."
for i in {1..30}; do
    if docker-compose -f docker-compose.production.yml exec -T postgres pg_isready -U ${DB_USER} > /dev/null 2>&1; then
        echo "PostgreSQL is ready!"
        break
    fi
    echo "Waiting for PostgreSQL... (attempt $i/30)"
    sleep 2
done

# Verify PostgreSQL is actually ready
if ! docker-compose -f docker-compose.production.yml exec -T postgres pg_isready -U ${DB_USER} > /dev/null 2>&1; then
    echo "Error: PostgreSQL failed to start properly"
    docker-compose -f docker-compose.production.yml logs postgres
    exit 1
fi

# Drop and recreate database
echo "Recreating database..."
docker-compose -f docker-compose.production.yml exec -T postgres psql -U ${DB_USER} -c "DROP DATABASE IF EXISTS ${DB_NAME};" || true
docker-compose -f docker-compose.production.yml exec -T postgres psql -U ${DB_USER} -c "DROP DATABASE IF EXISTS template_${DB_NAME};" || true
docker-compose -f docker-compose.production.yml exec -T postgres psql -U ${DB_USER} -c "CREATE DATABASE ${DB_NAME};"

# Run migrations
echo "Running migrations..."
docker-compose -f docker-compose.production.yml run --rm api python -m alembic upgrade head

# Start all services
echo "Starting services..."
docker-compose -f docker-compose.production.yml up -d

echo "Deployment complete!"
echo "API available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"