-- Add missing columns to points_transactions table
ALTER TABLE points_transactions 
ADD COLUMN IF NOT EXISTS reference_type VARCHAR(50),
ADD COLUMN IF NOT EXISTS reference_id UUID,
ADD COLUMN IF NOT EXISTS payment_amount DECIMAL(10, 2),
ADD COLUMN IF NOT EXISTS currency VARCHAR(3) DEFAULT 'USD',
ADD COLUMN IF NOT EXISTS stripe_payment_intent_id VARCHAR(255),
ADD COLUMN IF NOT EXISTS transaction_metadata JSONB DEFAULT '{}';

-- Rename metadata to transaction_metadata if it exists
DO $$ 
BEGIN
    IF EXISTS (SELECT 1 FROM information_schema.columns 
               WHERE table_name='points_transactions' AND column_name='metadata') THEN
        ALTER TABLE points_transactions RENAME COLUMN metadata TO transaction_metadata;
    END IF;
END $$;