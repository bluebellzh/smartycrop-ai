# Cleanup System Migration Guide

This guide helps you upgrade existing IconExtractor deployments to include the new cleanup and analytics system with proper file deletion.

## Migration Overview

The cleanup system adds:
- **Analytics tables** for long-term data storage
- **Cleanup functions** for automated job deletion with file collection
- **Enhanced database schema** matching Python models
- **Celery tasks** for scheduled maintenance
- **Management tools** for monitoring and control
- **Complete file deletion** for both database records and storage files

## Pre-Migration Checklist

### 1. Backup Current Data

```bash
# Create full database backup
docker exec iconextractor-postgres-1 pg_dump -U postgres iconextractor > pre-migration-backup.sql

# Backup current docker-compose configuration
cp docker-compose.yml docker-compose.yml.backup
```

### 2. Check Current Status

```bash
# Check database size
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size,
    pg_total_relation_size(schemaname||'.'||tablename) as size_bytes
FROM pg_tables 
WHERE schemaname = 'public' 
ORDER BY size_bytes DESC;
"

# Count extraction jobs by age
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "
SELECT 
    CASE 
        WHEN created_at > NOW() - INTERVAL '7 days' THEN '< 7 days'
        WHEN created_at > NOW() - INTERVAL '30 days' THEN '7-30 days'
        WHEN created_at > NOW() - INTERVAL '90 days' THEN '30-90 days'
        ELSE '> 90 days'
    END as age_group,
    COUNT(*) as count
FROM extraction_jobs
GROUP BY age_group
ORDER BY age_group;
"
```

## What's New in v5

### Schema Fixes
- **Fixed database schema mismatch**: Added missing columns (`image_key`, `result_data`, `intermediate_result`) to match Python models
- **Enhanced file storage**: Proper tracking of uploaded files, processed results, and intermediate files
- **Complete cleanup**: Both database records AND associated storage files are now deleted

### File Deletion Improvements
- **Comprehensive file collection**: Finds files in multiple locations (`image_key`, `result_data` JSON, `intermediate_result`)
- **Storage backend support**: Works with both S3 and local storage
- **Zero file orphans**: No more storage bloat from undeleted files
- **Enhanced cleanup function**: `cleanup_old_extraction_jobs_with_files()` returns list of files to delete

### Fresh Installation Benefits
Using `init-db-v5.sql` for fresh deployments provides:
- ✅ Complete schema from day one
- ✅ No migration required
- ✅ File deletion works immediately
- ✅ All analytics and cleanup features

## Migration Methods

### Method 1: Fresh Database (Recommended)

Best for deployments with non-critical historical data. Uses the new init-db-v5.sql with complete schema.

#### Steps:

1. **Export Essential Data** (users, payments, subscriptions):

```bash
# Export critical tables
docker exec iconextractor-postgres-1 pg_dump -U postgres -d iconextractor \
  --table=users --table=payments --table=subscriptions \
  --table=points_transactions --table=api_keys \
  --data-only --inserts > critical-data.sql
```

2. **Stop Services**:

```bash
docker-compose down
```

3. **Remove Old Database**:

```bash
docker volume rm iconextractor_postgres_data
```

4. **Update Configuration**:

```bash
# Update docker-compose.yml to use init-db-v5.sql (latest with schema fixes)
sed -i 's/init-db-v[0-9].sql/init-db-v5.sql/g' docker-compose.yml

# Add cleanup environment variables
cat >> docker-compose.yml << 'EOF'
      # Cleanup Configuration
      JOB_RETENTION_DAYS: "7"
      CLEANUP_ENABLED: "true"
EOF
```

5. **Restart with New Schema**:

```bash
docker-compose up -d postgres redis
# Wait for postgres to be ready
sleep 30
```

6. **Restore Critical Data**:

```bash
docker exec -i iconextractor-postgres-1 psql -U postgres -d iconextractor < critical-data.sql
```

7. **Start All Services**:

```bash
docker-compose up -d
```

### Method 2: In-Place Migration

For deployments that must preserve all historical data.

#### Steps:

1. **Apply Migration**:

```bash
# Apply the cleanup system migration (schema fixes + cleanup functions)
docker exec -i iconextractor-postgres-1 psql -U postgres -d iconextractor < fix_extraction_jobs_schema.sql
docker exec -i iconextractor-postgres-1 psql -U postgres -d iconextractor < fix_cleanup_function_syntax.sql
```

2. **Update Docker Configuration**:

```bash
# Update docker-compose.yml
cp docker-compose.yml docker-compose.yml.backup

# Add cleanup environment variables to api, worker, and beat services
# (Use the updated docker-compose.yml from the repository)
```

3. **Restart Services**:

```bash
docker-compose down
docker-compose up -d
```

4. **Populate Initial Analytics** (Optional):

```bash
# Aggregate existing data for the last 30 days
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "
SELECT aggregate_extraction_jobs(
    (NOW() - INTERVAL '30 days')::timestamp,
    NOW()::timestamp
);
"
```

## Post-Migration Verification

### 1. Check System Health

```bash
# Use the cleanup manager script
./docker/cleanup-manager.sh health

# Expected output:
# ✅ PostgreSQL container running
# ✅ Celery Beat running  
# ✅ Celery Worker running
# ✅ Analytics tables exist
# ✅ Cleanup functions exist
# ✅ All systems healthy
```

### 2. Verify Cleanup Functions

```bash
# Test aggregation (safe - doesn't delete data)
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "
SELECT aggregate_extraction_jobs(
    (NOW() - INTERVAL '8 days')::timestamp,
    (NOW() - INTERVAL '7 days')::timestamp
);
"

# Check analytics data
./docker/cleanup-manager.sh analytics day
```

### 3. Test Cleanup (Dry Run)

```bash
# See what would be cleaned without actually deleting
./docker/cleanup-manager.sh dry-run

# If you're comfortable with the results, run actual cleanup
./docker/cleanup-manager.sh cleanup
```

### 4. Monitor Scheduled Tasks

```bash
# Check Celery Beat logs
docker-compose logs -f beat | grep -i cleanup

# Check task execution
docker-compose logs -f worker | grep -i cleanup
```

## Configuration Updates

### Environment Variables

Add these to your `.env` file or docker-compose.yml:

```bash
# Required
JOB_RETENTION_DAYS=7
CLEANUP_ENABLED=true

# Optional (with defaults)
ANALYTICS_RETENTION_DAYS=365
CLEANUP_BATCH_SIZE=1000
ANALYTICS_AGGREGATION_INTERVAL=3600
```

### Celery Configuration

The cleanup system uses these scheduled tasks:

- **Daily cleanup**: 3:00 AM (removes old jobs)
- **Analytics aggregation**: Every 30 minutes
- **Weekly reports**: Mondays at 9:00 AM
- **Monthly reports**: 1st of month at 9:00 AM

To customize, modify `api/worker/celerybeat_schedule.py`.

## Rollback Procedure

If you need to rollback the migration:

### 1. Stop Services

```bash
docker-compose down
```

### 2. Restore Database

```bash
# Remove current database
docker volume rm iconextractor_postgres_data

# Restore from backup
docker-compose up -d postgres
sleep 30
docker exec -i iconextractor-postgres-1 psql -U postgres -d iconextractor < pre-migration-backup.sql
```

### 3. Restore Configuration

```bash
# Restore old docker-compose.yml
cp docker-compose.yml.backup docker-compose.yml
```

### 4. Restart Services

```bash
docker-compose up -d
```

## Troubleshooting

### Migration Fails

**Issue**: Migration script fails with errors

**Solution**:
```bash
# Check specific error
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "\dt"

# Try applying migration in parts
# Break down migrations/004_add_cleanup_analytics.sql into smaller chunks
```

### Analytics Tables Empty

**Issue**: Analytics tables exist but have no data

**Solution**:
```bash
# Manually aggregate recent data
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "
SELECT aggregate_extraction_jobs(
    (NOW() - INTERVAL '7 days')::timestamp,
    NOW()::timestamp
);
"
```

### Cleanup Not Running

**Issue**: Scheduled cleanup tasks not executing

**Solution**:
```bash
# Check beat service
docker-compose logs beat

# Check worker queues
docker-compose logs worker | grep -i queue

# Restart beat service
docker-compose restart beat
```

### High Database Size

**Issue**: Database still large after migration

**Solution**:
```bash
# Check what's using space
./docker/cleanup-manager.sh status

# Run manual cleanup
./docker/cleanup-manager.sh cleanup 30  # 30-day retention

# Vacuum database
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "VACUUM FULL;"
```

### File Deletion Not Working

**Issue**: Files not being deleted from storage during cleanup

**Root Cause**: Missing database columns (`image_key`, `result_data`, `intermediate_result`)

**Solution**:
```bash
# Check if columns exist
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "
SELECT column_name FROM information_schema.columns 
WHERE table_name = 'extraction_jobs' 
  AND column_name IN ('image_key', 'result_data', 'intermediate_result');
"

# If missing, apply schema fix
docker exec -i iconextractor-postgres-1 psql -U postgres -d iconextractor < fix_extraction_jobs_schema.sql
docker exec -i iconextractor-postgres-1 psql -U postgres -d iconextractor < fix_cleanup_function_syntax.sql

# Test file collection
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "
SELECT * FROM cleanup_old_extraction_jobs_with_files(30);
"
```

### Storage Keeps Growing

**Issue**: Storage usage increases despite cleanup running

**Diagnosis**:
```bash
# Check if cleanup function collects files
docker exec iconextractor-postgres-1 psql -U postgres -d iconextractor -c "
-- Create test job with file
INSERT INTO extraction_jobs (status, mode, image_key, created_at)
VALUES ('completed', 'icon_extraction', 'test/file.png', NOW() - INTERVAL '10 days');

-- Test file collection (dry run)
SELECT files_to_delete FROM cleanup_old_extraction_jobs_with_files(7);
"

# Check Python cleanup logs
docker-compose logs worker | grep -i "cleanup\|delete"
```

**Solution**: Ensure using enhanced cleanup function and schema v5

## Monitoring Post-Migration

### Set Up Alerts

Monitor these metrics:
- Cleanup job success/failure
- Database size trends
- Analytics data growth
- Task queue depth

### Regular Maintenance

- Weekly: Check cleanup manager status
- Monthly: Review analytics reports
- Quarterly: Validate backup/restore procedures

### Performance Tuning

- Adjust `JOB_RETENTION_DAYS` based on needs
- Scale workers for large cleanups
- Optimize analytics queries

## Advanced Configuration

### Custom Retention Policies

```python
# Different retention for different job types
# Add to cleanup function:
CASE 
    WHEN mode = 'icon_extraction' THEN 7
    WHEN mode = 'portrait_removal' THEN 14
    ELSE 7
END as retention_days
```

### Partitioning for Large Datasets

```sql
-- For very large deployments, consider table partitioning
-- See docs/DATABASE_PARTITIONING.md for details
```

### External Analytics Storage

```python
# Export analytics to external systems
# Configure in analytics_cleanup.py
ANALYTICS_EXPORT_URL = "https://your-analytics-system.com/api/data"
```

The migration ensures your deployment continues running optimally while gaining automated cleanup capabilities and preserving all necessary historical data.