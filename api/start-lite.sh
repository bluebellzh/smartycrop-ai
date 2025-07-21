#!/bin/bash
# Startup script for lite version with SQLite

echo "Starting Icon Extractor API in lite mode..."

# For SQLite, we can skip migrations and let SQLAlchemy create tables automatically
echo "Skipping database migrations for SQLite..."

# Start the API server
echo "Starting FastAPI server..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload