# Database Migration Consolidation

## Overview
All database migrations have been consolidated into a single migration file to simplify deployment and avoid migration conflicts.

## Changes Made

### 1. Migration Consolidation
- **Old structure**: Multiple migration files with potential conflicts
  - `001_initial_schema.py`
  - `add_background_replacement_fields.py`
  - `e273a54d3078_fix_processing_step_enum.py`
  - `fd012abcaf3b_update_enum_values_to_uppercase.py`
  - `make_api_key_nullable.py`
  - `ec14ccbff9c5_merge_heads.py`

- **New structure**: Single consolidated migration
  - `001_complete_schema.py` - Contains the complete database schema

### 2. Automatic Migration Handling
- Created `init_alembic.py` to handle existing databases
- Created `entrypoint.sh` for automatic migration on startup
- Updated both Dockerfiles to use the entrypoint script

### 3. Docker Updates

#### Updated Files:
- `api/Dockerfile` - Now uses entrypoint.sh
- `api/Dockerfile.production` - Fixed requirements file reference and uses entrypoint.sh
- `docker-compose.yml` - Removed redundant migration commands

#### New Files:
- `api/entrypoint.sh` - Handles database initialization and migrations
- `api/init_alembic.py` - Initializes alembic for existing databases

## Deployment Instructions

### Fresh Deployment
```bash
# Build images
docker-compose build

# Start services (migrations run automatically)
docker-compose up -d
```

### Existing Deployment
```bash
# Rebuild images to include new entrypoint
docker-compose build api worker

# Restart services
docker-compose down
docker-compose up -d
```

### Production Deployment
```bash
# Build production images
docker-compose -f docker-compose.production.yml build

# Deploy
docker-compose -f docker-compose.production.yml up -d
```

## How It Works

1. **On Container Start**:
   - Waits for database to be ready
   - Runs `init_alembic.py` to check if database already has schema
   - If schema exists, marks migration as complete
   - Runs `alembic upgrade head` to apply any pending migrations
   - Starts the application

2. **Migration Safety**:
   - The consolidated migration checks for existing objects before creating
   - Handles both fresh and existing databases gracefully
   - No manual intervention required

## Benefits

- **No more migration conflicts**: Single source of truth for schema
- **Simplified deployment**: Migrations run automatically
- **Handles all scenarios**: Fresh installs and existing databases
- **Cleaner codebase**: Removed 6 migration files, kept 1

## Notes

- The `init-db.sql` file remains as the authoritative schema definition
- Alembic migrations are now primarily for future schema changes
- Both development and production environments use the same migration approach