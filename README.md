# 🎯 SmartyCrop - Professional AI-Powered Image Processing Platform

A production-ready, AI-powered image processing platform featuring advanced icon extraction with custom grid support, portrait background removal, and intelligent object segmentation. Built with modern web technologies and scalable architecture for both development and production deployments.

**Frontend Stack**: Next.js 15 with React 19 for improved performance and developer experience. The frontend is located in the `smartcrop-web` directory.

## 🚀 Live Demo

- **Application**: https://app.smartcrop.ai
- **API Documentation**: https://api.smartcrop.ai/docs (disabled in production for security)
- **Admin Panel**: https://app.smartcrop.ai/admin (requires admin role)

## ✨ Latest Updates (v2.3.0)

### 🧹 Automated Cleanup & Analytics System (NEW)
- **Complete File Management**: Automatically removes old extraction jobs AND associated storage files after 7 days
- **Fixed Schema Issues**: Resolved database schema mismatch preventing proper file deletion
- **Analytics Preservation**: Historical data aggregated into analytics tables for long-term insights
- **Scheduled Cleanup**: Daily automated cleanup at 3 AM via Celery Beat
- **Management Tools**: Docker-based cleanup manager for monitoring and manual operations
- **Storage Optimization**: Prevents storage bloat by deleting uploaded/processed images
- **Performance Optimization**: Reduces database size by ~70% while maintaining reporting capabilities
- **Enhanced Functions**: New `cleanup_old_extraction_jobs_with_files()` for comprehensive cleanup
- **Views & Reports**: Daily and monthly analytics views for easy reporting
- **Zero-Downtime**: Cleanup runs in background without affecting user experience

### 👤 User Management System (v2.2.0)
- **User Authentication**: Email/password and OAuth (Google, Facebook, Apple*)
- **Points System**: 
  - Free tier with watermarked extractions (anonymous users)
  - 3 bonus points for new users
  - Points deducted only after successful extraction
  - Points packages: 10 for $1, 50 for $5, 100 for $9
  - Subscriptions: Pro monthly for 100 points/month
- **User Dashboard**: 
  - Profile management
  - Points balance tracking (auto-refreshes after extraction)
  - Usage statistics and transaction history
  - API key management for programmatic access
  - Payment history and subscription management
- **Rate Limiting**: 
  - Anonymous users: 10 requests/minute
  - Authenticated users: 60 requests/minute
  - API keys: Configurable (default 100/minute)
- **Watermark System**: Simple center-positioned diagonal text watermark for free tier

## ✨ Previous Updates (v2.1.0)

### 🤖 Enhanced AI Model Integration
- **Multi-Model AI System**: Integrated `u2net` and `u2netp` models for superior background removal
- **Mode-Specific Processing**: 
  - Icon mode: Grid-based extraction with customizable layouts
  - Portrait mode: Uses `u2net_human_seg` for human-specific background removal
  - Object mode: General object segmentation with `u2net` model
- **Intelligent Model Selection**: Automatic model selection based on processing mode
- **Quality Optimization**: Fine-tuned AI thresholds for better detail preservation and edge quality
- **Fallback Support**: Graceful degradation when AI models unavailable

### 🎯 Custom Grid Line Support  
- **Precise Boundaries**: Respects user-defined grid lines from frontend interface
- **No More Cutoffs**: Icons extracted exactly where grid lines are positioned
- **Backward Compatible**: Maintains support for automatic grid detection
- **Visual Accuracy**: What you see in the UI is exactly what gets extracted

### 🔐 Production Authentication
- **Authenticated Image Loading**: Secure access to extraction results
- **Bearer Token Support**: API key-based authentication throughout
- **Frontend Security**: AuthenticatedImage component for protected resources
- **Session Management**: Proper handling of authentication states

### 🎨 Improved User Experience
- **Data Normalization**: Seamless API response handling (snake_case ↔ camelCase)
- **Case-Insensitive Status**: Robust job status checking and polling
- **Error Recovery**: Better error handling and user feedback
- **Real-time Updates**: Enhanced WebSocket integration for live progress

**Note:** This repository contains proprietary code and should remain private.

## 🔐 User Management & Authentication

### User Registration & Login
```bash
# Register a new user (password must contain a special character)
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123@",
    "full_name": "John Doe"
  }'

# Response includes JWT tokens and user data:
# {
#   "access_token": "eyJ...",
#   "refresh_token": "eyJ...",
#   "user": {
#     "id": "uuid",
#     "email": "user@example.com",
#     "points_balance": 3,
#     "status": "active"
#   }
# }

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePassword123@"
  }'
```

### OAuth Authentication

#### Google OAuth Setup
1. **Go to Google Cloud Console**: https://console.cloud.google.com/
2. **Create or select a project**
3. **Enable Google+ API**:
   - Go to "APIs & Services" → "Library"
   - Search for "Google+ API" and enable it
4. **Create OAuth 2.0 credentials**:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - Choose "Web application"
   - Add authorized redirect URIs:
     - Development: `http://localhost:8000/api/v1/auth/oauth/google/callback`
     - Production: `https://api.smartcrop.ai/api/v1/auth/oauth/google/callback`
5. **Copy credentials**:
   - Save your `Client ID` and `Client Secret`
   - Add to `.env` file:
     ```
     GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
     GOOGLE_CLIENT_SECRET=your-client-secret
     ```

#### Facebook OAuth Setup
1. **Go to Facebook Developers**: https://developers.facebook.com/
2. **Create a new app**:
   - Click "My Apps" → "Create App"
   - Choose "Consumer" as the app type
   - Fill in app details
3. **Add Facebook Login**:
   - In your app dashboard, click "Add Product"
   - Set up "Facebook Login"
   - Add Valid OAuth Redirect URIs:
     - Development: `http://localhost:8000/api/v1/auth/oauth/facebook/callback`
     - Production: `https://api.smartcrop.ai/api/v1/auth/oauth/facebook/callback`
4. **Get credentials**:
   - Go to "Settings" → "Basic"
   - Copy your `App ID` and `App Secret`
   - Add to `.env` file:
     ```
     FACEBOOK_CLIENT_ID=your-app-id
     FACEBOOK_CLIENT_SECRET=your-app-secret
     ```
5. **Configure permissions**:
   - Go to "Facebook Login" → "Settings"
   - Add required permissions: `email`, `public_profile`

#### Apple OAuth Setup
1. **Enroll in Apple Developer Program**: https://developer.apple.com/
2. **Create an App ID**:
   - Go to "Certificates, Identifiers & Profiles"
   - Click "Identifiers" → "+"
   - Choose "App IDs" and continue
   - Enable "Sign In with Apple" capability
3. **Create a Service ID**:
   - In "Identifiers", click "+"
   - Choose "Services IDs"
   - Configure your service:
     - Add domains: `smartcrop.ai`, `api.smartcrop.ai`
     - Add return URLs:
       - Development: `http://localhost:8000/api/v1/auth/oauth/apple/callback`
       - Production: `https://api.smartcrop.ai/api/v1/auth/oauth/apple/callback`
4. **Create a Key**:
   - Go to "Keys" → "+"
   - Enable "Sign in with Apple"
   - Download the `.p8` key file (save it securely!)
5. **Configure in your app**:
   - Add to `.env` file:
     ```
     APPLE_CLIENT_ID=your-service-id
     APPLE_TEAM_ID=your-team-id
     APPLE_KEY_ID=your-key-id
     APPLE_PRIVATE_KEY_PATH=/path/to/your/key.p8
     ```

#### OAuth Implementation
- **Google**: Redirect users to `/api/v1/auth/oauth/google`
- **Facebook**: Redirect users to `/api/v1/auth/oauth/facebook`
- **Apple**: Redirect users to `/api/v1/auth/oauth/apple`

**Important Notes**:
- All redirect URIs must be exact matches (including protocol and trailing slashes)
- For production, ensure all URLs use HTTPS
- Test OAuth flows in development before deploying to production
- Keep your client secrets secure and never commit them to version control

### Stripe Payment Setup

#### Prerequisites
- A Stripe account (sign up at https://stripe.com)
- SSL/HTTPS enabled for production (required for PCI compliance)

#### 1. Create Stripe Account
1. **Sign up at Stripe**: https://dashboard.stripe.com/register
2. **Complete account verification**:
   - Business information
   - Bank account details
   - Tax information

#### 2. Get API Keys
1. **Access Dashboard**: https://dashboard.stripe.com
2. **Find API Keys**:
   - Click on "Developers" → "API keys"
   - You'll see two sets of keys:
     - **Test mode**: For development (starts with `sk_test_` and `pk_test_`)
     - **Live mode**: For production (starts with `sk_live_` and `pk_live_`)
3. **Copy keys to `.env`**:
   ```bash
   # Add to .env file
   # For development, use test keys (sk_test_*, pk_test_*)
   # For production, use live keys (sk_live_*, pk_live_*)
   STRIPE_SECRET_KEY=sk_test_your_test_secret_key  # Change to sk_live_* for production
   STRIPE_PUBLISHABLE_KEY=pk_test_your_test_publishable_key  # Change to pk_live_* for production
   ```

#### 3. Configure Products and Prices
1. **Create Products** (in Stripe Dashboard):
   - Go to "Products" → "Add product"
   - Create point packages:
     - **10 Points**: $1.99
     - **50 Points**: $8.99
     - **100 Points**: $14.99
   - Create subscription:
     - **Pro Monthly**: $6.99/month for 100 points

2. **Get Price IDs**:
   - Click on each product
   - Copy the Price ID (starts with `price_`)
   - Add to `.env`:
   ```bash
   # Point Packages
   STRIPE_PRICE_10_POINTS=price_your_10_points_price_id
   STRIPE_PRICE_50_POINTS=price_your_50_points_price_id
   STRIPE_PRICE_100_POINTS=price_your_100_points_price_id
   
   # Subscriptions
   STRIPE_PRICE_PRO_MONTHLY=price_your_pro_monthly_price_id
   ```

#### 4. Configure Webhooks
1. **Add Webhook Endpoint**:
   - Go to "Developers" → "Webhooks"
   - Click "Add endpoint"
   - Endpoint URL:
     - Development: `http://localhost:8000/api/v1/payments/stripe/webhook`
     - Production: `https://api.smartcrop.ai/api/v1/payments/stripe/webhook`
2. **Select Events**:
   - `checkout.session.completed`
   - `payment_intent.succeeded`
   - `payment_intent.failed`
   - `customer.subscription.created`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_succeeded`
   - `invoice.payment_failed`
3. **Copy Webhook Secret**:
   - After creating, click on the webhook
   - Copy the "Signing secret" (starts with `whsec_`)
   - Add to `.env`:
   ```bash
   STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret
   ```

#### 5. Test Integration
1. **Use Stripe CLI** for local testing:
   ```bash
   # Install Stripe CLI
   brew install stripe/stripe-cli/stripe
   
   # Login to Stripe
   stripe login
   
   # Forward webhooks to local server
   stripe listen --forward-to localhost:8000/api/v1/payments/stripe/webhook
   
   # Test a payment
   stripe trigger checkout.session.completed
   ```

2. **Test Cards** (for development):
   - Success: `4242 4242 4242 4242`
   - Decline: `4000 0000 0000 0002`
   - 3D Secure: `4000 0000 0000 3220`
   - Use any future date for expiry, any 3 digits for CVC

#### 6. Frontend Integration
```javascript
// Initialize Stripe
const stripe = Stripe(process.env.NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY);

// Create checkout session
const response = await fetch('/api/v1/payments/create-checkout-session', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  },
  body: JSON.stringify({
    price_id: 'price_your_price_id',
    success_url: 'https://app.smartcrop.ai/dashboard?payment=success',
    cancel_url: 'https://app.smartcrop.ai/dashboard?payment=cancelled'
  })
});

const { session_id } = await response.json();

// Redirect to Stripe Checkout
const { error } = await stripe.redirectToCheckout({ sessionId: session_id });
```

#### 7. Production Checklist
- [ ] Switch to live API keys
- [ ] Update webhook URLs to production domain
- [ ] Enable HTTPS (required by Stripe)
- [ ] Set up proper error handling
- [ ] Configure receipt emails in Stripe Dashboard
- [ ] Set up tax collection if required
- [ ] Enable Stripe Radar for fraud protection
- [ ] Configure payment method settings
- [ ] Test live payments with small amount
- [ ] Set up monitoring and alerts

#### 8. Security Best Practices
- **Never expose secret keys** in frontend code
- **Always verify webhooks** using the signature
- **Use HTTPS** for all payment pages
- **Store minimal payment data** - let Stripe handle PCI compliance
- **Implement idempotency** for payment operations
- **Log all payment events** for audit trail

#### 9. Common Issues
- **Webhook failures**: Check endpoint URL and secret
- **3D Secure issues**: Ensure proper handling of authentication
- **Currency mismatch**: Verify all amounts are in cents (USD)
- **Subscription timing**: Understand billing cycles and proration

### Points System
- **Free Tier**: Anonymous users get watermarked extractions
- **Registered Users**: 3 bonus points on signup
- **1 Point = 1 Extraction** without watermark
- **Buy Points**: $1.99/10, $8.99/50, $14.99/100
- **Subscribe**: $6.99/month for 40 points

### User Dashboard Features
- View points balance and transaction history
- Manage subscription
- Create and manage API keys
- View usage statistics
- Update profile information

### API Authentication
```bash
# Use JWT token from login
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  http://localhost:8000/api/v1/users/me

# Or use API key (for programmatic access)
curl -H "Authorization: Bearer ik_your_api_key" \
  http://localhost:8000/api/v1/extractions/
```

## 🆕 Docker Setup Status (v2.2.0)

**Current Setup:**
- ✅ **Database**: Uses `init-db-v2.sql` with full user management schema
- ✅ **Authentication**: JWT tokens with email/password and OAuth support
- ✅ **Points System**: Deduction happens only after successful extraction
- ✅ **User Registration**: Working with 3 free points for new users
- ✅ **API Documentation**: Available at http://localhost:8000/docs
- ✅ **All Services**: PostgreSQL, Redis, Celery, API, Frontend (Next.js), Flower

**Quick Test:**
```bash
# Test the current setup
python test_docker_setup.py
```

## 🚀 Deployment Options

### 🌟 Production Deployment (Docker Compose)
Full-featured deployment with PostgreSQL, Redis, Celery, and Nginx:

```bash
# Quick Start (Recommended)
# 1. Clean previous setup (if any)
docker-compose down -v

# 2. Build and start all services
docker-compose up -d

# Or use the fast build script (recommended):
./build-fast.sh
docker-compose up -d

# For production deployment:
./build-fast.sh --production
docker-compose -f docker-compose.production.yml up -d

# Access the application
# Frontend: http://localhost:3000
# API: http://localhost:8000
# API Docs: http://localhost:8000/docs
# Flower (Celery monitoring): http://localhost:5555
```

### ⚡ Lite Deployment (Minimal Setup)
Lightweight deployment with SQLite and local storage:
```bash
# Start lite version (if you don't need full features)
make lite

# Or manually:
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements-lite.txt
python api/app/main_simple.py

# Access the application
# Frontend: http://localhost:3000 (if Node.js installed)
# API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## 🧹 Database Cleanup & Analytics

The system includes automated cleanup to maintain optimal performance:

### Automated Cleanup (Production)
```bash
# Check cleanup system status
./docker/cleanup-manager.sh status

# View recent analytics
./docker/cleanup-manager.sh analytics day

# Manual cleanup (if needed)
./docker/cleanup-manager.sh cleanup
```

**Automatic Schedule:**
- **Daily Cleanup**: 3:00 AM - Removes jobs older than 7 days
- **Analytics Aggregation**: Every 30 minutes - Preserves historical data
- **Database Optimization**: ~70% size reduction while maintaining reporting

**Key Features:**
- ✅ Zero data loss - Analytics preserved indefinitely
- ✅ Configurable retention (default: 7 days for jobs, 1 year for analytics)
- ✅ Background processing - No user impact
- ✅ Management tools for monitoring and manual operations

See [Cleanup Migration Guide](docs/CLEANUP_MIGRATION_GUIDE.md) for upgrading existing deployments.

## 🧪 Smoke Tests & Quality Assurance

Comprehensive smoke test suite to validate system functionality and performance:

### Running Smoke Tests

**Prerequisites:**
```bash
# Install test dependencies
pip install pytest pytest-asyncio requests psycopg2-binary redis pillow
```

**Quick Test Run:**
```bash
# Option 1: Use the automated script (RECOMMENDED)
./run_smoke_tests.sh                    # Auto-detect Docker and run all tests
./run_smoke_tests.sh --docker          # Force run in Docker (recommended)  
./run_smoke_tests.sh --health          # Run only health tests
./run_smoke_tests.sh --workflows       # Run only workflow tests
./run_smoke_tests.sh --performance     # Run only performance tests

# Option 2: Manual pytest execution (requires dependencies)
API_BASE_URL=http://localhost:8000/api/v1 DB_PASSWORD=postgres DB_NAME=smartycrop \
python -m pytest smoke_tests/ -v

# Option 3: Run specific test suites manually
python -m pytest smoke_tests/test_system_health.py -v         # System health checks
python -m pytest smoke_tests/test_critical_workflows.py -v   # User workflow tests  
python -m pytest smoke_tests/test_performance_baselines.py -v # Performance tests
```

### Test Suites Overview

**🏥 System Health Tests** (`test_system_health.py`)
- API health endpoint validation
- PostgreSQL connectivity and schema verification
- Redis cache/queue functionality testing
- Storage system file operations
- Frontend accessibility checks

**👤 Critical Workflow Tests** (`test_critical_workflows.py`) 
- Anonymous icon extraction (free tier with watermarks)
- User registration and authentication flow
- Authenticated premium extraction features
- Background removal functionality
- Pricing and points system validation

**⚡ Performance Baseline Tests** (`test_performance_baselines.py`)
- API response time monitoring (<1s for health checks)
- Job submission performance tracking (<5s submission)
- Concurrent load handling (5 simultaneous requests)
- Database query performance (<3s for complex queries)
- Resource usage monitoring and optimization

### Test Results & Validation

**✅ Expected Results:**
```
System Health: PASS (5/5 services healthy)
- API Health: ✅ <200ms response time
- Database: ✅ PostgreSQL connected, 3+ core tables found
- Redis: ✅ Cache operations successful
- Storage: ✅ File read/write operations working
- Frontend: ✅ Next.js application accessible

Critical Workflows: PASS (5/5 workflows validated)
- Anonymous Extraction: ✅ Rate limiting properly enforced
- User Registration: ✅ JWT tokens generated, 3 points awarded
- Authenticated Extraction: ✅ Payment system validation working
- Background Removal: ✅ Portrait processing functional
- Pricing System: ✅ Point packages and subscription data available

Performance Baselines: PASS (5/5 metrics within thresholds)
- API Health Performance: ✅ <1000ms average
- Job Submission: ✅ <5000ms with rate limiting compliance
- Concurrent Load: ✅ 5 requests handled simultaneously
- Database Performance: ✅ <3000ms for pricing queries
- Resource Usage: ✅ System monitoring functional
```

### Environment Configuration

**Development Testing:**
```bash
# Configure for local development
API_BASE_URL=http://localhost:8000/api/v1
DB_PASSWORD=postgres
DB_NAME=smartycrop
DB_USER=postgres
```

**Production Testing:**
```bash
# Option 1: Use production script (RECOMMENDED)
# Set up environment variables first
export API_BASE_URL=https://www.smartycrop.com/api/v1
export DB_PASSWORD=your-production-password
export DB_NAME=smartycrop
export DB_HOST=your.prod.db.host
export DB_USER=smartycrop_user
export REDIS_HOST=your.prod.redis.host

./run_smoke_tests_production.sh           # Run all production tests
./run_smoke_tests_production.sh --health  # Run only health checks

# Option 2: Use environment file
cp .env.production.template .env.production
# Edit .env.production with your production values
source .env.production && ./run_smoke_tests_production.sh

# Option 3: Manual configuration for production
API_BASE_URL=https://www.smartycrop.com/api/v1 \
DB_PASSWORD=your-production-password \
DB_NAME=smartycrop \
ENVIRONMENT=production \
python -m pytest smoke_tests/ -v
```

### Integration with CI/CD

**GitHub Actions Example:**
```yaml
name: Smoke Tests
on: [push, pull_request]
jobs:
  smoke-tests:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: smartycrop
      redis:
        image: redis:7
    steps:
      - uses: actions/checkout@v3
      - name: Run Smoke Tests  
        run: |
          API_BASE_URL=http://localhost:8000/api/v1 \
          DB_PASSWORD=postgres \
          python -m pytest smoke_tests/ -v --tb=short
```

### Troubleshooting Tests

**Common Issues:**

**Rate Limiting (429 errors):** 
- ✅ Expected behavior - tests validate rate limiting works
- Anonymous users: 5 requests/60 seconds limit
- Tests include appropriate delays between requests

**Payment Required (402 errors):**
- ✅ Expected behavior - validates billing system works  
- Test users need points for authenticated extractions
- Tests verify payment system is properly enforced

**Database Connection Issues:**
- Ensure PostgreSQL is running with correct credentials
- Verify `.env.local` has matching database configuration
- Check Docker services are healthy: `docker-compose ps`

**Test Timeout Issues:**
- Increase timeout values in `smoke_tests/conftest.py`
- Check system resources (8GB+ RAM recommended)
- Verify AI models are downloaded and accessible

## 🎯 Three Processing Modes

1. **Icon Extraction** - Extract individual icons from grids and sprite sheets
2. **Portrait Removal** - Remove backgrounds from portrait images with AI precision
3. **Object Segmentation** - Segment and extract objects from complex backgrounds

> 💡 **New here?** Use the web interface for easy access, or the CLI scripts for batch processing.

## 🚀 **Which Script Should I Use?** - Quick Decision Guide

### 🤖 **NEW: Pure AI Processing (Recommended):**
```bash
# 🌟 PURE AI: Maximum quality, AI-only processing
python pure_ai_icon_extractor.py your_image.jpg -o output/

# Pure AI with ultra quality
python pure_ai_icon_extractor.py image.jpg --ai-quality ultra -o output/

# Pure AI with custom grid lines (pixel-perfect positioning)
python pure_ai_icon_extractor.py image.jpg --custom-grid-lines '{"horizontal":[{"position":25},{"position":75}],"vertical":[{"position":33},{"position":66}]}'
```

### 🎯 **Hybrid AI Processing:**
```bash
# ⭐ AI + Traditional fallback (good for compatibility)
python ai_icon_extractor.py your_image.jpg -o output/

# AI with custom grid lines (no cut-off icons!)
python ai_icon_extractor.py image.jpg --custom-grid-lines '{"horizontal":[{"position":25},{"position":75}],"vertical":[{"position":33},{"position":66}]}'
```

### ⚡ **For Quick Tasks - Enhanced Traditional:**
```bash
# Fast processing with enhanced algorithms (no AI setup needed)
python perfect-icon-extractor-black-bg.py your_image.jpg

# Original lite API (web interface)
python lite_api_fixed.py  # Visit http://localhost:8000
```

### 🤖 **For Web Applications - AI-Enhanced API:**
```bash
# Full AI-powered web API with real-time processing
python lite_api_ai.py  # Visit http://localhost:8000/docs
```

---

## 📋 **Deployment Comparison**

| Feature | Production | Lite |
|---------|------------|------|
| **Database** | PostgreSQL | SQLite |
| **Cache** | Redis | In-memory |
| **Queue** | Celery + Redis | Subprocess |
| **Storage** | S3/R2/Local | Local only |
| **WebSocket** | Optional | Disabled |
| **Scalability** | High | Limited |
| **Setup Time** | 10 mins | 2 mins |
| **Resource Usage** | High | Low |

## 📦 **Production Requirements**

### System Requirements
- Docker & Docker Compose
- 4GB+ RAM recommended (8GB for optimal performance)
- 10GB+ disk space
- Ports available: 80, 3000, 5432, 6379, 8000, 5555

### Environment Configuration

The project uses a single `.env` file for all environments. This file contains all configuration options with comments indicating which values should be changed for development vs production deployments.

```bash
# Configure the .env file
# The .env file contains all configuration with comments indicating
# which values to change for different environments
vim .env
```

**Note**: Unlike many projects that use separate `.env.development`, `.env.production`, etc., we use a single `.env` file to simplify configuration management. The file includes clear comments about which values to use for each environment.

**Key variables to update:**
```bash
# Environment
ENVIRONMENT=development  # Set to 'production' to disable API docs

# Database
DB_NAME=iconextractor
DB_USER=postgres
DB_PASSWORD=your_secure_password_here

# Security
SECRET_KEY=your-secret-key-change-this-in-production
JWT_SECRET_KEY=your-jwt-secret-key-change-this

# OAuth (optional)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret

# Stripe Payments (optional)
STRIPE_SECRET_KEY=sk_live_your-stripe-secret
STRIPE_PUBLISHABLE_KEY=pk_live_your-stripe-key

# Storage (optional S3/R2)
STORAGE_BACKEND=local  # or 's3' for cloud storage
S3_BUCKET_NAME=your-bucket
S3_ACCESS_KEY_ID=your-access-key
S3_SECRET_ACCESS_KEY=your-secret-key
```

