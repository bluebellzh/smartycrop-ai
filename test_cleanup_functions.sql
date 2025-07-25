-- Test script for cleanup and analytics functions
-- Run this in psql: psql -U postgres -d iconextractor -f test_cleanup_functions.sql

\echo '=== Testing Cleanup and Analytics Functions ==='
\echo ''

-- 1. Check if analytics table exists
\echo '1. Checking if extraction_analytics table exists:'
SELECT EXISTS (
    SELECT FROM information_schema.tables 
    WHERE table_schema = 'public' 
    AND table_name = 'extraction_analytics'
) as analytics_table_exists;

-- 2. Check current job counts
\echo ''
\echo '2. Current extraction_jobs status:'
SELECT 
    COUNT(*) as total_jobs,
    COUNT(*) FILTER (WHERE created_at < NOW() - INTERVAL '7 days') as jobs_older_than_7_days,
    COUNT(*) FILTER (WHERE created_at < NOW() - INTERVAL '30 days') as jobs_older_than_30_days,
    COUNT(*) FILTER (WHERE status = 'COMPLETED') as completed_jobs,
    COUNT(*) FILTER (WHERE status = 'FAILED') as failed_jobs
FROM extraction_jobs;

-- 3. Check if aggregation function exists
\echo ''
\echo '3. Checking if aggregate_extraction_jobs function exists:'
SELECT EXISTS (
    SELECT FROM pg_proc 
    WHERE proname = 'aggregate_extraction_jobs'
) as aggregation_function_exists;

-- 4. Test aggregation (for jobs 8-7 days old)
\echo ''
\echo '4. Testing aggregation function (aggregating jobs 8-7 days old):'
SELECT aggregate_extraction_jobs(
    NOW() - INTERVAL '8 days',
    NOW() - INTERVAL '7 days'
) as rows_aggregated;

-- 5. Check analytics data
\echo ''
\echo '5. Analytics data summary:'
SELECT 
    COUNT(DISTINCT date) as days_with_data,
    MIN(date) as oldest_date,
    MAX(date) as newest_date,
    SUM(total_jobs) as total_jobs_aggregated,
    SUM(successful_jobs) as successful_jobs_aggregated,
    SUM(failed_jobs) as failed_jobs_aggregated
FROM extraction_analytics;

-- 6. Sample analytics data
\echo ''
\echo '6. Recent analytics data (last 5 days):'
SELECT 
    date,
    SUM(total_jobs) as jobs,
    SUM(successful_jobs) as success,
    SUM(failed_jobs) as failed,
    ROUND(AVG(avg_processing_time_ms)) as avg_time_ms,
    SUM(total_icons_extracted) as icons,
    SUM(total_points_used) as points
FROM extraction_analytics
WHERE date >= CURRENT_DATE - INTERVAL '5 days'
GROUP BY date
ORDER BY date DESC
LIMIT 5;

-- 7. Test cleanup function exists
\echo ''
\echo '7. Checking if cleanup_old_extraction_jobs function exists:'
SELECT EXISTS (
    SELECT FROM pg_proc 
    WHERE proname = 'cleanup_old_extraction_jobs'
) as cleanup_function_exists;

-- 8. Test cleanup (dry run - with 1000 day retention to see what would happen)
\echo ''
\echo '8. Testing cleanup function (dry run with 1000 day retention - should delete nothing):'
SELECT * FROM cleanup_old_extraction_jobs(1000);

-- 9. Check views
\echo ''
\echo '9. Checking analytics views:'
SELECT 
    'extraction_analytics_daily' as view_name,
    EXISTS (
        SELECT FROM information_schema.views 
        WHERE table_schema = 'public' 
        AND table_name = 'extraction_analytics_daily'
    ) as exists
UNION ALL
SELECT 
    'extraction_analytics_monthly' as view_name,
    EXISTS (
        SELECT FROM information_schema.views 
        WHERE table_schema = 'public' 
        AND table_name = 'extraction_analytics_monthly'
    ) as exists;

-- 10. Test daily view
\echo ''
\echo '10. Testing daily analytics view:'
SELECT 
    COUNT(*) as days,
    SUM(total_jobs) as total_jobs,
    MIN(date) as oldest_date,
    MAX(date) as newest_date
FROM extraction_analytics_daily
WHERE date >= CURRENT_DATE - INTERVAL '30 days';

\echo ''
\echo '✅ All tests completed!'
\echo ''
\echo 'To perform actual cleanup, run:'
\echo '  SELECT * FROM cleanup_old_extraction_jobs(7);'
\echo ''
\echo 'To aggregate specific date range, run:'
\echo '  SELECT aggregate_extraction_jobs(''2024-01-01''::timestamp, ''2024-01-08''::timestamp);'