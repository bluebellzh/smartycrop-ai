# User Management System Documentation

## Overview

IconExtractor now includes a comprehensive user management system with authentication, authorization, points-based billing, and usage tracking. This document covers all aspects of the user management system.

## Table of Contents

1. [Architecture](#architecture)
2. [Authentication](#authentication)
3. [User Registration & Login](#user-registration--login)
4. [OAuth Integration](#oauth-integration)
5. [Points System](#points-system)
6. [Subscriptions](#subscriptions)
7. [API Key Management](#api-key-management)
8. [User Dashboard](#user-dashboard)
9. [Rate Limiting](#rate-limiting)
10. [Watermark System](#watermark-system)
11. [API Reference](#api-reference)
12. [Database Schema](#database-schema)
13. [Configuration](#configuration)
14. [Testing](#testing)

## Architecture

The user management system consists of:

- **Authentication Service**: Handles user registration, login, and OAuth
- **User Service**: Manages user profiles, points, and subscriptions
- **Payment Service**: Integrates with Stripe for payments
- **Rate Limiting**: Controls API usage for different user tiers
- **Watermark Engine**: Applies watermarks to free-tier extractions

## Authentication

### Dual Authentication System

The system supports two authentication methods:

1. **JWT Tokens** (for web/mobile UI):
   - Short-lived access tokens (15 minutes)
   - Refresh tokens (30 days)
   - Used for dashboard and user-facing features

2. **API Keys** (for programmatic access):
   - Long-lived tokens
   - Format: `ik_<32-character-token>`
   - Tied to user accounts
   - Individual rate limits

### Authentication Flow

```mermaid
graph LR
    A[User] --> B{Auth Method}
    B -->|Email/Pass| C[JWT Tokens]
    B -->|OAuth| D[OAuth Provider]
    B -->|API Key| E[API Key Auth]
    D --> C
    C --> F[Access Resources]
    E --> F
```

## User Registration & Login

### Email Registration

```bash
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123!",
  "full_name": "John Doe"
}
```

**Password Requirements:**
- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one digit
- At least one special character

**Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "expires_in": 900,
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "full_name": "John Doe",
    "points_balance": 3,
    "created_at": "2025-01-27T10:00:00Z"
  }
}
```

### Login

```bash
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

### Token Refresh

```bash
POST /api/v1/auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

## OAuth Integration

##***REMOVED***

1. **Initiate OAuth Flow:**
```bash
GET /api/v1/auth/oauth/google?redirect_uri=http://localhost:3000/auth/callback
```

2. **Handle Callback:**
The user will be redirected back with tokens in the URL parameters.

### Facebook OAuth

1. **Initiate OAuth Flow:**
```bash
GET /api/v1/auth/oauth/facebook?redirect_uri=http://localhost:3000/auth/callback
```

### Configuration

Add these to your environment variables:
```bash
***REMOVED***
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=http://localhost:3000/auth/google/callback

# Facebook OAuth
FACEBOOK_APP_ID=your-facebook-app-id
FACEBOOK_APP_SECRET=your-facebook-app-secret
FACEBOOK_REDIRECT_URI=http://localhost:3000/auth/facebook/callback
```

## Points System

### How It Works

1. **Free Tier**: Anonymous users get watermarked extractions
2. **New Users**: 3 bonus points on registration
3. **Usage**: 1 point = 1 extraction without watermark
4. **Purchase**: Buy points in packages
5. **Subscribe**: Monthly points allocation

### Points Packages

| Package | Price | Points | Cost/Point |
|---------|-------|--------|------------|
| Small | $1.99 | 10 | $0.199 |
| Medium | $8.99 | 50 | $0.180 |
| Large | $14.99 | 100 | $0.150 |

### Subscription Plans

| Plan | Price | Points/Month | Cost/Point |
|------|-------|--------------|------------|
| Monthly | $6.99 | 40 | $0.175 |
| Annual | $69.99 | 500 | $0.140 |

### Points Transaction API

```bash
# Get points balance
GET /api/v1/users/me/points
Authorization: Bearer YOUR_JWT_TOKEN

# Response
{
  "balance": 25,
  "transactions": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "type": "usage",
      "amount": -1,
      "balance_after": 25,
      "description": "Icon extraction",
      "created_at": "2025-01-27T10:00:00Z"
    }
  ]
}
```

## Subscriptions

### Creating a Subscription

```bash
POST /api/v1/payments/checkout/subscription
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json

{
  "plan_id": "monthly_40"
}

# Response
{
  "checkout_url": "https://checkout.stripe.com/pay/cs_test_...",
  "session_id": "cs_test_..."
}
```

### Managing Subscription

```bash
# Get subscription details
GET /api/v1/users/me/subscription

# Cancel subscription
POST /api/v1/payments/subscription/cancel

# Resume cancelled subscription
POST /api/v1/payments/subscription/resume
```

## API Key Management

### Creating API Keys

```bash
POST /api/v1/users/me/api-keys
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json

{
  "name": "Production App",
  "permissions": ["extract"]
}

# Response
{
  "api_key": "ik_1234567890abcdef1234567890abcdef",
  "key_info": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Production App",
    "created_at": "2025-01-27T10:00:00Z",
    "rate_limit": 60,
    "permissions": ["extract"]
  }
}
```

**Important:** Save the `api_key` immediately - it won't be shown again!

### Using API Keys

```bash
# Use in Authorization header
curl -H "Authorization: Bearer ik_1234567890abcdef1234567890abcdef" \
  http://localhost:8000/api/v1/extractions/
```

### Managing API Keys

```bash
# List all API keys
GET /api/v1/users/me/api-keys

# Delete an API key
DELETE /api/v1/users/me/api-keys/{key_id}
```

## User Dashboard

The user dashboard provides a comprehensive view of:

- **Profile Information**: Name, email, avatar
- **Points Balance**: Current balance and history
- **Subscription Status**: Active plan and renewal date
- **Usage Statistics**: Total extractions, monthly usage
- **API Keys**: Create and manage API keys
- **Payment History**: Past transactions

### React Component Usage

```jsx
import { UserDashboard } from '@/components/UserDashboard';
import { AuthProvider } from '@/hooks/useAuth';

function App() {
  return (
    <AuthProvider>
      <UserDashboard />
    </AuthProvider>
  );
}
```

## Rate Limiting

### Rate Limit Tiers

| User Type | Limit | Window |
|-----------|-------|--------|
| Anonymous | 10 requests | 1 hour |
| Authenticated (Free) | 60 requests | 1 minute |
| Authenticated (Paid) | 120 requests | 1 minute |
| API Key (Default) | 60 requests | 1 minute |

### Rate Limit Headers

All responses include rate limit information:

```
X-RateLimit-Limit: 60
X-RateLimit-Remaining: 45
X-RateLimit-Reset: 1706353200
```

### Handling Rate Limits

```javascript
// Example rate limit handling
const response = await fetch('/api/v1/extractions/', {
  headers: { 'Authorization': `Bearer ${token}` }
});

if (response.status === 429) {
  const retryAfter = response.headers.get('Retry-After');
  console.log(`Rate limited. Retry after ${retryAfter} seconds`);
}
```

## Watermark System

### Watermark Configuration

The system applies a simple text watermark to free-tier extractions:

- **Text**: "IconExtractor" (configurable)
- **Position**: Center
- **Rotation**: -45 degrees (diagonal)
- **Opacity**: 30%
- **Color**: Light gray (#CCCCCC)

### Watermark Application

```python
# Watermark is automatically applied for:
1. Anonymous users (no authentication)
2. Authenticated users with 0 points who don't opt for points usage
3. Users who explicitly choose watermarked extraction

# To get watermarked extraction (saves points):
POST /api/v1/extract
{
  "accept_watermark": true
}
```

## API Reference

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register new user |
| POST | `/auth/login` | Login with email/password |
| POST | `/auth/refresh` | Refresh access token |
| POST | `/auth/logout` | Logout user |
| GET | `/auth/oauth/google` | Initiate Google OAuth |
| GET | `/auth/oauth/facebook` | Initiate Facebook OAuth |
| POST | `/auth/verify-email` | Verify email address |
| POST | `/auth/forgot-password` | Request password reset |
| POST | `/auth/reset-password` | Reset password |

### User Management Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users/me` | Get user profile |
| PATCH | `/users/me` | Update user profile |
| GET | `/users/me/points` | Get points balance |
| GET | `/users/me/subscription` | Get subscription details |
| GET | `/users/me/payments` | Get payment history |
| GET | `/users/me/api-keys` | List API keys |
| POST | `/users/me/api-keys` | Create API key |
| DELETE | `/users/me/api-keys/{id}` | Delete API key |
| GET | `/users/me/usage` | Get usage statistics |
| POST | `/users/me/delete` | Delete account |

### Payment Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/payments/products` | List available products |
| POST | `/payments/checkout/points` | Create points checkout |
| POST | `/payments/checkout/subscription` | Create subscription checkout |
| POST | `/payments/subscription/cancel` | Cancel subscription |
| POST | `/payments/subscription/resume` | Resume subscription |
| GET | `/payments/history` | Get payment history |

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    email_verified BOOLEAN DEFAULT FALSE,
    password_hash VARCHAR(255),
    full_name VARCHAR(255),
    avatar_url TEXT,
    auth_provider VARCHAR(50) NOT NULL,
    auth_provider_id VARCHAR(255),
    status VARCHAR(20) DEFAULT 'active',
    role VARCHAR(20) DEFAULT 'user',
    points_balance INTEGER DEFAULT 3,
    subscription_id UUID,
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    last_login_at TIMESTAMP,
    deleted_at TIMESTAMP
);
```

### Key Relationships
- Users → Subscriptions (1:1)
- Users → Points Transactions (1:N)
- Users → Payments (1:N)
- Users → API Keys (N:N through user_api_keys)

## Configuration

### Environment Variables

```bash
# JWT Configuration
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=30
ALGORITHM=HS256

# OAuth Providers
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
FACEBOOK_APP_ID=your-facebook-app-id
FACEBOOK_APP_SECRET=your-facebook-app-secret

# Stripe (for payments)
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...

# Frontend URLs
FRONTEND_URL=http://localhost:3000
OAUTH_REDIRECT_URI=http://localhost:3000/auth/callback
```

## Testing

### Running the Test Script

```bash
# Make sure services are running
./start-with-user-management.sh

# Run the test script
python test_user_management.py
```

### Manual Testing

1. **Register a new user:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "Test123!", "full_name": "Test User"}'
```

2. **Check user profile:**
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  http://localhost:8000/api/v1/users/me
```

3. **Create an API key:**
```bash
curl -X POST http://localhost:8000/api/v1/users/me/api-keys \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Key", "permissions": ["extract"]}'
```

4. **Test extraction with API key:**
```bash
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -H "Authorization: Bearer ik_your_api_key" \
  -F "file=@test_image.jpg" \
  -F "mode=icon"
```

### Testing OAuth

1. Visit `http://localhost:3000` in your browser
2. Click "Sign in with Google" or "Sign in with Facebook"
3. Complete the OAuth flow
4. Verify you're logged in and have 3 bonus points

## Security Considerations

1. **Password Security:**
   - Passwords are hashed using bcrypt
   - Strong password requirements enforced
   - Password reset tokens expire after 1 hour

2. **Token Security:**
   - JWT tokens are signed with a secret key
   - Access tokens expire after 15 minutes
   - Refresh tokens rotate on use

3. **API Key Security:**
   - Keys are hashed before storage
   - Keys can be revoked anytime
   - Individual rate limits per key

4. **Payment Security:**
   - All payment processing handled by Stripe
   - No credit card data stored locally
   - Webhook signatures validated

## Troubleshooting

### Common Issues

1. **"Invalid token" errors:**
   - Ensure you're using the access token, not refresh token
   - Check if token has expired (15 minutes lifetime)
   - Try refreshing the token

2. **OAuth redirect issues:**
   - Verify redirect URIs match exactly
   - Check OAuth app configuration
   - Ensure frontend URL is correct

3. **Points not deducted:**
   - Check user's points balance
   - Verify extraction completed successfully
   - Check for watermark flag in response

4. **Rate limit errors:**
   - Check response headers for limit info
   - Wait for the reset time
   - Consider upgrading to paid tier

## Migration Guide

If you're upgrading from a version without user management:

1. **Run database migrations:**
```bash
docker-compose run --rm api alembic upgrade head
```

2. **Update environment variables:**
Add the new authentication and OAuth variables to your `.env` file

3. **Update API calls:**
Add Authorization headers to all API requests

4. **Update frontend:**
Wrap your app with the AuthProvider component

## Support

For issues or questions:
1. Check the logs: `docker-compose logs api`
2. Review error messages in API responses
3. Check the database for user records
4. Verify environment variables are set correctly