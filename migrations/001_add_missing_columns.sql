-- Migration: Add missing columns to points_transactions table
-- This migration adds columns required by the application that were missing from the initial schema

-- Add missing columns to points_transactions table
ALTER TABLE points_transactions 
ADD COLUMN IF NOT EXISTS reference_type VARCHAR(50),
ADD COLUMN IF NOT EXISTS reference_id UUID,
ADD COLUMN IF NOT EXISTS payment_amount DECIMAL(10, 2),
ADD COLUMN IF NOT EXISTS currency VARCHAR(3) DEFAULT 'USD',
ADD COLUMN IF NOT EXISTS stripe_payment_intent_id VARCHAR(255),
ADD COLUMN IF NOT EXISTS transaction_metadata JSONB DEFAULT '{}';

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_points_transactions_reference ON points_transactions(reference_type, reference_id);
CREATE INDEX IF NOT EXISTS idx_points_transactions_stripe ON points_transactions(stripe_payment_intent_id);

-- Add a comment to track migration
COMMENT ON TABLE points_transactions IS 'Updated with payment reference columns - Migration 001';