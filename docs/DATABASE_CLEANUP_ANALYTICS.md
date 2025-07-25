# Database Cleanup with Analytics Preservation

## Overview

This system implements an intelligent cleanup mechanism that removes old extraction job logs after 7 days while preserving aggregated analytics data indefinitely. This ensures optimal database performance while maintaining historical insights.

## Architecture

### 1. Analytics Aggregation Table

The `extraction_analytics` table stores hourly aggregated data:
- Job counts by status
- Performance metrics (processing times)
- Resource usage (icons extracted, points used)
- Error tracking
- User and API key statistics

### 2. Cleanup Process

The cleanup runs daily at 3 AM and performs these steps:
1. **Aggregate Data**: Collects statistics from jobs older than 7 days
2. **Store Analytics**: Saves aggregated data to `extraction_analytics` table
3. **Delete Files**: Removes associated storage files (icons, metadata, etc.)
4. **Delete Records**: Removes old job records from database

### 3. Analytics Views

Convenient views for reporting:
- `extraction_analytics_daily`: Daily aggregated statistics
- `extraction_analytics_monthly`: Monthly aggregated statistics

## Usage

### Automatic Cleanup (Celery Beat)

The cleanup runs automatically via Celery Beat:
```python
# Runs daily at 3 AM
'cleanup-old-extraction-jobs': {
    'task': 'worker.tasks.analytics_cleanup.cleanup_with_analytics',
    'schedule': crontab(hour=3, minute=0),
    'kwargs': {'retention_days': 7}
}
```

### Manual Cleanup

Use the management script:
```bash
# Check what would be deleted (dry run)
python api/scripts/manage_cleanup.py cleanup --dry-run

# Perform cleanup with custom retention
python api/scripts/manage_cleanup.py cleanup -r 14  # Keep 14 days

# Force cleanup without confirmation
python api/scripts/manage_cleanup.py cleanup --force
```

### View Analytics

Generate analytics reports:
```bash
# Daily analytics for last 30 days
python api/scripts/manage_cleanup.py analytics

# Weekly analytics for specific period
python api/scripts/manage_cleanup.py analytics -s 2024-01-01 -e 2024-01-31 -g week

# Export as JSON
python api/scripts/manage_cleanup.py analytics -f json > analytics.json

# Export as CSV
python api/scripts/manage_cleanup.py analytics -f csv > analytics.csv
```

### Check Current Status

```bash
# Check jobs older than 7 days
python api/scripts/manage_cleanup.py check

# Check jobs older than 30 days
python api/scripts/manage_cleanup.py check -d 30

# View cleanup schedule
python api/scripts/manage_cleanup.py schedule
```

## Database Migration

Apply the migration to set up analytics tables:
```bash
# Using Alembic
alembic upgrade head

# Or manually
psql -U postgres -d iconextractor < migrations/003_partition_extraction_jobs.sql
```

## Configuration

### Environment Variables

```bash
# Retention period (days)
JOB_RETENTION_DAYS=7

# Cleanup schedule (cron expression)
CLEANUP_SCHEDULE="0 3 * * *"

# Analytics aggregation interval
ANALYTICS_AGGREGATION_INTERVAL=3600  # 1 hour
```

### Celery Queues

The system uses separate queues for different tasks:
- `cleanup`: For deletion operations
- `analytics`: For report generation
- `extraction`: For normal job processing

Start workers:
```bash
# Cleanup worker
celery -A worker.celery_app worker -Q cleanup -n cleanup@%h

# Analytics worker
celery -A worker.celery_app worker -Q analytics -n analytics@%h

# Beat scheduler
celery -A worker.celery_app beat
```

## Performance Considerations

### 1. Aggregation Performance

The aggregation function uses efficient SQL queries:
- Groups by hour to balance granularity and storage
- Uses PostgreSQL's native JSON functions
- Creates unique indexes to prevent duplicates

### 2. Cleanup Performance

- Deletes are batched to avoid long transactions
- File deletions happen asynchronously
- Foreign key cascades handle related records

### 3. Query Optimization

Analytics queries benefit from:
- Composite indexes on (date, user_id, api_key_id)
- Materialized views for common queries
- Partitioning for very large datasets (future)

## Monitoring

### Health Checks

Monitor cleanup health:
```python
# In your monitoring system
GET /api/v1/admin/system/cleanup-status

{
    "last_cleanup": "2024-01-15T03:00:00Z",
    "jobs_deleted_last_run": 15420,
    "analytics_rows_total": 185000,
    "next_scheduled_cleanup": "2024-01-16T03:00:00Z",
    "status": "healthy"
}
```

### Metrics

Key metrics to track:
- Cleanup duration
- Number of jobs deleted
- Storage space freed
- Analytics query performance
- Failed cleanup attempts

### Alerts

Set up alerts for:
- Cleanup failures
- Unusually long cleanup times
- Disk space issues
- Analytics aggregation errors

## Troubleshooting

### Common Issues

1. **Cleanup Taking Too Long**
   - Increase `task_time_limit` in Celery config
   - Consider more frequent cleanups
   - Check for database locks

2. **Analytics Data Missing**
   - Verify aggregation ran before deletion
   - Check for unique constraint violations
   - Review error logs

3. **Storage Not Freed**
   - Check file deletion permissions
   - Verify storage service configuration
   - Look for orphaned files

### Recovery Procedures

If cleanup fails:
```bash
# Re-aggregate missing data
python -c "
from worker.tasks.analytics_cleanup import aggregate_extraction_jobs
from datetime import datetime, timedelta
start = datetime(2024, 1, 1)
end = datetime(2024, 1, 8)
aggregate_extraction_jobs(start, end)
"

# Retry file cleanup
python api/scripts/manage_cleanup.py cleanup --dry-run
python api/scripts/manage_cleanup.py cleanup --force
```

## Future Enhancements

### 1. Table Partitioning

For very large datasets, implement monthly partitions:
```sql
-- Convert to partitioned table
ALTER TABLE extraction_jobs 
PARTITION BY RANGE (created_at);

-- Create partitions automatically
SELECT create_monthly_partition('extraction_jobs', '2024-01-01'::date);
```

### 2. Archival Storage

Move old analytics to cheaper storage:
- Export to Parquet files
- Store in S3 Glacier
- Query with Athena/BigQuery

### 3. Real-time Analytics

Implement streaming analytics:
- Use Kafka for job events
- Process with Flink/Spark
- Store in time-series database

## Best Practices

1. **Monitor Cleanup Performance**: Track execution time and resource usage
2. **Verify Analytics**: Periodically validate aggregated data accuracy
3. **Test Recovery**: Practice restoration procedures
4. **Document Changes**: Update this guide when modifying the system
5. **Backup Before Major Changes**: Always backup before schema modifications

## Security Considerations

- Cleanup tasks require admin privileges
- Analytics data may contain sensitive information
- Implement row-level security for multi-tenant systems
- Audit cleanup operations
- Encrypt analytics data at rest