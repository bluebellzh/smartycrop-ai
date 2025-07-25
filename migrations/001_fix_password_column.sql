-- Migration: Fix password column naming
-- This migration renames hashed_password to password_hash to match the application code

-- Check if hashed_password column exists and password_hash doesn't exist
DO $$
BEGIN
    -- If hashed_password exists and password_hash doesn't, rename it
    IF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' 
        AND column_name = 'hashed_password'
    ) AND NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' 
        AND column_name = 'password_hash'
    ) THEN
        ALTER TABLE users RENAME COLUMN hashed_password TO password_hash;
    -- If both exist, migrate data and drop the old column
    ELSIF EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' 
        AND column_name = 'hashed_password'
    ) AND EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' 
        AND column_name = 'password_hash'
    ) THEN
        -- Copy data from hashed_password to password_hash where password_hash is null
        UPDATE users 
        SET password_hash = hashed_password 
        WHERE password_hash IS NULL AND hashed_password IS NOT NULL;
        
        -- Drop the old column
        ALTER TABLE users DROP COLUMN hashed_password;
    END IF;
END $$;

-- Add missing columns that were added to support the new features
DO $$
BEGIN
    -- Add auth_provider_id if it doesn't exist
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' 
        AND column_name = 'auth_provider_id'
    ) THEN
        ALTER TABLE users ADD COLUMN auth_provider_id VARCHAR(255);
    END IF;
    
    -- Add subscription_id if it doesn't exist
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' 
        AND column_name = 'subscription_id'
    ) THEN
        ALTER TABLE users ADD COLUMN subscription_id UUID;
    END IF;
    
    -- Add settings if it doesn't exist
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' 
        AND column_name = 'settings'
    ) THEN
        ALTER TABLE users ADD COLUMN settings JSONB DEFAULT '{}';
    END IF;
    
    -- Add preferences if it doesn't exist
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' 
        AND column_name = 'preferences'
    ) THEN
        ALTER TABLE users ADD COLUMN preferences JSONB DEFAULT '{}';
    END IF;
    
    -- Add deleted_at if it doesn't exist
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns 
        WHERE table_name = 'users' 
        AND column_name = 'deleted_at'
    ) THEN
        ALTER TABLE users ADD COLUMN deleted_at TIMESTAMP;
    END IF;
END $$;

-- Update the auth provider check constraint to match the new column name
ALTER TABLE users DROP CONSTRAINT IF EXISTS check_auth_provider;
ALTER TABLE users ADD CONSTRAINT check_auth_provider CHECK (
    (auth_provider = 'email' AND password_hash IS NOT NULL) OR 
    (auth_provider IN ('google', 'apple', 'facebook') AND auth_provider_id IS NOT NULL)
);

-- Add index on auth_provider and auth_provider_id if not exists
CREATE INDEX IF NOT EXISTS idx_users_auth_provider ON users(auth_provider, auth_provider_id);

-- Add index on status if not exists
CREATE INDEX IF NOT EXISTS idx_users_status ON users(status);