-- SmartyCrop Database Schema
-- This is the consolidated schema that includes all migrations up to version 006
-- Last updated: 2025-07-31

-- Set timezone to EST (Eastern Standard Time)
SET TIME ZONE 'America/New_York';

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Drop existing types if they exist (for clean installs)
DROP TYPE IF EXISTS job_status CASCADE;
DROP TYPE IF EXISTS processingstep CASCADE;
DROP TYPE IF EXISTS extraction_mode CASCADE;
DROP TYPE IF EXISTS user_status CASCADE;
DROP TYPE IF EXISTS auth_provider CASCADE;
DROP TYPE IF EXISTS payment_status CASCADE;
DROP TYPE IF EXISTS subscription_status CASCADE;

-- Create enum types
CREATE TYPE job_status AS ENUM ('pending', 'processing', 'completed', 'failed', 'cancelled');
CREATE TYPE processingstep AS ENUM ('REMOVE', 'APPLY', 'SINGLE');
CREATE TYPE extraction_mode AS ENUM ('icon_extraction', 'portrait_removal', 'object_segmentation');
CREATE TYPE user_status AS ENUM ('active', 'suspended', 'inactive');
CREATE TYPE auth_provider AS ENUM ('email', 'google', 'facebook', 'apple');
CREATE TYPE payment_status AS ENUM ('pending', 'processing', 'succeeded', 'failed', 'cancelled', 'refunded');
CREATE TYPE subscription_status AS ENUM ('active', 'cancelled', 'past_due', 'unpaid', 'incomplete');

-- Create api_keys table
CREATE TABLE IF NOT EXISTS api_keys (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    key_hash VARCHAR(100) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_used_at TIMESTAMP WITH TIME ZONE,
    expires_at TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    rate_limit INTEGER DEFAULT 100,
    total_requests INTEGER DEFAULT 0,
    total_extractions INTEGER DEFAULT 0,
    total_icons INTEGER DEFAULT 0
);

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    email_verified BOOLEAN NOT NULL DEFAULT FALSE,
    password_hash VARCHAR(255),  -- NULL for OAuth users
    full_name VARCHAR(255),
    avatar_url TEXT,
    auth_provider auth_provider NOT NULL DEFAULT 'email',
    auth_provider_id VARCHAR(255),
    status user_status NOT NULL DEFAULT 'active',
    role VARCHAR(20) NOT NULL DEFAULT 'user',
    points_balance INTEGER NOT NULL DEFAULT 3,
    subscription_id UUID,
    settings JSONB DEFAULT '{}',
    preferences JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP WITH TIME ZONE,
    deleted_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT check_auth_provider CHECK (
        (auth_provider = 'email' AND password_hash IS NOT NULL) OR 
        (auth_provider IN ('google', 'apple', 'facebook') AND auth_provider_id IS NOT NULL)
    )
);

-- Create extraction_jobs table
CREATE TABLE IF NOT EXISTS extraction_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    api_key_id UUID REFERENCES api_keys(id),
    mode extraction_mode DEFAULT 'icon_extraction' NULL,  -- Made optional with default
    status job_status NOT NULL DEFAULT 'pending',
    current_step VARCHAR(8),
    step_progress INTEGER,
    processing_options JSONB,
    error_message TEXT,
    original_filename VARCHAR(255),
    original_file_key VARCHAR(500),
    processed_file_key VARCHAR(500),
    watermarked BOOLEAN DEFAULT FALSE,
    points_used INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    
    -- Legacy columns for backward compatibility
    image_url VARCHAR(1000),
    image_key VARCHAR(500),
    grid_rows INTEGER,
    grid_cols INTEGER,
    custom_grid_lines JSONB,
    export_formats JSONB DEFAULT '[]',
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

-- Create subscriptions table
CREATE TABLE IF NOT EXISTS subscriptions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    plan_id VARCHAR(50) NOT NULL,
    status subscription_status NOT NULL DEFAULT 'active',
    stripe_subscription_id VARCHAR(255) UNIQUE,
    stripe_customer_id VARCHAR(255),
    points_per_period INTEGER NOT NULL,
    points_remaining INTEGER NOT NULL,
    current_period_start TIMESTAMP WITH TIME ZONE NOT NULL,
    current_period_end TIMESTAMP WITH TIME ZONE NOT NULL,
    cancelled_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Add foreign key for user subscription
ALTER TABLE users 
ADD CONSTRAINT fk_users_subscription 
FOREIGN KEY (subscription_id) REFERENCES subscriptions(id);

-- Create points_transactions table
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
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create payments table
CREATE TABLE IF NOT EXISTS payments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    type VARCHAR(20) NOT NULL,
    amount NUMERIC(10, 2) NOT NULL,
    currency VARCHAR(3) NOT NULL DEFAULT 'USD',
    status payment_status NOT NULL DEFAULT 'pending',
    stripe_payment_intent_id VARCHAR(255) UNIQUE,
    stripe_payment_method_id VARCHAR(255),
    product_type VARCHAR(50),
    product_details JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE
);

-- Create webhook_deliveries table
CREATE TABLE IF NOT EXISTS webhook_deliveries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id UUID REFERENCES extraction_jobs(id),
    url VARCHAR(1000) NOT NULL,
    payload JSONB NOT NULL,
    attempt INTEGER DEFAULT 1,
    status_code INTEGER,
    response_body VARCHAR(1000),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    delivered_at TIMESTAMP WITH TIME ZONE,
    success BOOLEAN DEFAULT FALSE
);

-- Create user_api_keys junction table
CREATE TABLE IF NOT EXISTS user_api_keys (
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    api_key_id UUID NOT NULL REFERENCES api_keys(id) ON DELETE CASCADE,
    is_primary BOOLEAN DEFAULT FALSE,
    permissions JSONB DEFAULT '["extract"]',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, api_key_id)
);

-- Create oauth_states table
CREATE TABLE IF NOT EXISTS oauth_states (
    state VARCHAR(255) PRIMARY KEY,
    provider VARCHAR(50) NOT NULL,
    redirect_uri TEXT,
    oauth_metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL
);

-- Create email_verification_tokens table
CREATE TABLE IF NOT EXISTS email_verification_tokens (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    used_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create watermark_configs table
CREATE TABLE IF NOT EXISTS watermark_configs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    is_default BOOLEAN DEFAULT FALSE,
    text VARCHAR(255) DEFAULT 'SmartyCrop' NOT NULL,
    font_family VARCHAR(100) DEFAULT 'Arial',
    font_size_percentage INTEGER DEFAULT 10,
    font_color VARCHAR(7) DEFAULT '#CCCCCC',
    opacity NUMERIC(3, 2) DEFAULT 0.3,
    rotation NUMERIC(5, 2) DEFAULT -45,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create email_logs table
CREATE TABLE IF NOT EXISTS email_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    to_email VARCHAR(255) NOT NULL,
    subject VARCHAR(255) NOT NULL,
    message_id VARCHAR(255),
    status VARCHAR(20) NOT NULL,
    error_message TEXT,
    sent_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX idx_api_keys_key_hash ON api_keys(key_hash);
CREATE INDEX idx_api_keys_active ON api_keys(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_extraction_jobs_status ON extraction_jobs(status, created_at);
CREATE INDEX idx_extraction_jobs_api_key ON extraction_jobs(api_key_id, created_at);
CREATE INDEX idx_extraction_jobs_user_id ON extraction_jobs(user_id);
CREATE INDEX idx_extraction_jobs_parent ON extraction_jobs(parent_job_id);
CREATE INDEX idx_extraction_jobs_celery_task ON extraction_jobs(celery_task_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_auth_provider ON users(auth_provider, auth_provider_id);
CREATE INDEX idx_users_status ON users(status);
CREATE INDEX idx_subscriptions_user_id ON subscriptions(user_id);
CREATE INDEX idx_subscriptions_status ON subscriptions(status);
CREATE INDEX idx_subscriptions_stripe_id ON subscriptions(stripe_subscription_id);
CREATE INDEX idx_points_transactions_user_id ON points_transactions(user_id);
CREATE INDEX idx_points_transactions_created ON points_transactions(created_at);
CREATE INDEX idx_points_transactions_reference ON points_transactions(reference_type, reference_id);
CREATE INDEX idx_points_transactions_stripe ON points_transactions(stripe_payment_intent_id);
CREATE INDEX idx_payments_user_id ON payments(user_id);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_stripe_id ON payments(stripe_payment_intent_id);
CREATE INDEX idx_webhook_job ON webhook_deliveries(job_id, created_at);
CREATE INDEX idx_oauth_states_expires_at ON oauth_states(expires_at);
CREATE INDEX idx_email_verification_token ON email_verification_tokens(token);
CREATE INDEX idx_email_verification_expires ON email_verification_tokens(expires_at);
CREATE INDEX idx_email_verification_user_id ON email_verification_tokens(user_id);
CREATE INDEX idx_email_logs_sent_at ON email_logs(sent_at);
CREATE INDEX idx_email_logs_status ON email_logs(status);
CREATE INDEX idx_email_logs_to_email ON email_logs(to_email);

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_subscriptions_updated_at 
    BEFORE UPDATE ON subscriptions 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_watermark_configs_updated_at 
    BEFORE UPDATE ON watermark_configs 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Grant permissions (adjust as needed for your setup)
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO postgres;

-- Create initial development API key (optional - remove for production)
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
) ON CONFLICT (key_hash) DO NOTHING;

-- Add default watermark config
INSERT INTO watermark_configs (
    name,
    is_default,
    text
) VALUES (
    'Default',
    true,
    'SmartyCrop'
) ON CONFLICT DO NOTHING;