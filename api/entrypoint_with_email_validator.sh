#!/bin/bash
set -e

echo "Waiting for database..."
sleep 5

echo "Checking database state..."
python init_alembic.py || true

echo "Running database migrations..."
alembic upgrade 009_consolidation || echo "Migration failed, but continuing..."

echo "Starting FastAPI server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload