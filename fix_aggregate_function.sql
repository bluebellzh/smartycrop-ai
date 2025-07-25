-- Fix the aggregate function to use lowercase enum values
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
        NULL as avg_processing_time_ms,  -- No processing_time_ms column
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
        0 as single_step_count,  -- No processing_step column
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