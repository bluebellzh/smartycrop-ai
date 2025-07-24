-- Migration: Fix subscriptions table schema (simplified)
-- This migration adds the missing columns to the subscriptions table

-- Add missing columns only
ALTER TABLE subscriptions 
ADD COLUMN IF NOT EXISTS points_per_period INTEGER DEFAULT 40,
ADD COLUMN IF NOT EXISTS points_remaining INTEGER DEFAULT 40;

-- Update any NULL values
UPDATE subscriptions 
SET points_per_period = 40
WHERE points_per_period IS NULL;

UPDATE subscriptions 
SET points_remaining = 40
WHERE points_remaining IS NULL;

-- Make columns NOT NULL
ALTER TABLE subscriptions 
ALTER COLUMN points_per_period SET NOT NULL,
ALTER COLUMN points_remaining SET NOT NULL;

-- Add comment to track migration
COMMENT ON TABLE subscriptions IS 'Added points columns - Migration 002 Simple';