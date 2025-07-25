-- Fix the cleanup function with proper SQL syntax
CREATE OR REPLACE FUNCTION cleanup_old_extraction_jobs_with_files(retention_days INTEGER DEFAULT 7)
RETURNS TABLE(
    jobs_deleted INTEGER,
    webhooks_deleted INTEGER,
    batch_items_deleted INTEGER,
    analytics_rows_created INTEGER,
    files_to_delete TEXT[]
) AS $$
DECLARE
    cutoff_date TIMESTAMP;
    job_count INTEGER;
    webhook_count INTEGER;
    batch_count INTEGER;
    analytics_count INTEGER;
    file_keys TEXT[];
BEGIN
    -- Calculate cutoff date
    cutoff_date := CURRENT_TIMESTAMP - (retention_days || ' days')::INTERVAL;
    
    -- First, aggregate data for analytics
    analytics_count := aggregate_extraction_jobs(
        cutoff_date - INTERVAL '1 day',
        cutoff_date
    );
    
    -- Collect file keys that need to be deleted (simplified approach)
    WITH file_collection AS (
        SELECT 
            ej.image_key as file_key
        FROM extraction_jobs ej
        WHERE ej.created_at < cutoff_date
          AND ej.image_key IS NOT NULL
          AND ej.image_key != ''
        
        UNION ALL
        
        SELECT 
            ej.original_file_key as file_key
        FROM extraction_jobs ej
        WHERE ej.created_at < cutoff_date
          AND ej.original_file_key IS NOT NULL
          AND ej.original_file_key != ''
        
        UNION ALL
        
        SELECT 
            ej.processed_file_key as file_key
        FROM extraction_jobs ej
        WHERE ej.created_at < cutoff_date
          AND ej.processed_file_key IS NOT NULL
          AND ej.processed_file_key != ''
        
        UNION ALL
        
        SELECT 
            ej.result_data->>'showcase' as file_key
        FROM extraction_jobs ej
        WHERE ej.created_at < cutoff_date
          AND ej.result_data IS NOT NULL
          AND ej.result_data ? 'showcase'
          AND ej.result_data->>'showcase' IS NOT NULL
          AND ej.result_data->>'showcase' != ''
        
        UNION ALL
        
        SELECT 
            ej.intermediate_result->>'storage_key' as file_key
        FROM extraction_jobs ej
        WHERE ej.created_at < cutoff_date
          AND ej.intermediate_result IS NOT NULL
          AND ej.intermediate_result ? 'storage_key'
          AND ej.intermediate_result->>'storage_key' IS NOT NULL
          AND ej.intermediate_result->>'storage_key' != ''
    )
    SELECT ARRAY_AGG(DISTINCT file_key) INTO file_keys
    FROM file_collection
    WHERE file_key IS NOT NULL;
    
    -- Initialize counts
    batch_count := 0;
    webhook_count := 0;
    
    -- Delete webhook deliveries for old jobs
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
    
    RETURN QUERY SELECT job_count, webhook_count, batch_count, analytics_count, COALESCE(file_keys, ARRAY[]::TEXT[]);
END;
$$ LANGUAGE plpgsql;