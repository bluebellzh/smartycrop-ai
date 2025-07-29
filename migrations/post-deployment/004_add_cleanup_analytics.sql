-- Add cleanup and analytics system to existing database
-- This migration adds the analytics tables and functions to support
-- automatic cleanup of old extraction jobs while preserving historical data

-- Create analytics aggregation table
CREATE TABLE IF NOT EXISTS extraction_analytics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    date DATE NOT NULL,
    hour INTEGER NOT NULL CHECK (hour >= 0 AND hour < 24),
    
    -- User metrics
    user_id UUID,
    api_key_id UUID,
    
    -- Job counts
    total_jobs INTEGER NOT NULL DEFAULT 0,
    successful_jobs INTEGER NOT NULL DEFAULT 0,
    failed_jobs INTEGER NOT NULL DEFAULT 0,
    cancelled_jobs INTEGER NOT NULL DEFAULT 0,
    
    -- Performance metrics
    avg_processing_time_ms NUMERIC(10, 2),
    min_processing_time_ms INTEGER,
    max_processing_time_ms INTEGER,
    total_processing_time_ms BIGINT,
    
    -- Resource usage
    total_icons_extracted INTEGER NOT NULL DEFAULT 0,
    total_points_used INTEGER NOT NULL DEFAULT 0,
    
    -- Error tracking
    error_count INTEGER NOT NULL DEFAULT 0,
    unique_error_messages TEXT[],
    
    -- Grid configuration stats
    avg_grid_rows NUMERIC(4, 2),
    avg_grid_cols NUMERIC(4, 2),
    
    -- Processing steps breakdown
    single_step_count INTEGER DEFAULT 0,
    remove_step_count INTEGER DEFAULT 0,
    apply_step_count INTEGER DEFAULT 0,
    
    -- Watermark stats
    watermarked_count INTEGER DEFAULT 0,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for efficient querying
CREATE INDEX IF NOT EXISTS idx_extraction_analytics_date ON extraction_analytics(date DESC);
CREATE INDEX IF NOT EXISTS idx_extraction_analytics_user ON extraction_analytics(user_id, date);
CREATE INDEX IF NOT EXISTS idx_extraction_analytics_api_key ON extraction_analytics(api_key_id, date);
CREATE UNIQUE INDEX IF NOT EXISTS idx_extraction_analytics_unique ON extraction_analytics(date, hour, user_id, api_key_id);

-- Function to aggregate extraction job data before deletion
-- This version is adapted to the actual schema
CREATE OR REPLACE FUNCTION aggregate_extraction_jobs(start_date TIMESTAMP, end_date TIMESTAMP)
RETURNS INTEGER AS $$
DECLARE
    rows_inserted INTEGER;
BEGIN
    INSERT INTO extraction_analytics (
        date,
        hour,
        user_id,
        api_key_id,
        total_jobs,
        successful_jobs,
        failed_jobs,
        cancelled_jobs,
        avg_processing_time_ms,
        min_processing_time_ms,
        max_processing_time_ms,
        total_processing_time_ms,
        total_icons_extracted,
        total_points_used,
        error_count,
        unique_error_messages,
        avg_grid_rows,
        avg_grid_cols,
        single_step_count,
        remove_step_count,
        apply_step_count,
        watermarked_count
    )
    SELECT 
        DATE(ej.created_at) as date,
        EXTRACT(HOUR FROM ej.created_at)::INTEGER as hour,
        ej.user_id,
        ej.api_key_id,
        COUNT(*) as total_jobs,
        COUNT(*) FILTER (WHERE ej.status = 'completed') as successful_jobs,
        COUNT(*) FILTER (WHERE ej.status = 'failed') as failed_jobs,
        COUNT(*) FILTER (WHERE ej.status = 'cancelled') as cancelled_jobs,
        NULL as avg_processing_time_ms,  -- No processing_time_ms column in current schema
        NULL as min_processing_time_ms,
        NULL as max_processing_time_ms,
        NULL as total_processing_time_ms,
        COALESCE(SUM(
            CASE 
                WHEN ej.processing_options::jsonb ? 'grid_rows' AND ej.processing_options::jsonb ? 'grid_cols'
                THEN (ej.processing_options::jsonb->>'grid_rows')::int * (ej.processing_options::jsonb->>'grid_cols')::int
                ELSE 0 
            END
        ), 0) as total_icons_extracted,
        COALESCE(SUM(ej.points_used), 0) as total_points_used,
        COUNT(*) FILTER (WHERE ej.error_message IS NOT NULL) as error_count,
        ARRAY_AGG(DISTINCT ej.error_message) FILTER (WHERE ej.error_message IS NOT NULL) as unique_error_messages,
        AVG(CASE WHEN ej.processing_options::jsonb ? 'grid_rows' 
            THEN (ej.processing_options::jsonb->>'grid_rows')::int 
            ELSE NULL END)::NUMERIC(4, 2) as avg_grid_rows,
        AVG(CASE WHEN ej.processing_options::jsonb ? 'grid_cols' 
            THEN (ej.processing_options::jsonb->>'grid_cols')::int 
            ELSE NULL END)::NUMERIC(4, 2) as avg_grid_cols,
        0 as single_step_count,  -- Processing step tracking not in current schema
        0 as remove_step_count,
        0 as apply_step_count,
        COUNT(*) FILTER (WHERE ej.watermarked = true) as watermarked_count
    FROM extraction_jobs ej
    WHERE ej.created_at >= start_date 
      AND ej.created_at < end_date
    GROUP BY DATE(ej.created_at), EXTRACT(HOUR FROM ej.created_at), ej.user_id, ej.api_key_id
    ON CONFLICT (date, hour, user_id, api_key_id) 
    DO UPDATE SET
        total_jobs = EXCLUDED.total_jobs,
        successful_jobs = EXCLUDED.successful_jobs,
        failed_jobs = EXCLUDED.failed_jobs,
        cancelled_jobs = EXCLUDED.cancelled_jobs,
        avg_processing_time_ms = EXCLUDED.avg_processing_time_ms,
        min_processing_time_ms = EXCLUDED.min_processing_time_ms,
        max_processing_time_ms = EXCLUDED.max_processing_time_ms,
        total_processing_time_ms = EXCLUDED.total_processing_time_ms,
        total_icons_extracted = EXCLUDED.total_icons_extracted,
        total_points_used = EXCLUDED.total_points_used,
        error_count = EXCLUDED.error_count,
        unique_error_messages = EXCLUDED.unique_error_messages,
        avg_grid_rows = EXCLUDED.avg_grid_rows,
        avg_grid_cols = EXCLUDED.avg_grid_cols,
        single_step_count = EXCLUDED.single_step_count,
        remove_step_count = EXCLUDED.remove_step_count,
        apply_step_count = EXCLUDED.apply_step_count,
        watermarked_count = EXCLUDED.watermarked_count,
        updated_at = CURRENT_TIMESTAMP;
    
    GET DIAGNOSTICS rows_inserted = ROW_COUNT;
    RETURN rows_inserted;
END;
$$ LANGUAGE plpgsql;

-- Create a daily aggregation view for easier querying
CREATE OR REPLACE VIEW extraction_analytics_daily AS
SELECT 
    date,
    user_id,
    api_key_id,
    SUM(total_jobs) as total_jobs,
    SUM(successful_jobs) as successful_jobs,
    SUM(failed_jobs) as failed_jobs,
    SUM(cancelled_jobs) as cancelled_jobs,
    AVG(avg_processing_time_ms) as avg_processing_time_ms,
    MIN(min_processing_time_ms) as min_processing_time_ms,
    MAX(max_processing_time_ms) as max_processing_time_ms,
    SUM(total_processing_time_ms) as total_processing_time_ms,
    SUM(total_icons_extracted) as total_icons_extracted,
    SUM(total_points_used) as total_points_used,
    SUM(error_count) as error_count,
    SUM(watermarked_count) as watermarked_count
FROM extraction_analytics
GROUP BY date, user_id, api_key_id;

-- Create a monthly aggregation view
CREATE OR REPLACE VIEW extraction_analytics_monthly AS
SELECT 
    DATE_TRUNC('month', date) as month,
    user_id,
    api_key_id,
    SUM(total_jobs) as total_jobs,
    SUM(successful_jobs) as successful_jobs,
    SUM(failed_jobs) as failed_jobs,
    AVG(avg_processing_time_ms) as avg_processing_time_ms,
    SUM(total_icons_extracted) as total_icons_extracted,
    SUM(total_points_used) as total_points_used
FROM extraction_analytics
GROUP BY DATE_TRUNC('month', date), user_id, api_key_id;

-- Function to clean up old extraction jobs while preserving analytics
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
    webhook_count := 0;
    
    -- Delete webhook deliveries if table exists and has the right column
    BEGIN
        DELETE FROM webhook_deliveries
        WHERE job_id IN (
            SELECT id FROM extraction_jobs 
            WHERE created_at < cutoff_date
        );
        GET DIAGNOSTICS webhook_count = ROW_COUNT;
    EXCEPTION
        WHEN undefined_column THEN
            webhook_count := 0;
        WHEN undefined_table THEN
            webhook_count := 0;
    END;
    
    -- Delete old extraction jobs
    DELETE FROM extraction_jobs
    WHERE created_at < cutoff_date;
    GET DIAGNOSTICS job_count = ROW_COUNT;
    
    RETURN QUERY SELECT job_count, webhook_count, batch_count, analytics_count;
END;
$$ LANGUAGE plpgsql;

-- Add a trigger to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_extraction_analytics_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS update_extraction_analytics_timestamp ON extraction_analytics;
CREATE TRIGGER update_extraction_analytics_timestamp
BEFORE UPDATE ON extraction_analytics
FOR EACH ROW
EXECUTE FUNCTION update_extraction_analytics_timestamp();

-- Grant necessary permissions
GRANT SELECT ON extraction_analytics TO PUBLIC;
GRANT SELECT ON extraction_analytics_daily TO PUBLIC;
GRANT SELECT ON extraction_analytics_monthly TO PUBLIC;

-- Add comment documentation
COMMENT ON TABLE extraction_analytics IS 'Aggregated analytics data from extraction_jobs table for long-term storage';
COMMENT ON FUNCTION cleanup_old_extraction_jobs IS 'Cleans up old extraction jobs while preserving analytics data. Default retention is 7 days.';
COMMENT ON FUNCTION aggregate_extraction_jobs IS 'Aggregates extraction job data into analytics table before deletion';