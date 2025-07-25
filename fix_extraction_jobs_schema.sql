-- Fix extraction_jobs table schema to match Python model
-- This adds the missing columns needed for proper file storage and cleanup

BEGIN;

-- Add missing columns to extraction_jobs table
ALTER TABLE extraction_jobs 
ADD COLUMN IF NOT EXISTS image_key VARCHAR(500),
ADD COLUMN IF NOT EXISTS result_data JSONB,
ADD COLUMN IF NOT EXISTS intermediate_result JSONB,
ADD COLUMN IF NOT EXISTS image_url VARCHAR(1000),
ADD COLUMN IF NOT EXISTS grid_rows INTEGER,
ADD COLUMN IF NOT EXISTS grid_cols INTEGER,
ADD COLUMN IF NOT EXISTS custom_grid_lines JSONB,
ADD COLUMN IF NOT EXISTS export_formats JSONB DEFAULT '[]'::jsonb,
ADD COLUMN IF NOT EXISTS webhook_url VARCHAR(1000),
ADD COLUMN IF NOT EXISTS progress REAL DEFAULT 0.0,
ADD COLUMN IF NOT EXISTS processing_time_ms INTEGER,
ADD COLUMN IF NOT EXISTS user_metadata JSONB,
ADD COLUMN IF NOT EXISTS celery_task_id VARCHAR(200),
ADD COLUMN IF NOT EXISTS is_watermarked BOOLEAN DEFAULT FALSE,
ADD COLUMN IF NOT EXISTS parent_job_id UUID REFERENCES extraction_jobs(id),
ADD COLUMN IF NOT EXISTS background_config JSONB;

-- Create enum for processing step if it doesn't exist
DO $$ BEGIN
    CREATE TYPE processingstep AS ENUM ('REMOVE', 'APPLY', 'SINGLE');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- Add processing_step column if it doesn't exist
ALTER TABLE extraction_jobs 
ADD COLUMN IF NOT EXISTS processing_step processingstep DEFAULT 'SINGLE';

-- Update existing jobs to have the correct processing step
UPDATE extraction_jobs 
SET processing_step = 'SINGLE' 
WHERE processing_step IS NULL;

-- Create indexes for the new columns
CREATE INDEX IF NOT EXISTS idx_extraction_jobs_image_key ON extraction_jobs(image_key);
CREATE INDEX IF NOT EXISTS idx_extraction_jobs_parent_job ON extraction_jobs(parent_job_id);
CREATE INDEX IF NOT EXISTS idx_extraction_jobs_processing_step ON extraction_jobs(processing_step);
CREATE INDEX IF NOT EXISTS idx_extraction_jobs_celery_task ON extraction_jobs(celery_task_id);

-- Update the cleanup function to handle the new columns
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
    
    -- Collect file keys that need to be deleted
    SELECT ARRAY(
        SELECT DISTINCT unnest(ARRAY[
            ej.image_key,
            ej.original_file_key,
            ej.processed_file_key
        ] || COALESCE(
            (SELECT ARRAY_AGG(value::text) 
             FROM jsonb_each_text(ej.result_data->'storage'->'icons') 
             WHERE ej.result_data ? 'storage'),
            ARRAY[]::text[]
        ) || ARRAY[
            ej.result_data->>'showcase',
            ej.result_data->>'metadata',
            ej.intermediate_result->>'storage_key'
        ])
        FROM extraction_jobs ej
        WHERE ej.created_at < cutoff_date
          AND unnest IS NOT NULL
          AND unnest != ''
    ) INTO file_keys;
    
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
    
    RETURN QUERY SELECT job_count, webhook_count, batch_count, analytics_count, file_keys;
END;
$$ LANGUAGE plpgsql;

COMMIT;

-- Show what was added
SELECT 'Schema update completed. Added columns:' as message;
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'extraction_jobs' 
  AND column_name IN ('image_key', 'result_data', 'intermediate_result', 'image_url', 'grid_rows', 'grid_cols', 'custom_grid_lines', 'export_formats', 'webhook_url', 'progress', 'processing_time_ms', 'user_metadata', 'celery_task_id', 'is_watermarked', 'parent_job_id', 'background_config', 'processing_step')
ORDER BY column_name;