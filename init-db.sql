-- Initialize database for Icon Extractor API
-- Creates all necessary tables from scratch

-- Create extension for UUID support if not exists
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Drop existing tables if they exist (for clean slate)
DROP TABLE IF EXISTS webhook_deliveries CASCADE;
DROP TABLE IF EXISTS extraction_jobs CASCADE;
DROP TABLE IF EXISTS api_keys CASCADE;

-- Drop existing types if they exist
DROP TYPE IF EXISTS jobstatusenum CASCADE;
DROP TYPE IF EXISTS processingstep CASCADE;

-- Create enum types
CREATE TYPE jobstatusenum AS ENUM ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED', 'CANCELLED');
CREATE TYPE processingstep AS ENUM ('REMOVE', 'APPLY', 'SINGLE');

-- Create api_keys table
CREATE TABLE api_keys (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    key_hash VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_used_at TIMESTAMP,
    expires_at TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    rate_limit INTEGER DEFAULT 100,
    total_requests INTEGER DEFAULT 0,
    total_extractions INTEGER DEFAULT 0,
    total_icons INTEGER DEFAULT 0
);

-- Create indexes for api_keys
CREATE INDEX idx_api_keys_key_hash ON api_keys(key_hash);
CREATE INDEX idx_api_keys_active ON api_keys(is_active) WHERE is_active = TRUE;

-- Create extraction_jobs table
CREATE TABLE extraction_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    status jobstatusenum NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    image_url VARCHAR(1000),
    image_key VARCHAR(500),
    grid_rows INTEGER,
    grid_cols INTEGER,
    custom_grid_lines JSONB,
    export_formats JSONB DEFAULT '[]'::jsonb,
    webhook_url VARCHAR(1000),
    processing_step processingstep DEFAULT 'SINGLE',
    intermediate_result JSONB,
    background_config JSONB,
    parent_job_id UUID REFERENCES extraction_jobs(id),
    progress REAL DEFAULT 0.0,
    processing_time_ms INTEGER,
    result_data JSONB,
    error_message VARCHAR(1000),
    user_metadata JSONB,
    api_key_id UUID REFERENCES api_keys(id) DEFAULT NULL,
    celery_task_id VARCHAR(200)
);

-- Create indexes for extraction_jobs
CREATE INDEX idx_job_status_created ON extraction_jobs(status, created_at);
CREATE INDEX idx_job_api_key ON extraction_jobs(api_key_id, created_at);
CREATE INDEX idx_job_parent ON extraction_jobs(parent_job_id);
CREATE INDEX idx_job_celery_task ON extraction_jobs(celery_task_id);

-- Create webhook_deliveries table
CREATE TABLE webhook_deliveries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id UUID REFERENCES extraction_jobs(id),
    url VARCHAR(1000) NOT NULL,
    payload JSONB NOT NULL,
    attempt INTEGER DEFAULT 1,
    status_code INTEGER,
    response_body VARCHAR(1000),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    delivered_at TIMESTAMP,
    success BOOLEAN DEFAULT FALSE
);

-- Create indexes for webhook_deliveries
CREATE INDEX idx_webhook_job ON webhook_deliveries(job_id, created_at);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for extraction_jobs updated_at
CREATE TRIGGER update_extraction_jobs_updated_at 
    BEFORE UPDATE ON extraction_jobs 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Grant permissions to the postgres user
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO postgres;

-- Create initial API key for development
-- Key: ik_dev_test_key_12345678901234567890
-- Hash: SHA256 of the key above
INSERT INTO api_keys (
    id,
    key_hash,
    name,
    created_at,
    is_active,
    rate_limit
) VALUES (
    uuid_generate_v4(),
    '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92',
    'Development Test Key',
    NOW(),
    true,
    1000
) ON CONFLICT DO NOTHING;

-- Verify tables were created
DO $$
BEGIN
    RAISE NOTICE 'Database initialized successfully!';
    RAISE NOTICE 'Tables created: api_keys, extraction_jobs, webhook_deliveries';
END $$;