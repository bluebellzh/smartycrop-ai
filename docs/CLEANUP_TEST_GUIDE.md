# Database Cleanup Testing Guide

## Overview

This guide explains how to test the database cleanup and analytics system to ensure it works properly before deploying to production.

## Test Scripts

### 1. **check_cleanup_setup.py**
Verifies that all required tables, views, and functions are properly installed.

```bash
python check_cleanup_setup.py
```

This script will:
- Check if all required tables exist
- Verify analytics views are created
- Test function execution
- Show current database statistics
- Optionally apply the migration

### 2. **test_cleanup_simple.py**
Creates fake data and tests the cleanup functions.

```bash
python test_cleanup_simple.py
```

This script will:
- Create 200 test extraction jobs distributed over 30 days
- Test the aggregation function
- Run cleanup with 7-day retention
- Verify analytics data is preserved
- Test edge cases

### 3. **test_cleanup_functions.sql**
SQL script for direct database testing.

```bash
psql -U postgres -d iconextractor -f test_cleanup_functions.sql
```

## Step-by-Step Testing Process

### Step 1: Apply Migration

First, ensure the analytics tables and functions are created:

```bash
# Using psql
psql -U postgres -d iconextractor < migrations/003_partition_extraction_jobs.sql

# Or using the check script
python check_cleanup_setup.py
# Then choose 'y' to apply migration
```

### Step 2: Verify Setup

```bash
python check_cleanup_setup.py
```

Expected output:
```
1. Checking tables:
   ✅ extraction_jobs
   ✅ extraction_analytics
   ✅ users
   ✅ api_keys
   ✅ webhook_deliveries

2. Checking views:
   ✅ extraction_analytics_daily
   ✅ extraction_analytics_monthly

3. Checking functions:
   ✅ aggregate_extraction_jobs
   ✅ cleanup_old_extraction_jobs
   ✅ create_monthly_partition
   ✅ update_extraction_analytics_timestamp
```

### Step 3: Create Test Data

```bash
python test_cleanup_simple.py
```

This creates test data and runs through various test scenarios.

### Step 4: Manual Testing

Test individual functions:

```sql
-- Connect to database
psql -U postgres -d iconextractor

-- Check job counts
SELECT 
    COUNT(*) as total,
    COUNT(*) FILTER (WHERE created_at < NOW() - INTERVAL '7 days') as old_jobs
FROM extraction_jobs;

-- Test aggregation
SELECT aggregate_extraction_jobs(
    NOW() - INTERVAL '8 days',
    NOW() - INTERVAL '7 days'
);

-- Check analytics
SELECT * FROM extraction_analytics 
ORDER BY date DESC 
LIMIT 10;

-- Test cleanup (dry run first)
BEGIN;
SELECT * FROM cleanup_old_extraction_jobs(7);
ROLLBACK;

-- Actual cleanup
SELECT * FROM cleanup_old_extraction_jobs(7);
```

### Step 5: Test Celery Tasks

```python
# Test task directly
from worker.tasks.analytics_cleanup import cleanup_with_analytics

# Dry run
result = cleanup_with_analytics.apply_async(
    kwargs={'retention_days': 7, 'dry_run': True}
).get()
print(result)

# Actual cleanup
result = cleanup_with_analytics.apply_async(
    kwargs={'retention_days': 7, 'dry_run': False}
).get()
print(result)
```

### Step 6: Test Management CLI

```bash
# Check what would be cleaned
python api/scripts/manage_cleanup.py check -d 7

# Dry run cleanup
python api/scripts/manage_cleanup.py cleanup --dry-run

# Generate analytics report
python api/scripts/manage_cleanup.py analytics

# View cleanup schedule
python api/scripts/manage_cleanup.py schedule
```

## Expected Test Results

### Successful Aggregation
```
Analytics rows created: 24  # (hours in a day)
```

### Successful Cleanup
```
Jobs deleted: 150
Webhooks deleted: 45
Batch items deleted: 0
Analytics rows created: 168  # (7 days * 24 hours)
```

### Analytics Preservation
- Old job records are deleted
- Analytics data remains in `extraction_analytics` table
- Views show aggregated data correctly

## Troubleshooting

### Common Issues

1. **"relation does not exist" errors**
   - Run the migration: `psql -U postgres -d iconextractor < migrations/003_partition_extraction_jobs.sql`

2. **"function does not exist" errors**
   - The migration didn't apply completely
   - Try running each CREATE FUNCTION statement individually

3. **No data in analytics table**
   - Ensure jobs exist before the cutoff date
   - Run aggregation manually: `SELECT aggregate_extraction_jobs(...)`

4. **Cleanup not deleting jobs**
   - Check if jobs are actually older than retention period
   - Verify foreign key constraints aren't blocking deletion

### Debug Queries

```sql
-- Check for blocking foreign keys
SELECT 
    tc.table_name, 
    kcu.column_name, 
    ccu.table_name AS foreign_table_name,
    ccu.column_name AS foreign_column_name 
FROM information_schema.table_constraints AS tc 
JOIN information_schema.key_column_usage AS kcu
  ON tc.constraint_name = kcu.constraint_name
JOIN information_schema.constraint_column_usage AS ccu
  ON ccu.constraint_name = tc.constraint_name
WHERE constraint_type = 'FOREIGN KEY' 
  AND ccu.table_name='extraction_jobs';

-- Check for long-running queries
SELECT pid, age(clock_timestamp(), query_start), usename, query 
FROM pg_stat_activity 
WHERE query != '<IDLE>' 
AND query NOT ILIKE '%pg_stat_activity%' 
ORDER BY query_start desc;

-- Check table sizes
SELECT 
    relname AS "Table",
    pg_size_pretty(pg_total_relation_size(relid)) AS "Size"
FROM pg_catalog.pg_statio_user_tables 
ORDER BY pg_total_relation_size(relid) DESC;
```

## Performance Benchmarks

On a typical system, expect:
- Aggregation: ~1000 jobs/second
- Cleanup: ~500 jobs/second (including file deletion)
- Analytics query: <100ms for date ranges under 30 days

## Production Deployment Checklist

- [ ] Run all test scripts successfully
- [ ] Verify analytics data is being preserved
- [ ] Test cleanup with production-like data volume
- [ ] Configure Celery Beat schedule
- [ ] Set up monitoring alerts
- [ ] Document retention policy
- [ ] Create backup before first production run
- [ ] Test recovery procedures