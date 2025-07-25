#!/bin/bash
set -e

echo "Starting Icon Extractor API..."

# Wait for database to be ready
echo "Waiting for database..."
while ! nc -z postgres 5432; do
  sleep 1
done
echo "Database is ready!"

# Run migrations if needed
if [ -d "/app/migrations" ] && [ "$(ls -A /app/migrations)" ]; then
    echo "Running database migrations..."
    for migration in /app/migrations/*.sql; do
        if [ -f "$migration" ]; then
            echo "Running migration: $migration"
            PGPASSWORD=$DB_PASSWORD psql -h postgres -U $DB_USER -d $DB_NAME -f "$migration" || true
        fi
    done
fi

# Start the application
echo "Starting FastAPI application..."
exec "$@"