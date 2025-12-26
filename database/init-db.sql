-- Consolidated Database Schema for IconExtractor/SmartyCrop
-- This script creates the complete database schema including all updates
-- Last updated: 2025-08-01

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Drop existing types if they exist
DROP TYPE IF EXISTS job_status CASCADE;
DROP TYPE IF EXISTS job_mode CASCADE;
DROP TYPE IF EXISTS processing_step CASCADE;
DROP TYPE IF EXISTS processingstep CASCADE;
DROP TYPE IF EXISTS extraction_mode CASCADE;
DROP TYPE IF EXISTS output_format CASCADE;
DROP TYPE IF EXISTS auth_provider CASCADE;
DROP TYPE IF EXISTS user_status CASCADE;
DROP TYPE IF EXISTS payment_status CASCADE;
DROP TYPE IF EXISTS subscription_status CASCADE;

-- Create enum types
CREATE TYPE job_status AS ENUM ('pending', 'processing', 'completed', 'failed', 'cancelled');
CREATE TYPE job_mode AS ENUM ('icon', 'grid', 'batch');
CREATE TYPE processing_step AS ENUM ('queued', 'downloading', 'extracting', 'optimizing', 'uploading', 'completed');
CREATE TYPE processingstep AS ENUM ('SINGLE', 'BACKGROUND_REMOVAL', 'BACKGROUND_APPLICATION', 'COMPLETED');
CREATE TYPE extraction_mode AS ENUM ('icon_extraction', 'portrait_removal', 'object_segmentation', 'background_replace');
CREATE TYPE output_format AS ENUM ('original', 'png', 'jpg', 'webp', 'svg');
CREATE TYPE auth_provider AS ENUM ('email', 'google', 'apple', 'facebook');
CREATE TYPE user_status AS ENUM ('active', 'suspended', 'deleted');
CREATE TYPE payment_status AS ENUM ('pending', 'processing', 'succeeded', 'completed', 'failed', 'cancelled', 'refunded');
CREATE TYPE subscription_status AS ENUM ('active', 'cancelled', 'expired', 'past_due');

-- Create tables

-- API Keys table (for backward compatibility)
CREATE TABLE IF NOT EXISTS api_keys (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    key_hash VARCHAR(100) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    last_used_at TIMESTAMP WITH TIME ZONE,
    expires_at TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    rate_limit INTEGER DEFAULT 100,
    total_requests INTEGER DEFAULT 0,
    total_extractions INTEGER DEFAULT 0,
    total_icons INTEGER DEFAULT 0
);

-- Users table with OAuth and Stripe support (updated to match User model)
CREATE TABLE IF NOT EXISTS users (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    email_verified BOOLEAN DEFAULT FALSE NOT NULL,
    password_hash VARCHAR(255),
    full_name VARCHAR(255),
    avatar_url TEXT,
    auth_provider auth_provider DEFAULT 'email' NOT NULL,
    auth_provider_id VARCHAR(255),
    status user_status DEFAULT 'active' NOT NULL,
    role VARCHAR(20) DEFAULT 'user' NOT NULL,
    points_balance INTEGER DEFAULT 3 NOT NULL,
    subscription_id UUID,
    stripe_customer_id VARCHAR(255),
    settings JSON DEFAULT '{}',
    preferences JSON DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    last_login_at TIMESTAMP WITH TIME ZONE,
    deleted_at TIMESTAMP WITH TIME ZONE
);

-- Extraction jobs table
CREATE TABLE IF NOT EXISTS extraction_jobs (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    api_key_id UUID,
    user_id UUID,
    mode extraction_mode DEFAULT 'icon_extraction' NOT NULL,
    status job_status DEFAULT 'pending' NOT NULL,
    processing_step processingstep DEFAULT 'SINGLE',
    -- Additional fields from database
    current_step processingstep,
    step_progress INTEGER DEFAULT 0,
    processing_options JSONB DEFAULT '{}',
    original_filename VARCHAR(255),
    original_file_key VARCHAR(500),
    processed_file_key VARCHAR(500),
    watermarked BOOLEAN DEFAULT FALSE,
    points_used INTEGER DEFAULT 0,
    -- Legacy fields for backward compatibility
    source_url TEXT,
    source_image_path TEXT,
    grid_size INTEGER,
    output_format output_format DEFAULT 'original' NOT NULL,
    optimization_level INTEGER DEFAULT 70,
    preserve_transparency BOOLEAN DEFAULT TRUE,
    webhook_url TEXT,
    result_data JSONB DEFAULT '{}' NOT NULL,
    error_message TEXT,
    processing_time_ms INTEGER,
    total_icons_extracted INTEGER DEFAULT 0,
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    -- Job configuration
    image_url VARCHAR(1000),
    image_key VARCHAR(500),
    grid_rows INTEGER,
    grid_cols INTEGER,
    custom_grid_lines JSONB,
    export_formats JSONB DEFAULT '[]',
    -- Background replacement fields
    intermediate_result JSONB,
    background_config JSONB,
    parent_job_id UUID,
    -- Progress tracking
    progress FLOAT DEFAULT 0.0,
    -- Metadata
    user_metadata JSONB,
    celery_task_id VARCHAR(200),
    is_watermarked BOOLEAN DEFAULT FALSE,
    CONSTRAINT fk_api_key FOREIGN KEY (api_key_id) REFERENCES api_keys(id) ON DELETE SET NULL,
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_parent_job FOREIGN KEY (parent_job_id) REFERENCES extraction_jobs(id) ON DELETE SET NULL,
    CONSTRAINT check_source CHECK (source_url IS NOT NULL OR source_image_path IS NOT NULL OR image_key IS NOT NULL)
);

-- Subscriptions table
CREATE TABLE IF NOT EXISTS subscriptions (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID NOT NULL,
    plan_id VARCHAR(50) DEFAULT 'free' NOT NULL,
    status subscription_status DEFAULT 'active' NOT NULL,
    stripe_subscription_id VARCHAR(255) UNIQUE,
    stripe_price_id VARCHAR(255),
    current_period_start TIMESTAMP WITH TIME ZONE,
    current_period_end TIMESTAMP WITH TIME ZONE,
    cancel_at_period_end BOOLEAN DEFAULT FALSE,
    cancelled_at TIMESTAMP WITH TIME ZONE,
    trial_end TIMESTAMP WITH TIME ZONE,
    monthly_credits INTEGER DEFAULT 0,
    credits_remaining INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Points transactions table
CREATE TABLE IF NOT EXISTS points_transactions (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID NOT NULL,
    amount INTEGER NOT NULL,
    type VARCHAR(50) NOT NULL,
    description TEXT,
    reference_type VARCHAR(50),
    reference_id UUID,
    balance_before INTEGER,
    balance_after INTEGER NOT NULL,
    payment_amount DECIMAL(10, 2),
    currency VARCHAR(3) DEFAULT 'USD',
    stripe_payment_intent_id VARCHAR(255),
    transaction_metadata JSONB DEFAULT '{}',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Payments table with Stripe integration
CREATE TABLE IF NOT EXISTS payments (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID NOT NULL,
    type VARCHAR(20) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD' NOT NULL,
    status payment_status DEFAULT 'pending' NOT NULL,
    stripe_payment_intent_id VARCHAR(255) UNIQUE,
    stripe_payment_method_id VARCHAR(255),
    stripe_event_id VARCHAR(255),
    plan_id VARCHAR(50),
    subscription_id UUID,
    product_type VARCHAR(50),
    product_details JSONB DEFAULT '{}',
    ip_address VARCHAR(45),
    user_agent VARCHAR(255),
    risk_score FLOAT,
    payment_metadata JSONB DEFAULT '{}',
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    completed_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_payments_subscription_id FOREIGN KEY (subscription_id) REFERENCES subscriptions(id) ON DELETE SET NULL
);

-- Webhook deliveries table
CREATE TABLE IF NOT EXISTS webhook_deliveries (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    job_id UUID NOT NULL,
    url TEXT NOT NULL,
    payload JSONB NOT NULL,
    attempt_number INTEGER DEFAULT 1 NOT NULL,
    success BOOLEAN DEFAULT FALSE NOT NULL,
    response_status INTEGER,
    response_body TEXT,
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    delivered_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT fk_job FOREIGN KEY (job_id) REFERENCES extraction_jobs(id) ON DELETE CASCADE
);

-- User API keys relationship table
CREATE TABLE IF NOT EXISTS user_api_keys (
    user_id UUID NOT NULL,
    api_key_id UUID NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    PRIMARY KEY (user_id, api_key_id),
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_api_key FOREIGN KEY (api_key_id) REFERENCES api_keys(id) ON DELETE CASCADE
);

-- OAuth states table for CSRF protection
CREATE TABLE IF NOT EXISTS oauth_states (
    state VARCHAR(255) PRIMARY KEY,
    provider VARCHAR(50) NOT NULL,
    redirect_uri TEXT,
    oauth_metadata JSON DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL
);

-- Email verification tokens table
CREATE TABLE IF NOT EXISTS email_verification_tokens (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID NOT NULL,
    token VARCHAR(255) NOT NULL UNIQUE,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    used_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Password reset tokens table
CREATE TABLE IF NOT EXISTS password_reset_tokens (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    user_id UUID NOT NULL,
    token VARCHAR(255) NOT NULL UNIQUE,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    used_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Watermark configurations table
CREATE TABLE IF NOT EXISTS watermark_configs (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    text VARCHAR(255) NOT NULL,
    font_family VARCHAR(100) DEFAULT 'Arial',
    font_size INTEGER DEFAULT 12,
    font_color VARCHAR(7) DEFAULT '#000000',
    opacity FLOAT DEFAULT 0.5,
    position VARCHAR(20) DEFAULT 'bottom-right',
    margin INTEGER DEFAULT 10,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- Email logs table
CREATE TABLE IF NOT EXISTS email_logs (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    to_email VARCHAR(255) NOT NULL,
    from_email VARCHAR(255),
    subject VARCHAR(500) NOT NULL,
    template_name VARCHAR(100),
    template_data JSONB,
    status VARCHAR(50) NOT NULL,
    provider VARCHAR(50),
    provider_message_id VARCHAR(255),
    message_id VARCHAR(255),
    error_message TEXT,
    sent_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- Payment security events table for fraud tracking
CREATE TABLE IF NOT EXISTS payment_security_events (
    id SERIAL PRIMARY KEY,
    user_id UUID NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    details JSONB NOT NULL,
    ip_address VARCHAR(45),
    user_agent VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    resolved BOOLEAN DEFAULT FALSE,
    resolved_at TIMESTAMP WITH TIME ZONE,
    resolved_by UUID,
    resolution_notes TEXT,
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_resolved_by FOREIGN KEY (resolved_by) REFERENCES users(id) ON DELETE SET NULL
);

-- Create indexes for performance

-- API Keys indexes
CREATE INDEX IF NOT EXISTS idx_api_keys_key_hash ON api_keys(key_hash);
CREATE INDEX IF NOT EXISTS idx_api_keys_is_active ON api_keys(is_active);

-- Users indexes
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_auth_provider_id ON users(auth_provider_id);
CREATE INDEX IF NOT EXISTS idx_users_auth_provider ON users(auth_provider);
CREATE INDEX IF NOT EXISTS idx_users_stripe_customer_id ON users(stripe_customer_id);

-- Extraction jobs indexes
CREATE INDEX IF NOT EXISTS idx_jobs_api_key_id ON extraction_jobs(api_key_id);
CREATE INDEX IF NOT EXISTS idx_jobs_user_id ON extraction_jobs(user_id);
CREATE INDEX IF NOT EXISTS idx_jobs_status ON extraction_jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_created_at ON extraction_jobs(created_at);
CREATE INDEX IF NOT EXISTS idx_jobs_webhook_url ON extraction_jobs(webhook_url) WHERE webhook_url IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_job_status_created ON extraction_jobs(status, created_at);
CREATE INDEX IF NOT EXISTS idx_job_api_key ON extraction_jobs(api_key_id, created_at);
CREATE INDEX IF NOT EXISTS idx_job_parent ON extraction_jobs(parent_job_id);
CREATE INDEX IF NOT EXISTS idx_extraction_jobs_user_id ON extraction_jobs(user_id);

-- Subscriptions indexes
CREATE INDEX IF NOT EXISTS idx_subscriptions_user_id ON subscriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_status ON subscriptions(status);
CREATE INDEX IF NOT EXISTS idx_subscriptions_stripe_id ON subscriptions(stripe_subscription_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_created_at ON subscriptions(created_at);
CREATE INDEX IF NOT EXISTS idx_subscriptions_cancelled_at ON subscriptions(cancelled_at);

-- Points transactions indexes
CREATE INDEX IF NOT EXISTS idx_points_tx_user_id ON points_transactions(user_id);
CREATE INDEX IF NOT EXISTS idx_points_tx_created_at ON points_transactions(created_at);
CREATE INDEX IF NOT EXISTS idx_points_tx_type ON points_transactions(type);
CREATE INDEX IF NOT EXISTS idx_points_transactions_reference ON points_transactions(reference_type, reference_id);
CREATE INDEX IF NOT EXISTS idx_points_transactions_stripe ON points_transactions(stripe_payment_intent_id);

-- Payments indexes
CREATE INDEX IF NOT EXISTS idx_payments_user_id ON payments(user_id);
CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status);
CREATE INDEX IF NOT EXISTS idx_payments_stripe_id ON payments(stripe_payment_intent_id);
CREATE UNIQUE INDEX IF NOT EXISTS idx_payments_stripe_event_id ON payments(stripe_event_id) WHERE stripe_event_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_payments_created_at ON payments(created_at);
CREATE INDEX IF NOT EXISTS idx_payments_plan_id ON payments(plan_id);
CREATE INDEX IF NOT EXISTS idx_payments_subscription_id ON payments(subscription_id);

-- Webhook deliveries indexes
CREATE INDEX IF NOT EXISTS idx_webhook_deliveries_job_id ON webhook_deliveries(job_id);
CREATE INDEX IF NOT EXISTS idx_webhook_deliveries_success ON webhook_deliveries(success);

-- OAuth states indexes
CREATE INDEX IF NOT EXISTS idx_oauth_states_expires_at ON oauth_states(expires_at);

-- Email verification tokens indexes
CREATE INDEX IF NOT EXISTS idx_email_tokens_user_id ON email_verification_tokens(user_id);
CREATE INDEX IF NOT EXISTS idx_email_tokens_expires_at ON email_verification_tokens(expires_at);

-- Password reset tokens indexes
CREATE INDEX IF NOT EXISTS idx_password_reset_token ON password_reset_tokens(token);
CREATE INDEX IF NOT EXISTS idx_password_reset_user_id ON password_reset_tokens(user_id);
CREATE INDEX IF NOT EXISTS idx_password_reset_expires_at ON password_reset_tokens(expires_at);

-- Email logs indexes
CREATE INDEX IF NOT EXISTS idx_email_logs_to_email ON email_logs(to_email);
CREATE INDEX IF NOT EXISTS idx_email_logs_status ON email_logs(status);
CREATE INDEX IF NOT EXISTS idx_email_logs_created_at ON email_logs(created_at);

-- Payment security events indexes
CREATE INDEX IF NOT EXISTS idx_payment_security_events_user_id ON payment_security_events(user_id);
CREATE INDEX IF NOT EXISTS idx_payment_security_events_event_type ON payment_security_events(event_type);
CREATE INDEX IF NOT EXISTS idx_payment_security_events_created_at ON payment_security_events(created_at);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at triggers
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_extraction_jobs_updated_at BEFORE UPDATE ON extraction_jobs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_subscriptions_updated_at BEFORE UPDATE ON subscriptions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_watermark_configs_updated_at BEFORE UPDATE ON watermark_configs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO your_app_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO your_app_user;