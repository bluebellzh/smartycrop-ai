#!/bin/bash
# Switch to optimized container

echo "🔄 Switching to optimized API container..."

# Stop the current API container
echo "📦 Stopping current API container..."
docker stop iconextractor_api

# Run the optimized container with the same name
echo "🚀 Starting optimized API container..."
docker run -d \
  --name iconextractor_api_optimized \
  --network iconextractor_iconextractor_network \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://postgres:admin123@postgres:5432/iconextractor \
  -e REDIS_URL=redis://redis:6379/0 \
  -e CELERY_BROKER_URL=redis://redis:6379/1 \
  -e CELERY_RESULT_BACKEND=redis://redis:6379/2 \
  -e ENABLE_AI_MODELS=true \
  -e STORAGE_BACKEND=local \
  -e STORAGE_MODE=stateless \
  -e TEMP_DIR=/tmp/iconextractor \
  -e LOCAL_STORAGE_PATH=/tmp/iconextractor \
  -e SECRET_KEY=dev-secret-key \
  -e LOG_LEVEL=INFO \
  -v /tmp/iconextractor:/tmp/iconextractor \
  iconextractor-api-optimized

echo "✅ Optimized API running on port 8000"
echo ""
echo "Check logs with: docker logs -f iconextractor_api_optimized"
echo "Check status with: docker ps | grep iconextractor_api_optimized"