# Database Migrations

This directory contains database migrations for SmartyCrop. The project uses two migration systems:

1. **Alembic** (Python-based) - Located in `api/alembic/versions/`
2. **SQL files** - Located in this directory for ad-hoc fixes

## Current Database State

The database is currently at Alembic version `004_fix_password_column`.

## Migration History

### Alembic Migrations (api/alembic/versions/)
- `001_complete_schema.py` - Initial schema with basic tables
- `002_user_management.py` - Added user management tables
- `003_add_payment_metadata.py` - Added payment metadata fields
- `004_fix_password_column.py` - Fixed password column naming

### SQL Migrations (migrations/)
These are applied manually as needed:
- `001_add_missing_columns.sql` - Added missing columns to points_transactions
- `005_make_mode_optional.sql` - Made extraction_jobs.mode nullable with default

### Post-Deployment Migrations (migrations/post-deployment/)
These are optional performance/analytics enhancements:
- `003_partition_extraction_jobs.sql` - Partitions extraction_jobs by month
- `004_add_cleanup_analytics.sql` - Adds analytics aggregation tables

## Complete Schema

The consolidated schema including all migrations is available in `/init-db.sql`.

## Applying Migrations

### For Alembic migrations:
```bash
cd api
alembic upgrade head
```

### For SQL migrations:
```bash
psql $DATABASE_URL -f migrations/005_make_mode_optional.sql
```

## Important Notes

1. The database uses lowercase enum values for `job_status` ('pending', 'processing', etc.)
2. The `mode` column in extraction_jobs is optional with default 'icon_extraction'
3. All timestamps use UTC
4. The schema supports both API key and user-based authentication