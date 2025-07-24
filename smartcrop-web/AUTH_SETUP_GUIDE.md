# Authentication Setup Guide

## The Issue
You're seeing 401 Unauthorized errors because you need to be logged in to access the dashboard.

## Solution Steps

### 1. Go to the Login Page
Navigate to: http://localhost:3001/login

### 2. Create a Test Account
Since this is a development environment, you have two options:

#### Option A: Register a New Account
1. Click "Create account" on the login page
2. Enter:
   - Email: test@example.com
   - Password: TestPassword123!
   - Full Name: Test User
3. Click "Create Account"

#### Option B: Use OAuth (if configured)
- Click "Continue with Google" or other OAuth providers
- Note: OAuth requires proper client IDs configured in docker-compose.yml

### 3. After Login
Once logged in, you'll be redirected to the dashboard where:
- All API calls will include your authentication token
- Points balance will load correctly
- Purchase functionality will work
- No more 401 or CORS errors

## Technical Details

### Why This Happens
1. The dashboard requires authentication
2. Without a valid token, the API returns 401 Unauthorized
3. 401 responses don't include CORS headers (security best practice)
4. This causes the misleading "CORS error" message

### Token Management
- Access token is stored in localStorage
- Automatically included in all API requests
- Refreshed when expired using refresh token

## Quick Test

To verify authentication is working:

1. Open browser DevTools (F12)
2. Go to Application → Local Storage
3. After login, you should see:
   - `access_token`: Your JWT token
   - `refresh_token`: For token renewal

## No Rebuild Needed
You don't need to rebuild anything. Just log in and the dashboard will work perfectly with all the beautiful UI improvements!