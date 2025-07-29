-- Migration: Make mode column optional with default value
-- This fixes the issue where new job creation fails due to missing mode value

-- Make mode column nullable with a default
ALTER TABLE extraction_jobs 
ALTER COLUMN mode SET DEFAULT 'icon_extraction',
ALTER COLUMN mode DROP NOT NULL;

-- Update any NULL values to the default
UPDATE extraction_jobs 
SET mode = 'icon_extraction' 
WHERE mode IS NULL;

COMMENT ON COLUMN extraction_jobs.mode IS 'Extraction mode - defaults to icon_extraction for backward compatibility';