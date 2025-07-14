-- Initialize database for Icon Extractor
-- This script runs when the PostgreSQL container starts

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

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