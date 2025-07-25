# Docker Database Setup Guide

## Overview

This guide explains the complete Docker setup including database initialization and migrations.

## Files Structure

```
iconExtractor/
├── Dockerfile                    # Main API application
├── Dockerfile.postgres          # Custom PostgreSQL with init scripts
├── docker-compose.yml           # Main compose file (development)
├── docker-compose.build.yml     # Build compose file (with custom images)
├── init-db-v3.sql              # Complete database schema
├── migrations/                  # Database migrations
│   ├── 001_add_missing_columns.sql
│   └── 002_fix_subscriptions_simple.sql
├── scripts/
│   └── init-database.sh        # Database initialization script
└── build.sh                    # Automated build script
```

## Quick Start

### 1. Clean Build (Recommended for First Time)
```bash
./build.sh --clean
```

This will:
- Remove any existing containers and volumes
- Build all Docker images
- Initialize the database with complete schema
- Start all services

### 2. Regular Build
```bash
./build.sh
```

This will:
- Build/rebuild images if needed
- Start services
- Keep existing data

### 3. Manual Steps

If you prefer manual control:

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

## Database Initialization

### Automatic (Recommended)

The database is automatically initialized when using:
- `docker-compose up` (first time)
- Custom Postgres image from `Dockerfile.postgres`

### Manual Initialization

If you need to manually initialize or reset the database:

```bash
# Connect to database
docker exec -it iconextractor-postgres-1 psql -U postgres -d iconextractor

# Or run init script
docker exec -i iconextractor-postgres-1 psql -U postgres -d iconextractor < init-db-v3.sql

# Run migrations
docker exec -i iconextractor-postgres-1 psql -U postgres -d iconextractor < migrations/001_add_missing_columns.sql
docker exec -i iconextractor-postgres-1 psql -U postgres -d iconextractor < migrations/002_fix_subscriptions_simple.sql
```

## Environment Variables

Create a `.env` file for custom configuration:

```env
# Database
POSTGRES_PASSWORD=your-secure-password
POSTGRES_PORT=5432

# API
API_PORT=8000
DEBUG=false
SECRET_KEY=your-secret-key

# Frontend URLs
FRONTEND_URL=http://localhost:3001
CORS_ORIGINS='["http://localhost:3000","http://localhost:3001","http://localhost:3002"]'

# OAuth (optional)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
```

## Dockerfile Details

### Main Dockerfile (API)
- Base: Python 3.11-slim
- Includes all Python dependencies
- Copies migration scripts for reference
- Health check endpoint configured

### Dockerfile.postgres
- Base: PostgreSQL 15-alpine
- Automatically runs init scripts on first start:
  1. `init-db-v3.sql` - Complete schema
  2. `001_add_missing_columns.sql` - Migration 1
  3. `002_fix_subscriptions_simple.sql` - Migration 2

## Troubleshooting

### Check Database Schema
```bash
# List all tables
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "\dt"

# Check specific table
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "\d points_transactions"
```

### Reset Database
```bash
# Stop services
docker-compose down

# Remove data volume
docker volume rm iconextractor_postgres_data

# Rebuild
./build.sh
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f postgres
docker-compose logs -f api
```

## Production Deployment

For production, use environment-specific compose files:

```bash
# Use production compose file
docker-compose -f docker-compose.build.yml up -d

# With environment file
docker-compose -f docker-compose.build.yml --env-file .env.production up -d
```

## Health Checks

All services include health checks:
- **PostgreSQL**: `pg_isready`
- **Redis**: `redis-cli ping`
- **API**: `/api/v1/health` endpoint

## Volumes

Persistent data stored in Docker volumes:
- `postgres_data`: Database files
- `redis_data`: Redis persistence
- `storage_data`: Uploaded files
- `ai_models`: AI model cache

## Security Notes

1. Change default passwords in production
2. Use secrets management for sensitive data
3. Enable SSL/TLS for database connections
4. Restrict CORS origins to specific domains
5. Use proper firewall rules

## Support

If you encounter issues:
1. Check logs: `docker-compose logs`
2. Verify health: `docker-compose ps`
3. Test endpoints: `curl http://localhost:8000/api/v1/health`
4. Check database: `./scripts/init-database.sh`