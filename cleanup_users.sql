-- Cleanup test users and related data
-- This script removes test users and all their related records

-- First, show what we're about to delete
SELECT 'Users to be deleted:' AS info;
SELECT id, email, email_verified, points_balance, created_at 
FROM users 
WHERE email IN ('crystalzhang@outlook.com', 'cryptatrading@outlook.com');

-- Delete related records first (due to foreign key constraints)

-- Delete email verification tokens
DELETE FROM email_verification_tokens 
WHERE user_id IN (
    SELECT id FROM users 
    WHERE email IN ('crystalzhang@outlook.com', 'cryptatrading@outlook.com')
);

-- Delete points transactions
DELETE FROM points_transactions 
WHERE user_id IN (
    SELECT id FROM users 
    WHERE email IN ('crystalzhang@outlook.com', 'cryptatrading@outlook.com')
);

-- Delete email logs
DELETE FROM email_logs 
WHERE to_email IN ('crystalzhang@outlook.com', 'cryptatrading@outlook.com');

-- Delete any extraction jobs (if exists)
DELETE FROM extractions 
WHERE user_id IN (
    SELECT id FROM users 
    WHERE email IN ('crystalzhang@outlook.com', 'cryptatrading@outlook.com')
);

-- Finally, delete the users
DELETE FROM users 
WHERE email IN ('crystalzhang@outlook.com', 'cryptatrading@outlook.com');

-- Show confirmation
SELECT 'Cleanup completed!' AS status;