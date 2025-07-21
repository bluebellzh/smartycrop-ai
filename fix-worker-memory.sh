#!/bin/bash
# Fix worker memory issue for icon extraction

echo "🔧 Fixing worker memory configuration..."

# Update docker-compose.production.yml to increase memory limit
if [ -f "docker-compose.production.yml" ]; then
    echo "📝 Updating worker memory limit to 4GB..."
    
    # Backup original file
    cp docker-compose.production.yml docker-compose.production.yml.backup
    
    # Update memory limit for celery_worker
    # This sed command adds mem_limit after the celery_worker service definition
    sed -i.bak '/celery_worker:/,/^[[:space:]]*[^[:space:]]/ s/command:.*$/&\n    mem_limit: 4G/' docker-compose.production.yml
    
    echo "✅ Memory limit updated to 4GB"
    
    echo "🔄 Restarting worker with new memory limit..."
    docker compose -f docker-compose.production.yml stop celery_worker
    docker compose -f docker-compose.production.yml up -d celery_worker
    
    echo "⏳ Waiting for worker to start..."
    sleep 10
    
    echo "📊 Checking worker status..."
    docker logs iconextractor-celery_worker-1 --tail 10
    
    echo "✅ Worker restarted with 4GB memory limit"
else
    echo "❌ docker-compose.production.yml not found!"
fi

echo ""
echo "💡 Tips:"
echo "  - Monitor worker memory: docker stats iconextractor-celery_worker-1"
echo "  - Check worker logs: docker logs -f iconextractor-celery_worker-1"
echo "  - If still having issues, consider:"
echo "    - Reducing AI model preloading to just one model"
echo "    - Processing smaller batches"
echo "    - Using lower quality AI models"