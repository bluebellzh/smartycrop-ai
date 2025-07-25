-- Icon Extractor Database Schema v6
-- This version includes:
-- - Fixed password column naming (password_hash instead of hashed_password)
-- - Added missing user columns (auth_provider_id, subscription_id, settings, preferences, deleted_at)
-- - Complete schema matching Python models (fixed schema mismatch)
-- - Full cleanup/analytics system for automated log management  
-- - Enhanced file deletion support for storage cleanup
-- - All required columns for proper file management

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create custom types
CREATE TYPE user_status AS ENUM ('active', 'suspended', 'inactive');
CREATE TYPE auth_provider AS ENUM ('email', 'google', 'facebook', 'apple');
CREATE TYPE extraction_mode AS ENUM ('icon_extraction', 'portrait_removal', 'object_segmentation');
CREATE TYPE job_status AS ENUM ('pending', 'processing', 'completed', 'failed', 'cancelled');
CREATE TYPE payment_status AS ENUM ('pending', 'processing', 'succeeded', 'failed', 'cancelled', 'refunded');
DO $$ BEGIN
    CREATE TYPE subscription_status AS ENUM ('active', 'cancelled', 'past_due', 'unpaid', 'incomplete');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;
CREATE TYPE batch_status AS ENUM ('pending', 'processing', 'completed', 'failed', 'partial');
CREATE TYPE webhook_status AS ENUM ('pending', 'delivered', 'failed');
CREATE TYPE processing_step AS ENUM ('UPLOAD', 'VALIDATE', 'EXTRACT', 'ENHANCE', 'STORE', 'COMPLETE');

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255),  -- Changed from hashed_password
    full_name VARCHAR(255),
    avatar_url TEXT,  -- Changed to TEXT for longer URLs
    email_verified BOOLEAN NOT NULL DEFAULT FALSE,
    auth_provider auth_provider NOT NULL DEFAULT 'email',
    auth_provider_id VARCHAR(255),  -- Added for OAuth provider user ID
    status user_status NOT NULL DEFAULT 'active',
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    points_balance INTEGER NOT NULL DEFAULT 3,
    subscription_id UUID,  -- Added for subscription reference
    settings JSONB DEFAULT '{}',  -- Added for user settings
    preferences JSONB DEFAULT '{}',  -- Added for user preferences
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP,
    deleted_at TIMESTAMP,  -- Added for soft delete
    CONSTRAINT check_auth_provider CHECK (
        (auth_provider = 'email' AND password_hash IS NOT NULL) OR 
        (auth_provider IN ('google', 'apple', 'facebook') AND auth_provider_id IS NOT NULL)
    )
);

-- Create indexes for users
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_auth_provider ON users(auth_provider, auth_provider_id);
CREATE INDEX idx_users_status ON users(status);
CREATE INDEX idx_users_created ON users(created_at);

-- Refresh tokens table
CREATE TABLE IF NOT EXISTS refresh_tokens (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_used_at TIMESTAMP
);

-- Create indexes for refresh tokens
CREATE INDEX idx_refresh_tokens_user ON refresh_tokens(user_id);
CREATE INDEX idx_refresh_tokens_expires ON refresh_tokens(expires_at);

-- Email verifications table
CREATE TABLE IF NOT EXISTS email_verifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    verified_at TIMESTAMP
);

-- Create indexes for email verifications
CREATE INDEX idx_email_verifications_user ON email_verifications(user_id);
CREATE INDEX idx_email_verifications_expires ON email_verifications(expires_at);

-- Points transactions table with all required columns
CREATE TABLE IF NOT EXISTS points_transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type VARCHAR(20) NOT NULL,
    amount INTEGER NOT NULL,
    balance_after INTEGER NOT NULL,
    reference_type VARCHAR(50),
    reference_id UUID,
    payment_amount DECIMAL(10, 2),
    currency VARCHAR(3) DEFAULT 'USD',
    stripe_payment_intent_id VARCHAR(255),
    description TEXT,
    transaction_metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for points transactions
CREATE INDEX idx_points_transactions_user_id ON points_transactions(user_id);
CREATE INDEX idx_points_transactions_created ON points_transactions(created_at);
CREATE INDEX idx_points_transactions_reference ON points_transactions(reference_type, reference_id);
CREATE INDEX idx_points_transactions_stripe ON points_transactions(stripe_payment_intent_id);

-- Payments table
CREATE TABLE IF NOT EXISTS payments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type VARCHAR(20) NOT NULL,
    amount NUMERIC(10, 2) NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'usd',
    status payment_status NOT NULL,
    stripe_payment_intent_id VARCHAR(255) UNIQUE,
    stripe_payment_method_id VARCHAR(255),
    product_type VARCHAR(50),
    product_details JSONB DEFAULT '{}',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- Create indexes for payments
CREATE INDEX idx_payments_user_id ON payments(user_id);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_created ON payments(created_at);

-- Subscriptions table
CREATE TABLE IF NOT EXISTS subscriptions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    plan_id VARCHAR(50) NOT NULL,
    status subscription_status NOT NULL,
    stripe_subscription_id VARCHAR(255) UNIQUE,
    stripe_customer_id VARCHAR(255),
    current_period_start TIMESTAMP NOT NULL,
    current_period_end TIMESTAMP NOT NULL,
    cancel_at_period_end BOOLEAN DEFAULT FALSE,
    cancelled_at TIMESTAMP,
    points_per_period INTEGER NOT NULL,
    points_remaining INTEGER NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for subscriptions
CREATE INDEX idx_subscriptions_user_id ON subscriptions(user_id);
CREATE INDEX idx_subscriptions_status ON subscriptions(status);
CREATE INDEX idx_subscriptions_stripe ON subscriptions(stripe_subscription_id);

-- API keys table
CREATE TABLE IF NOT EXISTS api_keys (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    key_hash VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    permissions TEXT[] DEFAULT ARRAY['extract']::TEXT[],
    rate_limit INTEGER DEFAULT 60,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_used_at TIMESTAMP,
    expires_at TIMESTAMP
);

-- Create indexes for API keys
CREATE INDEX idx_api_keys_user_id ON api_keys(user_id);
CREATE INDEX idx_api_keys_active ON api_keys(is_active);

-- Extraction jobs table
-- Create processing step enum for extraction jobs
DO $$ BEGIN
    CREATE TYPE processingstep AS ENUM ('REMOVE', 'APPLY', 'SINGLE');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- Extraction jobs table with complete schema matching Python model
CREATE TABLE IF NOT EXISTS extraction_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    api_key_id UUID REFERENCES api_keys(id) ON DELETE SET NULL,
    mode extraction_mode NOT NULL,
    status job_status NOT NULL DEFAULT 'pending',
    current_step processing_step,
    step_progress INTEGER DEFAULT 0,
    processing_options JSONB DEFAULT '{}',
    error_message TEXT,
    original_filename VARCHAR(255),
    original_file_key VARCHAR(500),
    processed_file_key VARCHAR(500),
    watermarked BOOLEAN DEFAULT FALSE,
    points_used INTEGER DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    
    -- Additional columns matching Python model for proper file management
    image_url VARCHAR(1000),
    image_key VARCHAR(500),
    grid_rows INTEGER,
    grid_cols INTEGER,
    custom_grid_lines JSONB,
    export_formats JSONB DEFAULT '[]'::jsonb,
    webhook_url VARCHAR(1000),
    progress REAL DEFAULT 0.0,
    processing_time_ms INTEGER,
    user_metadata JSONB,
    celery_task_id VARCHAR(200),
    is_watermarked BOOLEAN DEFAULT FALSE,
    parent_job_id UUID REFERENCES extraction_jobs(id),
    background_config JSONB,
    processing_step processingstep DEFAULT 'SINGLE',
    result_data JSONB,
    intermediate_result JSONB
);

-- Create indexes for extraction jobs (including cleanup optimization)
CREATE INDEX idx_extraction_jobs_user_id ON extraction_jobs(user_id);
CREATE INDEX idx_extraction_jobs_status ON extraction_jobs(status);
CREATE INDEX idx_extraction_jobs_created ON extraction_jobs(created_at);
-- Additional index for cleanup queries
CREATE INDEX idx_extraction_jobs_created_status ON extraction_jobs(created_at, status);
-- Indexes for new columns
CREATE INDEX idx_extraction_jobs_image_key ON extraction_jobs(image_key);
CREATE INDEX idx_extraction_jobs_parent_job ON extraction_jobs(parent_job_id);
CREATE INDEX idx_extraction_jobs_processing_step ON extraction_jobs(processing_step);
CREATE INDEX idx_extraction_jobs_celery_task ON extraction_jobs(celery_task_id);

-- Batch jobs table
CREATE TABLE IF NOT EXISTS batch_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    api_key_id UUID REFERENCES api_keys(id) ON DELETE SET NULL,
    status batch_status NOT NULL DEFAULT 'pending',
    total_items INTEGER NOT NULL,
    completed_items INTEGER DEFAULT 0,
    failed_items INTEGER DEFAULT 0,
    processing_options JSONB DEFAULT '{}',
    results JSONB DEFAULT '[]',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP
);

-- Create indexes for batch jobs
CREATE INDEX idx_batch_jobs_user_id ON batch_jobs(user_id);
CREATE INDEX idx_batch_jobs_status ON batch_jobs(status);
CREATE INDEX idx_batch_jobs_created ON batch_jobs(created_at);

-- Watermark configs table
CREATE TABLE IF NOT EXISTS watermark_configs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    is_default BOOLEAN DEFAULT FALSE,
    text VARCHAR(255) NOT NULL DEFAULT 'SmartCrop AI',
    font_family VARCHAR(100) DEFAULT 'Arial',
    font_size_percentage INTEGER DEFAULT 5,
    font_color VARCHAR(9) DEFAULT '#FFFFFF80',
    opacity NUMERIC(3, 2) DEFAULT 0.5,
    rotation NUMERIC(4, 1) DEFAULT -45,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Webhooks table
CREATE TABLE IF NOT EXISTS webhooks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    url VARCHAR(500) NOT NULL,
    events TEXT[] NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    secret_key VARCHAR(255),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for webhooks
CREATE INDEX idx_webhooks_user_id ON webhooks(user_id);
CREATE INDEX idx_webhooks_active ON webhooks(is_active);

-- Webhook deliveries table
CREATE TABLE IF NOT EXISTS webhook_deliveries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    webhook_id UUID NOT NULL REFERENCES webhooks(id) ON DELETE CASCADE,
    job_id UUID REFERENCES extraction_jobs(id) ON DELETE CASCADE,  -- Add job reference for cleanup
    event_type VARCHAR(50) NOT NULL,
    payload JSONB NOT NULL,
    status webhook_status NOT NULL DEFAULT 'pending',
    attempts INTEGER DEFAULT 0,
    response_status INTEGER,
    response_body TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    delivered_at TIMESTAMP,
    next_retry_at TIMESTAMP
);

-- Create indexes for webhook deliveries
CREATE INDEX idx_webhook_deliveries_webhook ON webhook_deliveries(webhook_id);
CREATE INDEX idx_webhook_deliveries_job ON webhook_deliveries(job_id);
CREATE INDEX idx_webhook_deliveries_status ON webhook_deliveries(status);
CREATE INDEX idx_webhook_deliveries_retry ON webhook_deliveries(next_retry_at);

-- ============================================================================
-- CLEANUP AND ANALYTICS SYSTEM
-- ============================================================================

-- Analytics aggregation table for long-term data storage
CREATE TABLE IF NOT EXISTS extraction_analytics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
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

-- Create indexes for efficient analytics queries
CREATE INDEX idx_extraction_analytics_date ON extraction_analytics(date DESC);
CREATE INDEX idx_extraction_analytics_user ON extraction_analytics(user_id, date);
CREATE INDEX idx_extraction_analytics_api_key ON extraction_analytics(api_key_id, date);
CREATE UNIQUE INDEX idx_extraction_analytics_unique ON extraction_analytics(date, hour, user_id, api_key_id);

-- Daily aggregation view for easier querying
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

-- Monthly aggregation view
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

-- Function to aggregate extraction job data before deletion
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
    
    RETURN QUERY SELECT job_count, webhook_count, batch_count, analytics_count;
END;
$$ LANGUAGE plpgsql;

-- Enhanced cleanup function with file collection for proper storage cleanup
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

-- ============================================================================
-- TRIGGERS AND FUNCTIONS
-- ============================================================================

-- Create update timestamp trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Analytics timestamp update function
CREATE OR REPLACE FUNCTION update_extraction_analytics_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply update triggers to relevant tables
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_subscriptions_updated_at BEFORE UPDATE ON subscriptions FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_watermark_configs_updated_at BEFORE UPDATE ON watermark_configs FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_webhooks_updated_at BEFORE UPDATE ON webhooks FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_extraction_analytics_timestamp BEFORE UPDATE ON extraction_analytics FOR EACH ROW EXECUTE FUNCTION update_extraction_analytics_timestamp();

-- ============================================================================
-- PERMISSIONS AND DOCUMENTATION
-- ============================================================================

-- Grant necessary permissions for analytics views
GRANT SELECT ON extraction_analytics TO PUBLIC;
GRANT SELECT ON extraction_analytics_daily TO PUBLIC;
GRANT SELECT ON extraction_analytics_monthly TO PUBLIC;

-- Add documentation comments
COMMENT ON TABLE extraction_analytics IS 'Aggregated analytics data from extraction_jobs table for long-term storage. Preserves historical data after job cleanup.';
COMMENT ON FUNCTION cleanup_old_extraction_jobs IS 'Cleans up old extraction jobs while preserving analytics data. Default retention is 7 days. Called automatically by Celery Beat.';
COMMENT ON FUNCTION cleanup_old_extraction_jobs_with_files IS 'Enhanced cleanup function that collects file keys before deletion for proper storage cleanup. Used by Python cleanup tasks to delete both database records and associated files.';
COMMENT ON FUNCTION aggregate_extraction_jobs IS 'Aggregates extraction job data into analytics table before deletion. Groups data by date and hour for efficient storage.';
COMMENT ON VIEW extraction_analytics_daily IS 'Daily aggregated view of extraction analytics for easier reporting and visualization.';
COMMENT ON VIEW extraction_analytics_monthly IS 'Monthly aggregated view of extraction analytics for trend analysis and long-term reporting.';

-- ============================================================================
-- DEFAULT DATA
-- ============================================================================

-- Insert default watermark config
INSERT INTO watermark_configs (name, is_default) VALUES ('Default', true) ON CONFLICT DO NOTHING;

-- Insert initial analytics data to test the system
-- (This is just a placeholder - real data will come from actual jobs)
INSERT INTO extraction_analytics (
    date, hour, user_id, api_key_id, 
    total_jobs, successful_jobs, failed_jobs, cancelled_jobs,
    total_icons_extracted, total_points_used, error_count, watermarked_count
) VALUES (
    CURRENT_DATE, EXTRACT(HOUR FROM CURRENT_TIMESTAMP)::INTEGER, NULL, NULL,
    0, 0, 0, 0, 0, 0, 0, 0
) ON CONFLICT DO NOTHING;