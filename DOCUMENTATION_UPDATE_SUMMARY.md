# Documentation and Configuration Update Summary

## Updates Completed

### 1. Docker Compose Files Updated
All docker-compose files have been updated to use the new `init-db-v2.sql` file:
- `docker-compose.yml` - Updated PostgreSQL volume mount
- `docker-compose.production.yml` - Updated PostgreSQL volume mount
- Related scripts also updated (`reset-database.sh`)

### 2. Environment Variables Updated
The `.env.example` file has been enhanced with all new environment variables for v2.2.0:

#### New Authentication & JWT Variables
- `JWT_SECRET_KEY` - Separate secret for JWT tokens
- `JWT_ALGORITHM` - JWT signing algorithm
- `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` - Access token expiration
- `JWT_REFRESH_TOKEN_EXPIRE_DAYS` - Refresh token expiration

#### OAuth Configuration
- Google OAuth: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI`
- Facebook OAuth: `FACEBOOK_CLIENT_ID`, `FACEBOOK_CLIENT_SECRET`, `FACEBOOK_REDIRECT_URI`
- Apple OAuth: `APPLE_CLIENT_ID`, `APPLE_CLIENT_SECRET`, `APPLE_REDIRECT_URI`
- Frontend redirects: `OAUTH_SUCCESS_REDIRECT_URL`, `OAUTH_ERROR_REDIRECT_URL`

#### Stripe Payment Integration
- `STRIPE_SECRET_KEY` - Stripe API secret key
- `STRIPE_PUBLISHABLE_KEY` - Stripe public key for frontend
- `STRIPE_WEBHOOK_SECRET` - Webhook signature validation
- `PAYMENT_SUCCESS_URL`, `PAYMENT_CANCEL_URL` - Checkout redirect URLs

#### Points & Subscription Pricing
- Points packages: `POINTS_PACKAGE_10_PRICE`, `POINTS_PACKAGE_50_PRICE`, `POINTS_PACKAGE_100_PRICE`
- Subscription plans: `PRO_MONTHLY_PRICE`, `PRO_MONTHLY_POINTS`, `ENTERPRISE_MONTHLY_PRICE`, `ENTERPRISE_MONTHLY_POINTS`

#### User Management
- Default settings: `DEFAULT_USER_POINTS`, `DEFAULT_USER_STATUS`, `DEFAULT_USER_ROLE`
- Password policy: `MIN_PASSWORD_LENGTH`, `REQUIRE_PASSWORD_UPPERCASE`, etc.
- Email configuration: `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, etc.

#### Enhanced Rate Limiting
- `RATE_LIMIT_ANONYMOUS` - Separate limit for anonymous users
- `RATE_LIMIT_AUTHENTICATED` - Higher limit for authenticated users

### 3. Documentation Created
- `docs/API_v2.md` - Comprehensive API documentation with all new endpoints
- `CHANGELOG.md` - Version 2.2.0 changes documented
- `init-db-v2.sql` - Complete database schema with user management tables

### 4. Key Features Documented
- Points-based billing system (deduction only after successful completion)
- JWT authentication with standard "sub" claim
- OAuth integration with major providers
- Stripe payment integration
- API key management for programmatic access
- Automatic UI refresh after extraction

## No Docker Image Rebuild Required
The Docker images don't need rebuilding because:
1. Requirements are already consolidated in `requirements.txt`
2. Code changes are mounted as volumes in development
3. Production deployments use the same base images

## Next Steps for Production Deployment
1. Copy `.env.example` to `.env.production`
2. Fill in all production values (OAuth credentials, Stripe keys, etc.)
3. Run database migrations: `alembic upgrade head`
4. Use `docker-compose -f docker-compose.production.yml up -d`

## Migration Notes
- The system now uses `init-db-v2.sql` for database initialization
- Points are deducted only after job completion (not on creation)
- JWT tokens use standard "sub" claim for user ID
- Frontend automatically refreshes points balance after extraction