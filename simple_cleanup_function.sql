-- Simple cleanup function without foreign table dependencies
CREATE OR REPLACE FUNCTION cleanup_old_extraction_jobs(retention_days INTEGER DEFAULT 7)
RETURNS TABLE(
    jobs_deleted INTEGER,
    webhooks_deleted INTEGER,
    batch_items_deleted INTEGER,
    analytics_rows_created INTEGER
) AS $$
DECLARE
    cutoff_date TIMESTAMP;
    job_count INTEGER;
    analytics_count INTEGER;
BEGIN
    -- Calculate cutoff date
    cutoff_date := CURRENT_TIMESTAMP - (retention_days || ' days')::INTERVAL;
    
    -- First, aggregate data for analytics
    analytics_count := aggregate_extraction_jobs(
        cutoff_date - INTERVAL '1 day',
        cutoff_date
    );
    
    -- Delete old extraction jobs
    DELETE FROM extraction_jobs
    WHERE created_at < cutoff_date;
    GET DIAGNOSTICS job_count = ROW_COUNT;
    
    RETURN QUERY SELECT job_count, 0, 0, analytics_count;
END;
$$ LANGUAGE plpgsql;