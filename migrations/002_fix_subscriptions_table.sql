-- Migration: Fix subscriptions table schema
-- This migration updates the subscriptions table to match the application requirements

-- Rename plan_type to plan_id if it exists
DO $$ 
BEGIN
    IF EXISTS (SELECT 1 FROM information_schema.columns 
               WHERE table_name='subscriptions' AND column_name='plan_type') THEN
        ALTER TABLE subscriptions RENAME COLUMN plan_type TO plan_id;
    END IF;
END $$;

-- Add missing columns
ALTER TABLE subscriptions 
ADD COLUMN IF NOT EXISTS plan_id VARCHAR(50),
ADD COLUMN IF NOT EXISTS points_per_period INTEGER,
ADD COLUMN IF NOT EXISTS points_remaining INTEGER;

-- Update existing records with default values if columns were just added
UPDATE subscriptions 
SET points_per_period = 40,
    points_remaining = 40
WHERE points_per_period IS NULL;

-- Make the new columns NOT NULL after setting default values
ALTER TABLE subscriptions 
ALTER COLUMN points_per_period SET NOT NULL,
ALTER COLUMN points_remaining SET NOT NULL;

-- Update the status column to use the enum type if it's not already
DO $$ 
BEGIN
    -- Check if the column is already using the enum
    IF NOT EXISTS (
        SELECT 1 
        FROM information_schema.columns 
        WHERE table_name = 'subscriptions' 
        AND column_name = 'status' 
        AND udt_name = 'subscription_status'
    ) THEN
        -- Temporarily rename the old column
        ALTER TABLE subscriptions RENAME COLUMN status TO status_old;
        
        -- Add new column with enum type
        ALTER TABLE subscriptions ADD COLUMN status subscription_status;
        
        -- Copy and convert data
        UPDATE subscriptions 
        SET status = CASE 
            WHEN status_old = 'active' THEN 'active'::subscription_status
            WHEN status_old = 'cancelled' THEN 'cancelled'::subscription_status
            WHEN status_old = 'past_due' THEN 'past_due'::subscription_status
            WHEN status_old = 'unpaid' THEN 'unpaid'::subscription_status
            WHEN status_old = 'incomplete' THEN 'incomplete'::subscription_status
            ELSE 'cancelled'::subscription_status
        END;
        
        -- Make the column NOT NULL
        ALTER TABLE subscriptions ALTER COLUMN status SET NOT NULL;
        
        -- Drop the old column
        ALTER TABLE subscriptions DROP COLUMN status_old;
    END IF;
END $$;

-- Add indexes for better performance
CREATE INDEX IF NOT EXISTS idx_subscriptions_user_id ON subscriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_stripe ON subscriptions(stripe_subscription_id);

-- Add a comment to track migration
COMMENT ON TABLE subscriptions IS 'Updated with plan_id and points columns - Migration 002';