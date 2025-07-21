#!/bin/bash
# Worker entrypoint with model pre-loading

echo "🚀 Starting worker with model pre-loading..."

# Pre-load models
echo "📥 Pre-loading AI models..."
python /app/worker/startup.py

# Start celery worker
echo "🔧 Starting Celery worker..."
exec celery -A worker.celery_app worker --loglevel=info --concurrency=4 -Q celery,extraction,webhook,cleanup