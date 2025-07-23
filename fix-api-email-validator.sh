#!/bin/bash

echo "Fixing email-validator in API container..."

# Stop the current uvicorn process
docker exec iconextractor-api-1 pkill -f uvicorn || true

# Install email-validator
docker exec iconextractor-api-1 pip install email-validator==2.1.0

# Start the API server again
docker exec -d iconextractor-api-1 uvicorn app.main:app --host 0.0.0.0 --port 8000

echo "Waiting for API to start..."
sleep 5

# Check if the API is running
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ API is running successfully!"
else
    echo "❌ API failed to start. Checking logs..."
    docker logs iconextractor-api-1 --tail=20
fi