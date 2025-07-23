# Icon Extractor User Management System Design

## Executive Summary

This document outlines a comprehensive user management system for IconExtractor that includes:
- Free tier with watermarked outputs
- Point-based usage system
- Subscription plans
- OAuth (Google, Apple, Facebook) and email authentication
- Payment integration
- User dashboard and analytics

## System Architecture Overview

```mermaid
graph TB
    subgraph "Frontend"
        UI[React UI]
        Auth[Auth Components]
        Dashboard[User Dashboard]
        Payment[Payment UI]
    end
    
    subgraph "API Gateway"
        Gateway[API Gateway]
        RateLimit[Rate Limiter]
        AuthMiddle[Auth Middleware]
    end
    
    subgraph "Authentication Service"
        JWT[JWT Handler]
        OAuth[OAuth Providers]
        Email[Email Auth]
        Session[Session Manager]
    end
    
    subgraph "User Service"
        UserAPI[User API]
        Profile[Profile Manager]
        Points[Points Manager]
        Subscription[Subscription Manager]
    end
    
    subgraph "Payment Service"
        Stripe[Stripe Integration]
        PaymentAPI[Payment API]
        Webhook[Webhook Handler]
        Invoice[Invoice Generator]
    end
    
    subgraph "Processing Service"
        Extractor[Icon Extractor]
        Watermark[Watermark Engine]
        Queue[Job Queue]
    end
    
    subgraph "Database"
        Users[(Users)]
        ApiKeys[(API Keys)]
        Transactions[(Transactions)]
        Subscriptions[(Subscriptions)]
        Usage[(Usage Logs)]
    end
    
    subgraph "External Services"
        GoogleOAuth[Google OAuth]
        AppleID[Apple ID]
        FacebookOAuth[Facebook OAuth]
        StripeAPI[Stripe API]
        EmailSvc[Email Service]
    end
    
    UI --> Gateway
    Gateway --> AuthMiddle
    AuthMiddle --> UserAPI
    AuthMiddle --> Extractor
    
    OAuth --> GoogleOAuth
    OAuth --> AppleID
    OAuth --> FacebookOAuth
    Email --> EmailSvc
    
    UserAPI --> Users
    Points --> Users
    Subscription --> Subscriptions
    
    PaymentAPI --> Stripe
    Stripe --> StripeAPI
    Webhook --> PaymentAPI
    
    Extractor --> Watermark
    Watermark --> Queue
```

## Database Schema Design

### Core Tables

```sql
-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    email_verified BOOLEAN DEFAULT FALSE,
    password_hash VARCHAR(255), -- NULL for OAuth users
    full_name VARCHAR(255),
    avatar_url TEXT,
    auth_provider VARCHAR(50) NOT NULL, -- 'email', 'google', 'apple', 'facebook'
    auth_provider_id VARCHAR(255), -- OAuth provider user ID
    
    -- User status
    status VARCHAR(20) NOT NULL DEFAULT 'active', -- active, suspended, deleted
    role VARCHAR(20) NOT NULL DEFAULT 'user', -- user, admin
    
    -- Points and subscription
    points_balance INTEGER NOT NULL DEFAULT 3,
    subscription_id UUID REFERENCES subscriptions(id),
    
    -- Settings
    settings JSONB DEFAULT '{}',
    preferences JSONB DEFAULT '{}',
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP WITH TIME ZONE,
    deleted_at TIMESTAMP WITH TIME ZONE,
    
    CONSTRAINT check_auth_provider CHECK (
        (auth_provider = 'email' AND password_hash IS NOT NULL) OR
        (auth_provider IN ('google', 'apple', 'facebook') AND auth_provider_id IS NOT NULL)
    )
);

-- Subscriptions table
CREATE TABLE subscriptions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Subscription details
    plan_id VARCHAR(50) NOT NULL, -- 'monthly_40', 'annual_400'
    status VARCHAR(20) NOT NULL, -- 'active', 'cancelled', 'expired', 'past_due'
    
    -- Billing
    stripe_subscription_id VARCHAR(255) UNIQUE,
    stripe_customer_id VARCHAR(255),
    
    -- Points
    points_per_period INTEGER NOT NULL,
    points_remaining INTEGER NOT NULL,
    
    -- Dates
    current_period_start TIMESTAMP WITH TIME ZONE NOT NULL,
    current_period_end TIMESTAMP WITH TIME ZONE NOT NULL,
    cancelled_at TIMESTAMP WITH TIME ZONE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Points transactions table
CREATE TABLE points_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Transaction details
    type VARCHAR(20) NOT NULL, -- 'purchase', 'subscription', 'usage', 'refund', 'bonus'
    amount INTEGER NOT NULL, -- positive for credit, negative for debit
    balance_after INTEGER NOT NULL,
    
    -- Reference
    reference_type VARCHAR(50), -- 'payment', 'extraction', 'subscription_renewal'
    reference_id UUID,
    
    -- Payment details (for purchases)
    payment_amount DECIMAL(10, 2),
    currency VARCHAR(3) DEFAULT 'USD',
    stripe_payment_intent_id VARCHAR(255),
    
    description TEXT,
    metadata JSONB DEFAULT '{}',
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Payments table
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    
    -- Payment details
    type VARCHAR(20) NOT NULL, -- 'points', 'subscription'
    amount DECIMAL(10, 2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    status VARCHAR(20) NOT NULL, -- 'pending', 'completed', 'failed', 'refunded'
    
    -- Stripe
    stripe_payment_intent_id VARCHAR(255) UNIQUE,
    stripe_payment_method_id VARCHAR(255),
    
    -- What was purchased
    product_type VARCHAR(50) NOT NULL, -- 'points_10', 'subscription_monthly'
    product_quantity INTEGER DEFAULT 1,
    
    -- Metadata
    metadata JSONB DEFAULT '{}',
    error_message TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE
);

-- User API keys relationship
CREATE TABLE user_api_keys (
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    api_key_id UUID NOT NULL REFERENCES api_keys(id) ON DELETE CASCADE,
    
    -- Permissions
    is_primary BOOLEAN DEFAULT FALSE,
    permissions JSONB DEFAULT '["extract"]',
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    
    PRIMARY KEY (user_id, api_key_id)
);

-- OAuth state for security
CREATE TABLE oauth_states (
    state VARCHAR(255) PRIMARY KEY,
    provider VARCHAR(50) NOT NULL,
    redirect_uri TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL
);

-- Watermark configurations (simplified)
CREATE TABLE watermark_configs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    is_default BOOLEAN DEFAULT FALSE,
    
    -- Simple text watermark settings
    text VARCHAR(255) NOT NULL DEFAULT 'IconExtractor',
    font_family VARCHAR(100) DEFAULT 'Arial',
    font_size_percentage INTEGER DEFAULT 10, -- % of image dimension
    font_color VARCHAR(7) DEFAULT '#CCCCCC',
    opacity DECIMAL(3, 2) DEFAULT 0.3,
    rotation DECIMAL(5, 2) DEFAULT -45, -- degrees
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Usage logs with user tracking
ALTER TABLE extraction_logs ADD COLUMN user_id UUID REFERENCES users(id);
ALTER TABLE extraction_logs ADD COLUMN is_watermarked BOOLEAN DEFAULT FALSE;

-- Indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_auth_provider ON users(auth_provider, auth_provider_id);
CREATE INDEX idx_users_status ON users(status);
CREATE INDEX idx_subscriptions_user_id ON subscriptions(user_id);
CREATE INDEX idx_subscriptions_status ON subscriptions(status);
CREATE INDEX idx_points_transactions_user_id ON points_transactions(user_id);
CREATE INDEX idx_payments_user_id ON payments(user_id);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_oauth_states_expires_at ON oauth_states(expires_at);
```

## API Endpoints Design

### Authentication Endpoints

```yaml
Authentication:
  /api/v1/auth/register:
    POST:
      description: Register new user with email
      body:
        email: string
        password: string
        full_name: string
      response:
        user: User
        access_token: string
        refresh_token: string

  /api/v1/auth/login:
    POST:
      description: Login with email/password
      body:
        email: string
        password: string
      response:
        user: User
        access_token: string
        refresh_token: string

  /api/v1/auth/oauth/google:
    GET:
      description: Initiate Google OAuth flow
      query:
        redirect_uri: string
      response:
        redirect_url: string

  /api/v1/auth/oauth/google/callback:
    GET:
      description: Google OAuth callback
      query:
        code: string
        state: string
      response:
        user: User
        access_token: string
        refresh_token: string

  /api/v1/auth/oauth/apple:
    POST:
      description: Apple ID authentication
      body:
        id_token: string
        authorization_code: string
      response:
        user: User
        access_token: string
        refresh_token: string

  /api/v1/auth/oauth/facebook:
    GET:
      description: Initiate Facebook OAuth flow
      query:
        redirect_uri: string
      response:
        redirect_url: string

  /api/v1/auth/oauth/facebook/callback:
    GET:
      description: Facebook OAuth callback
      query:
        code: string
        state: string
      response:
        user: User
        access_token: string
        refresh_token: string

  /api/v1/auth/refresh:
    POST:
      description: Refresh access token
      body:
        refresh_token: string
      response:
        access_token: string
        refresh_token: string

  /api/v1/auth/logout:
    POST:
      description: Logout user
      headers:
        Authorization: Bearer <token>

  /api/v1/auth/verify-email:
    POST:
      description: Verify email address
      body:
        token: string

  /api/v1/auth/forgot-password:
    POST:
      description: Request password reset
      body:
        email: string

  /api/v1/auth/reset-password:
    POST:
      description: Reset password
      body:
        token: string
        new_password: string
```

### User Management Endpoints

```yaml
User Management:
  /api/v1/users/me:
    GET:
      description: Get current user profile
      response:
        user: User
        points_balance: integer
        subscription: Subscription
        usage_stats: UsageStats

    PATCH:
      description: Update user profile
      body:
        full_name: string
        avatar_url: string
        preferences: object

  /api/v1/users/me/points:
    GET:
      description: Get points balance and history
      response:
        balance: integer
        transactions: PointsTransaction[]

  /api/v1/users/me/subscription:
    GET:
      description: Get subscription details
      response:
        subscription: Subscription
        next_renewal: datetime
        points_remaining: integer

  /api/v1/users/me/api-keys:
    GET:
      description: List user's API keys
      response:
        api_keys: ApiKey[]

    POST:
      description: Create new API key
      body:
        name: string
        permissions: string[]
      response:
        api_key: ApiKey
        secret_key: string

  /api/v1/users/me/usage:
    GET:
      description: Get usage statistics
      query:
        start_date: date
        end_date: date
      response:
        total_extractions: integer
        points_used: integer
        daily_usage: DailyUsage[]

  /api/v1/users/me/delete:
    POST:
      description: Delete user account
      body:
        confirmation: string
```

### Payment Endpoints

```yaml
Payments:
  /api/v1/payments/products:
    GET:
      description: List available products
      response:
        points_packages: PointsPackage[]
        subscriptions: SubscriptionPlan[]

  /api/v1/payments/checkout/points:
    POST:
      description: Create checkout session for points
      body:
        package_id: string # 'points_10'
      response:
        checkout_url: string
        session_id: string

  /api/v1/payments/checkout/subscription:
    POST:
      description: Create subscription checkout
      body:
        plan_id: string # 'monthly_40'
      response:
        checkout_url: string
        session_id: string

  /api/v1/payments/subscription/cancel:
    POST:
      description: Cancel subscription
      response:
        subscription: Subscription
        cancellation_date: datetime

  /api/v1/payments/subscription/resume:
    POST:
      description: Resume cancelled subscription
      response:
        subscription: Subscription

  /api/v1/payments/history:
    GET:
      description: Get payment history
      response:
        payments: Payment[]

  /api/v1/payments/webhook:
    POST:
      description: Stripe webhook endpoint
      headers:
        Stripe-Signature: string
      body: StripeEvent
```

### Modified Extraction Endpoints

```yaml
Extraction (Modified):
  /api/v1/extract:
    POST:
      description: Extract icon (modified to check user auth)
      headers:
        Authorization: Bearer <token> # Optional
      body:
        image: file
        mode: string
        options: object
      response:
        extraction_id: string
        result_url: string
        is_watermarked: boolean
        points_used: integer

  /api/v1/extract/anonymous:
    POST:
      description: Anonymous extraction (always watermarked)
      body:
        image: file
        mode: string
      response:
        result_url: string
        is_watermarked: true
```

## Authentication Integration with API Keys

### Dual Authentication System

The system will support two authentication methods that work together:

1. **JWT Tokens (for Web/Mobile UI)**
   - Used for user sessions in the web interface
   - Short-lived (15 minutes) with refresh tokens
   - Contains user ID, email, and permissions
   - Used for dashboard, account management, payments

2. **API Keys (for Programmatic Access)**
   - Used for direct API access (SDKs, integrations)
   - Long-lived with optional expiration
   - Each API key is owned by a user
   - Tracks usage per key for analytics

### Authentication Flow Decision Tree

```python
async def authenticate_request(request: Request) -> AuthContext:
    """Unified authentication handler"""
    
    # Check for API Key first (Bearer token starting with 'ik_')
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer ik_'):
        api_key = auth_header.replace('Bearer ', '')
        key_data = await validate_api_key(api_key)
        if key_data:
            # Get the user who owns this API key
            user = await get_user_by_api_key(key_data.api_key_id)
            return AuthContext(
                user_id=user.id,
                auth_method='api_key',
                api_key_id=key_data.api_key_id,
                rate_limit=key_data.rate_limit
            )
    
    # Check for JWT token
    elif auth_header.startswith('Bearer ') and not auth_header.startswith('Bearer ik_'):
        jwt_token = auth_header.replace('Bearer ', '')
        try:
            payload = jwt.decode(jwt_token, SECRET_KEY, algorithms=['HS256'])
            return AuthContext(
                user_id=payload['user_id'],
                auth_method='jwt',
                email=payload['email'],
                rate_limit=get_user_rate_limit(payload['user_id'])
            )
        except jwt.ExpiredSignatureError:
            raise AuthenticationError("Token expired")
    
    # No authentication provided
    return AuthContext(
        user_id=None,
        auth_method='anonymous',
        rate_limit=10  # Anonymous rate limit
    )
```

### API Key Management for Users

```python
class UserApiKeyService:
    async def create_api_key(self, user_id: UUID, name: str) -> dict:
        """Create a new API key for a user"""
        # Generate new API key
        api_key = f"ik_{secrets.token_urlsafe(32)}"
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()
        
        # Create API key record
        api_key_record = await create_api_key({
            'key_hash': key_hash,
            'name': name,
            'rate_limit': 60,  # Default 60 requests/minute
            'is_active': True
        })
        
        # Link to user
        await create_user_api_key_link({
            'user_id': user_id,
            'api_key_id': api_key_record.id,
            'is_primary': False,
            'permissions': ['extract']
        })
        
        return {
            'api_key': api_key,  # Only returned once
            'api_key_id': api_key_record.id,
            'name': name
        }
    
    async def list_user_api_keys(self, user_id: UUID) -> List[ApiKeyInfo]:
        """List all API keys for a user"""
        return await get_api_keys_by_user(user_id)
    
    async def revoke_api_key(self, user_id: UUID, api_key_id: UUID):
        """Revoke an API key"""
        # Verify ownership
        if not await user_owns_api_key(user_id, api_key_id):
            raise PermissionError("Not authorized")
        
        await deactivate_api_key(api_key_id)
```

## Authentication Flow

### Email Registration Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant Database
    participant Email Service
    
    User->>Frontend: Enter email, password, name
    Frontend->>API: POST /auth/register
    API->>Database: Check if email exists
    Database-->>API: Email available
    API->>Database: Create user (status: pending)
    API->>Email Service: Send verification email
    API-->>Frontend: Return tokens + user
    Frontend-->>User: Show success, prompt to verify
    
    User->>Email Service: Click verification link
    Email Service->>API: POST /auth/verify-email
    API->>Database: Update user (email_verified: true)
    API-->>User: Redirect to app
```

### OAuth Flow (Google/Apple/Facebook)

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant OAuth Provider
    participant Database
    
    User->>Frontend: Click "Sign in with Google"
    Frontend->>API: GET /auth/oauth/google
    API->>API: Generate state token
    API->>Database: Store state token
    API-->>Frontend: Return OAuth URL
    Frontend->>OAuth Provider: Redirect to OAuth
    
    User->>OAuth Provider: Authorize
    OAuth Provider->>API: Redirect with code
    API->>OAuth Provider: Exchange code for tokens
    OAuth Provider-->>API: Return user info
    
    API->>Database: Find or create user
    API->>API: Generate JWT tokens
    API-->>Frontend: Return tokens + user
    Frontend-->>User: Logged in
```

## Points System Design

### Points Economy

1. **Free Tier**
   - Anonymous users: Unlimited extractions with watermark
   - No points required for watermarked extractions

2. **Registered Users**
   - Initial bonus: 3 points
   - 1 point = 1 extraction without watermark

3. **Points Packages**
   - 10 points: $1.99 ($0.199/point)
   - 50 points: $8.99 ($0.180/point) - 10% discount
   - 100 points: $14.99 ($0.150/point) - 25% discount

4. **Subscription Plans**
   - Monthly: $6.99 for 40 points/month ($0.175/point)
   - Annual: $69.99 for 500 points/year ($0.140/point) - ~17% discount

### Points Usage Flow

```python
async def process_extraction(user_id: Optional[UUID], image: bytes, options: dict):
    # Check if user is authenticated
    if not user_id:
        # Anonymous user - always watermark
        result = await extract_icon(image, options)
        return apply_watermark(result, get_default_watermark())
    
    # Get user and check points
    user = await get_user(user_id)
    
    # Check if user wants watermarked version
    if options.get('accept_watermark', False):
        result = await extract_icon(image, options)
        return apply_watermark(result, get_user_watermark(user))
    
    # Check points balance
    if user.points_balance < 1:
        raise InsufficientPointsError("Not enough points")
    
    # Deduct points
    await deduct_points(user_id, 1, reference_type='extraction')
    
    # Process without watermark
    result = await extract_icon(image, options)
    return result
```

## Watermark System (Simplified)

### Watermark Configuration

```python
@dataclass
class WatermarkConfig:
    text: str = "IconExtractor"  # Text-only watermark
    position: str = "center"  # Always center position
    opacity: float = 0.3  # Semi-transparent
    font_family: str = "Arial"
    font_size_percentage: int = 10  # % of image dimension
    font_color: str = "#CCCCCC"  # Light gray for subtlety
    rotation: float = -45  # Diagonal watermark
```

### Watermark Application (Simplified)

```python
from PIL import Image, ImageDraw, ImageFont
import math

class SimpleWatermarkEngine:
    def __init__(self, config: WatermarkConfig):
        self.config = config
    
    def apply_watermark(self, image: Image.Image) -> Image.Image:
        """Apply simple centered text watermark to image"""
        # Convert to RGBA if needed
        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        
        # Create transparent overlay
        overlay = Image.new('RGBA', image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        # Calculate font size based on image dimensions
        img_width, img_height = image.size
        font_size = int(min(img_width, img_height) * self.config.font_size_percentage / 100)
        
        try:
            font = ImageFont.truetype(self.config.font_family, font_size)
        except:
            font = ImageFont.load_default()
        
        # Get text dimensions
        bbox = draw.textbbox((0, 0), self.config.text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Calculate center position
        center_x = img_width // 2
        center_y = img_height // 2
        
        # Create rotated text overlay
        if self.config.rotation != 0:
            # Create a larger temporary image for rotation
            diagonal = int(math.sqrt(img_width**2 + img_height**2))
            temp_img = Image.new('RGBA', (diagonal, diagonal), (0, 0, 0, 0))
            temp_draw = ImageDraw.Draw(temp_img)
            
            # Draw text in center of temp image
            temp_center = diagonal // 2
            temp_draw.text(
                (temp_center - text_width // 2, temp_center - text_height // 2),
                self.config.text,
                font=font,
                fill=self.config.font_color + hex(int(255 * self.config.opacity))[2:].zfill(2)
            )
            
            # Rotate and paste onto overlay
            rotated = temp_img.rotate(self.config.rotation, expand=False)
            overlay.paste(rotated, ((img_width - diagonal) // 2, (img_height - diagonal) // 2), rotated)
        else:
            # Draw text directly centered
            draw.text(
                (center_x - text_width // 2, center_y - text_height // 2),
                self.config.text,
                font=font,
                fill=self.config.font_color + hex(int(255 * self.config.opacity))[2:].zfill(2)
            )
        
        # Composite the watermark onto the original image
        result = Image.alpha_composite(image, overlay)
        
        return result
```

## Payment Integration

### Stripe Integration Architecture

```python
# Payment service
class PaymentService:
    def __init__(self, stripe_secret_key: str):
        stripe.api_key = stripe_secret_key
        self.products = self._initialize_products()
    
    def _initialize_products(self):
        """Initialize Stripe products and prices"""
        return {
            'points_10': {
                'product_id': 'prod_xxxxx',
                'price_id': 'price_xxxxx',
                'amount': 199,  # $1.99
                'currency': 'usd',
                'points': 10
            },
            'points_50': {
                'product_id': 'prod_yyyyy',
                'price_id': 'price_yyyyy',
                'amount': 899,  # $8.99
                'currency': 'usd',
                'points': 50
            },
            'points_100': {
                'product_id': 'prod_zzzzz',
                'price_id': 'price_zzzzz',
                'amount': 1499,  # $14.99
                'currency': 'usd',
                'points': 100
            },
            'subscription_monthly': {
                'product_id': 'prod_aaaaa',
                'price_id': 'price_aaaaa',
                'amount': 699,  # $6.99
                'currency': 'usd',
                'interval': 'month',
                'points': 40
            },
            'subscription_annual': {
                'product_id': 'prod_bbbbb',
                'price_id': 'price_bbbbb',
                'amount': 6999,  # $69.99
                'currency': 'usd',
                'interval': 'year',
                'points': 500
            }
        }
    
    async def create_checkout_session(
        self, 
        user_id: UUID, 
        product_key: str,
        success_url: str,
        cancel_url: str
    ) -> str:
        """Create Stripe checkout session"""
        product = self.products[product_key]
        
        # Get or create Stripe customer
        user = await get_user(user_id)
        customer_id = await self._get_or_create_customer(user)
        
        # Create checkout session
        session = stripe.checkout.Session.create(
            customer=customer_id,
            payment_method_types=['card'],
            line_items=[{
                'price': product['price_id'],
                'quantity': 1,
            }],
            mode='payment' if 'interval' not in product else 'subscription',
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={
                'user_id': str(user_id),
                'product_key': product_key
            }
        )
        
        return session.url
    
    async def handle_webhook(self, payload: bytes, signature: str):
        """Handle Stripe webhook events"""
        try:
            event = stripe.Webhook.construct_event(
                payload, signature, self.webhook_secret
            )
        except ValueError:
            raise InvalidWebhookError()
        
        if event['type'] == 'checkout.session.completed':
            await self._handle_checkout_completed(event['data']['object'])
        elif event['type'] == 'customer.subscription.updated':
            await self._handle_subscription_updated(event['data']['object'])
        elif event['type'] == 'customer.subscription.deleted':
            await self._handle_subscription_cancelled(event['data']['object'])
        elif event['type'] == 'invoice.payment_succeeded':
            await self._handle_invoice_paid(event['data']['object'])
```

## Frontend Components

### User Dashboard Design

```typescript
// User dashboard components
interface UserDashboard {
  profile: UserProfile;
  points: PointsWidget;
  subscription: SubscriptionWidget;
  usage: UsageChart;
  apiKeys: ApiKeyManager;
  payments: PaymentHistory;
}

// Points widget
const PointsWidget: React.FC = () => {
  const { user } = useAuth();
  const { balance, transactions } = usePoints();
  
  return (
    <Card>
      <CardHeader>
        <Title>Points Balance</Title>
        <Balance>{balance}</Balance>
      </CardHeader>
      <CardBody>
        <BuyPointsButton />
        <RecentTransactions transactions={transactions.slice(0, 5)} />
      </CardBody>
    </Card>
  );
};

// Subscription widget
const SubscriptionWidget: React.FC = () => {
  const { subscription, isLoading } = useSubscription();
  
  if (!subscription) {
    return <SubscribeCard />;
  }
  
  return (
    <Card>
      <CardHeader>
        <Title>Subscription</Title>
        <Status>{subscription.status}</Status>
      </CardHeader>
      <CardBody>
        <Plan>{subscription.plan.name}</Plan>
        <PointsRemaining>
          {subscription.pointsRemaining} / {subscription.plan.pointsPerPeriod}
        </PointsRemaining>
        <NextRenewal>
          Renews: {formatDate(subscription.nextRenewalDate)}
        </NextRenewal>
        <ManageSubscriptionButton />
      </CardBody>
    </Card>
  );
};
```

### Authentication UI Flow

```typescript
// Auth provider component
export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    // Check for existing session
    checkSession().then(setUser).finally(() => setLoading(false));
  }, []);
  
  const login = async (email: string, password: string) => {
    const response = await api.post('/auth/login', { email, password });
    setUser(response.data.user);
    localStorage.setItem('access_token', response.data.access_token);
    localStorage.setItem('refresh_token', response.data.refresh_token);
  };
  
  const loginWithGoogle = async () => {
    const { redirect_url } = await api.get('/auth/oauth/google');
    window.location.href = redirect_url;
  };
  
  const loginWithApple = async () => {
    // Apple ID JS SDK integration
    const response = await AppleID.auth.signIn();
    const { user, tokens } = await api.post('/auth/oauth/apple', {
      id_token: response.authorization.id_token,
      authorization_code: response.authorization.code
    });
    setUser(user);
    localStorage.setItem('access_token', tokens.access_token);
  };
  
  const loginWithFacebook = async () => {
    const { redirect_url } = await api.get('/auth/oauth/facebook');
    window.location.href = redirect_url;
  };
  
  return (
    <AuthContext.Provider value={{
      user,
      loading,
      login,
      loginWithGoogle,
      loginWithApple,
      loginWithFacebook,
      logout,
      register
    }}>
      {children}
    </AuthContext.Provider>
  );
};
```

## Security Considerations

### Authentication Security

1. **Password Requirements**
   - Minimum 8 characters
   - Must contain uppercase, lowercase, number, and special character
   - Check against common password lists
   - Implement rate limiting on login attempts

2. **OAuth Security**
   - Use state parameter to prevent CSRF
   - Validate redirect URIs
   - Short-lived state tokens (5 minutes)
   - Secure token storage

3. **JWT Security**
   - Short-lived access tokens (15 minutes)
   - Longer refresh tokens (30 days)
   - Refresh token rotation
   - Secure HttpOnly cookies for web

### Payment Security

1. **PCI Compliance**
   - Never store credit card information
   - Use Stripe's hosted checkout
   - Implement webhook signature validation
   - Log all payment events

2. **Points Security**
   - Atomic transactions for points deduction
   - Audit trail for all point transactions
   - Rate limiting on extraction endpoints
   - Fraud detection for unusual usage patterns

## Rate Limiting Strategy

### Tiered Rate Limits

1. **Anonymous Users (No Authentication)**
   - 10 POST requests per hour per IP address
   - Applies to extraction endpoints only
   - Returns 429 Too Many Requests when exceeded
   - Watermark always applied

2. **Authenticated Users (Free Tier)**
   - 60 requests per minute
   - Based on user ID, not IP
   - Shared across all user's API keys
   - Can use points for non-watermarked extractions

3. **Paid Users (Subscription/Points)**
   - 120 requests per minute (2x free tier)
   - Priority queue processing
   - Burst allowance for temporary spikes

### Rate Limiting Implementation

```python
from datetime import datetime, timedelta
import redis
from fastapi import HTTPException

class RateLimiter:
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    async def check_rate_limit(self, auth_context: AuthContext, request_path: str):
        """Check if request is within rate limits"""
        
        # Determine rate limit based on auth method
        if auth_context.auth_method == 'anonymous':
            # For anonymous users, limit POST requests
            if request_path.startswith('/api/v1/extract'):
                key = f"rate_limit:anon:{auth_context.ip_address}"
                limit = 10
                window = 3600  # 1 hour
            else:
                return  # No limit for other endpoints
        
        elif auth_context.user_id:
            # Authenticated users
            key = f"rate_limit:user:{auth_context.user_id}"
            limit = auth_context.rate_limit or 60
            window = 60  # 1 minute
        
        else:
            return  # No limit
        
        # Check current count
        current = await self.redis.incr(key)
        if current == 1:
            # First request, set expiry
            await self.redis.expire(key, window)
        
        if current > limit:
            # Calculate time until reset
            ttl = await self.redis.ttl(key)
            raise HTTPException(
                status_code=429,
                detail={
                    "error": "Rate limit exceeded",
                    "limit": limit,
                    "window": window,
                    "retry_after": ttl
                },
                headers={
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(int(datetime.now().timestamp()) + ttl),
                    "Retry-After": str(ttl)
                }
            )
        
        # Add rate limit headers to response
        return {
            "X-RateLimit-Limit": str(limit),
            "X-RateLimit-Remaining": str(limit - current),
            "X-RateLimit-Reset": str(int(datetime.now().timestamp()) + await self.redis.ttl(key))
        }

# Middleware integration
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    # Get authentication context
    auth_context = await authenticate_request(request)
    auth_context.ip_address = request.client.host
    
    # Check rate limits
    rate_limiter = RateLimiter(redis_client)
    headers = await rate_limiter.check_rate_limit(auth_context, request.url.path)
    
    # Process request
    response = await call_next(request)
    
    # Add rate limit headers
    if headers:
        for key, value in headers.items():
            response.headers[key] = value
    
    return response
```

### Rate Limit Configuration

```yaml
rate_limits:
  anonymous:
    extraction_endpoints:
      limit: 10
      window: 3600  # 1 hour
      applies_to:
        - POST /api/v1/extract
        - POST /api/v1/extract/anonymous
  
  authenticated:
    free_tier:
      limit: 60
      window: 60  # 1 minute
      burst: 10  # Allow 10 extra requests
    
    paid_tier:
      limit: 120
      window: 60
      burst: 20
  
  api_keys:
    default: 60
    custom: # Can be set per API key
      min: 10
      max: 1000
```

## Implementation Phases

### Phase 1: Foundation (Week 1-2)
- [ ] Database schema implementation
- [ ] User model and basic CRUD
- [ ] Email authentication system
- [ ] JWT token management
- [ ] Update existing auth middleware

### Phase 2: OAuth Integration (Week 2-3)
- [ ] Google OAuth implementation
- [ ] Apple ID implementation
- [ ] Facebook OAuth implementation
- [ ] OAuth state management
- [ ] Account linking for existing users

### Phase 3: Points System (Week 3-4)
- [ ] Points transaction system
- [ ] Points deduction logic
- [ ] Integration with extraction API
- [ ] Points balance tracking

### Phase 4: Payment Integration (Week 4-5)
- [ ] Stripe account setup
- [ ] Product and price creation
- [ ] Checkout flow implementation
- [ ] Webhook handling
- [ ] Payment history

### Phase 5: Subscription System (Week 5-6)
- [ ] Subscription management
- [ ] Recurring billing
- [ ] Points allocation on renewal
- [ ] Cancellation flow

### Phase 6: Simplified Watermark System (Week 6-7)
- [ ] Simple text watermark engine implementation
- [ ] Center-positioned diagonal watermark
- [ ] Integration with extraction pipeline
- [ ] Admin interface for watermark text configuration

### Phase 7: Frontend Implementation (Week 7-8)
- [ ] Authentication UI components
- [ ] User dashboard
- [ ] Payment flow UI
- [ ] Points purchase flow
- [ ] API key management UI

### Phase 8: Rate Limiting & Security (Week 8)
- [ ] Rate limiting middleware implementation
- [ ] Anonymous user rate limiting (10/hour)
- [ ] Redis integration for rate limit storage
- [ ] Security headers and CSRF protection

### Phase 9: Testing & Deployment (Week 9)
- [ ] Comprehensive testing
- [ ] Security audit
- [ ] Performance optimization
- [ ] Deployment scripts
- [ ] Monitoring setup

## Monitoring and Analytics

### Key Metrics to Track

1. **User Metrics**
   - Daily/Monthly active users
   - Registration conversion rate
   - Login success rate
   - OAuth vs email registration ratio

2. **Usage Metrics**
   - Extractions per user
   - Watermarked vs non-watermarked ratio
   - Points consumption rate
   - API usage patterns

3. **Business Metrics**
   - Revenue per user
   - Conversion rate (free to paid)
   - Subscription retention rate
   - Average points purchase value
   - Churn rate

4. **Technical Metrics**
   - API response times
   - Extraction processing time
   - Error rates
   - Database query performance

### Analytics Implementation

```python
# Analytics service
class AnalyticsService:
    async def track_event(
        self,
        user_id: Optional[UUID],
        event_type: str,
        properties: dict
    ):
        """Track user events for analytics"""
        event = {
            'user_id': user_id,
            'event_type': event_type,
            'properties': properties,
            'timestamp': datetime.utcnow(),
            'session_id': get_session_id(),
            'ip_address': get_client_ip(),
            'user_agent': get_user_agent()
        }
        
        # Send to analytics pipeline
        await self.event_queue.send(event)
        
        # Real-time metrics
        if event_type in REAL_TIME_METRICS:
            await self.metrics_store.increment(event_type)

# Usage tracking
await analytics.track_event(
    user_id=current_user.id,
    event_type='extraction_completed',
    properties={
        'mode': 'enhanced',
        'is_watermarked': False,
        'points_used': 1,
        'processing_time': 2.34
    }
)
```

## Admin Panel Features

### User Management
- View all users with filters
- User details and activity
- Manual points adjustment
- Subscription management
- Account suspension/reactivation

### Analytics Dashboard
- Real-time usage statistics
- Revenue tracking
- User growth charts
- Conversion funnel analysis
- Cohort analysis

### Configuration Management
- Watermark configuration
- Pricing adjustments
- Feature flags
- Rate limit configuration

### Support Tools
- User search
- Transaction history
- Refund processing
- Debug tools

## Conclusion

This comprehensive user management system provides:
- Flexible authentication options (email, Google, Apple, Facebook)
- Dual authentication system (JWT tokens for UI, API keys for programmatic access)
- Fair and transparent pricing model with points system
- Simple watermark implementation (center diagonal text)
- Tiered rate limiting (10/hour anonymous, 60/min authenticated, 120/min paid)
- Robust payment processing via Stripe
- Detailed analytics for business insights
- Scalable architecture for growth

The system balances user convenience with business sustainability, providing:
- Clear upgrade path from free to paid usage
- Generous free tier with watermarking for anonymous users
- Protection against abuse through rate limiting
- Simple but effective watermarking system
- Flexible API access through both UI sessions and API keys