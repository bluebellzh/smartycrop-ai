-- Fix cleanup function to handle missing tables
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
    webhook_count INTEGER;
    batch_count INTEGER;
    analytics_count INTEGER;
BEGIN
    -- Calculate cutoff date
    cutoff_date := CURRENT_TIMESTAMP - (retention_days || ' days')::INTERVAL;
    
    -- First, aggregate data for analytics
    analytics_count := aggregate_extraction_jobs(
        cutoff_date - INTERVAL '1 day',  -- Aggregate one extra day to ensure no data loss
        cutoff_date
    );
    
    -- Initialize counts
    batch_count := 0;
    
    -- Delete webhook deliveries if table exists
    IF EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'webhook_deliveries') THEN
        DELETE FROM webhook_deliveries
        WHERE extraction_job_id IN (
            SELECT id FROM extraction_jobs 
            WHERE created_at < cutoff_date
        );
        GET DIAGNOSTICS webhook_count = ROW_COUNT;
    ELSE
        webhook_count := 0;
    END IF;
    
    -- Delete old extraction jobs
    DELETE FROM extraction_jobs
    WHERE created_at < cutoff_date;
    GET DIAGNOSTICS job_count = ROW_COUNT;
    
    RETURN QUERY SELECT job_count, webhook_count, batch_count, analytics_count;
END;
$$ LANGUAGE plpgsql;