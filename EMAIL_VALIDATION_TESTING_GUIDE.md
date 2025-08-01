# Email Validation Testing Guide

## Setup for Local Testing

### 1. Start MailHog for Email Testing

```bash
# Option 1: Using Docker Compose (recommended)
docker-compose up mailhog

# Option 2: Run MailHog directly
docker run -p 1025:1025 -p 8025:8025 mailhog/mailhog
```

### 2. Configure Environment Variables

Copy the development environment file:
```bash
cp .env.development .env
```

Or manually set these in your `.env`:
```env
SMTP_HOST=localhost
SMTP_PORT=1025
SMTP_USER=
SMTP_PASSWORD=
SMTP_FROM_ADDRESS=noreply@smartycrop.com
SMTP_FROM_NAME=SmartyCrop
SMTP_USE_TLS=false
```

### 3. Run Database Migration

```bash
# Apply the email verification tokens migration
cd api
alembic upgrade head
```

### 4. Start the Services

```bash
# Terminal 1: Start backend
cd api
uvicorn app.main:app --reload

# Terminal 2: Start frontend
cd smartcrop-web
npm run dev

# Terminal 3: Start Celery worker (if needed)
cd api
celery -A app.worker worker --loglevel=info
```

## Testing Flow

### 1. User Registration

1. Navigate to http://localhost:3000/login
2. Click "Create account"
3. Fill in:
   - Full Name: Test User
   - Email: test@example.com
   - Password: password123
4. Click "Create account"
5. You should be redirected to `/verify-email` page

### 2. Check Email in MailHog

1. Open MailHog UI: http://localhost:8025
2. You should see a verification email
3. Click on the email to view it
4. Copy the verification link

### 3. Verify Email

**Option 1: Click the link in email**
- Click the "Verify Email Address" button in the email
- You'll be redirected to the verification success page
- After 2 seconds, auto-redirect to dashboard

**Option 2: Auto-verification from pending page**
- Stay on the `/verify-email` page
- The page polls every 5 seconds
- Once you click the link in email, the page will auto-detect and redirect

### 4. Test Resend Email

1. On the verification pending page, click "Resend verification email"
2. Check MailHog for new email
3. Note the 60-second cooldown timer

### 5. Test Login with Unverified Account

1. Create a new account but don't verify
2. Log out and try to log in again
3. You should be redirected to verification pending page

### 6. Verify Points Award

After successful verification:
1. Check user's points balance in dashboard
2. Should show 10 points
3. Check database: `SELECT points_balance FROM users WHERE email = 'test@example.com';`

## API Testing with cURL

### Register New User
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "api-test@example.com",
    "password": "password123",
    "full_name": "API Test User"
  }'
```

### Resend Verification Email
```bash
curl -X POST http://localhost:8000/api/v1/auth/resend-verification \
  -H "Content-Type: application/json" \
  -d '{
    "email": "api-test@example.com"
  }'
```

### Verify Email Token
```bash
curl -X POST http://localhost:8000/api/v1/auth/verify-email/YOUR_TOKEN_HERE
```

### Check Verification Status (requires auth)
```bash
curl -X GET http://localhost:8000/api/v1/auth/verification-status \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Common Issues & Solutions

### Email Not Arriving
1. Check MailHog is running: http://localhost:8025
2. Check API logs for email sending errors
3. Verify SMTP settings in .env

### Verification Link Not Working
1. Check token hasn't expired (24 hours)
2. Verify token wasn't already used
3. Check database: `SELECT * FROM email_verification_tokens WHERE token = 'YOUR_TOKEN';`

### Points Not Awarded
1. Check user was previously unverified
2. Verify points transaction created: `SELECT * FROM points_transactions WHERE user_id = 'USER_ID';`
3. Check for any database transaction errors

### Rate Limiting Issues
1. Wait 60 seconds between resend attempts
2. Maximum 5 resends per hour per email
3. Check Redis for rate limit keys: `redis-cli KEYS "*email_verify_resend*"`

## Database Queries for Debugging

```sql
-- Check user verification status
SELECT id, email, email_verified, points_balance 
FROM users 
WHERE email = 'test@example.com';

-- View verification tokens
SELECT * FROM email_verification_tokens 
WHERE user_id = (SELECT id FROM users WHERE email = 'test@example.com')
ORDER BY created_at DESC;

-- Check points transactions
SELECT * FROM points_transactions 
WHERE user_id = (SELECT id FROM users WHERE email = 'test@example.com');

-- View email logs
SELECT * FROM email_logs 
WHERE to_email = 'test@example.com' 
ORDER BY sent_at DESC;
```

## Clean Up Test Data

```sql
-- Delete test user and related data (CASCADE will handle related records)
DELETE FROM users WHERE email LIKE '%@example.com';
```