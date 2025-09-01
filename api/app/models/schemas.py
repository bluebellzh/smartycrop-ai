"""
API Request/Response Schemas
"""
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any, Union
from pydantic import (
    BaseModel,
    Field,
    HttpUrl,
    field_validator,
    model_validator,
    EmailStr,
)
from decimal import Decimal
import uuid


class JobStatus(str, Enum):
    """Job processing status"""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ExportFormat(str, Enum):
    """Supported export formats"""

    PNG = "png"
    SVG = "svg"
    SPRITE_SHEET = "sprite_sheet"
    ZIP = "zip"


class ProcessingStep(str, Enum):
    """Processing step for two-phase background replacement"""

    REMOVE = "REMOVE"
    APPLY = "APPLY"
    SINGLE = "SINGLE"


class BackgroundType(str, Enum):
    """Background type options"""

    COLOR = "color"
    GRADIENT = "gradient"
    PATTERN = "pattern"
    IMAGE = "image"


class GridLine(BaseModel):
    """Individual grid line specification"""

    id: str = Field(..., description="Unique identifier for the grid line")
    position: float = Field(
        ..., ge=0, le=100, description="Position as percentage (0-100)"
    )


class CustomGridLines(BaseModel):
    """Custom grid line positions"""

    horizontal: List[GridLine] = Field(
        default_factory=list, description="Horizontal grid lines"
    )
    vertical: List[GridLine] = Field(
        default_factory=list, description="Vertical grid lines"
    )


class GridSpecification(BaseModel):
    """Grid specification for icon extraction"""

    rows: Optional[int] = Field(None, ge=1, le=20, description="Number of rows in grid")
    cols: Optional[int] = Field(
        None, ge=1, le=20, description="Number of columns in grid"
    )
    custom_lines: Optional[CustomGridLines] = Field(
        None, description="Custom grid line positions"
    )


class ExtractionRequest(BaseModel):
    """Icon extraction job request"""

    image_url: Optional[HttpUrl] = Field(None, description="URL of image to process")
    grid: Optional[GridSpecification] = Field(
        None, description="Manual grid specification"
    )
    webhook_url: Optional[HttpUrl] = Field(
        None, description="Webhook URL for completion notification"
    )
    export_formats: List[ExportFormat] = Field(
        default=[ExportFormat.PNG], description="Desired export formats"
    )
    processing_step: Optional[ProcessingStep] = Field(
        default=ProcessingStep.SINGLE,
        description="Processing step for two-phase background replacement",
    )
    background_config: Optional["BackgroundConfig"] = Field(
        None, description="Background configuration (for single-step processing)"
    )
    metadata: Optional[Dict[str, Any]] = Field(None, description="Custom metadata")

    @field_validator("export_formats")
    @classmethod
    def validate_formats(cls, v):
        if not v:
            raise ValueError("At least one export format must be specified")
        return list(set(v))  # Remove duplicates


class BatchExtractionRequest(BaseModel):
    """Batch extraction request"""

    jobs: List[ExtractionRequest] = Field(..., min_items=1, max_items=100)
    webhook_url: Optional[HttpUrl] = Field(
        None, description="Webhook URL for batch completion"
    )


class UploadUrlRequest(BaseModel):
    """Request for presigned upload URL"""

    filename: str = Field(..., min_length=1, max_length=255)
    content_type: str = Field(
        default="image/png", pattern="^image/(png|jpg|jpeg|gif|webp)$"
    )
    expires_in: int = Field(default=3600, ge=300, le=86400)


class UploadUrlResponse(BaseModel):
    """Presigned upload URL response"""

    upload_url: HttpUrl
    file_key: str
    expires_at: datetime


class JobResponse(BaseModel):
    """Job creation response"""

    job_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: JobStatus
    created_at: datetime
    updated_at: datetime
    estimated_completion: Optional[datetime] = None
    progress: Optional[float] = Field(None, ge=0, le=100)


class IconInfo(BaseModel):
    """Individual icon information"""

    name: str
    size: tuple[int, int]
    grid_position: Optional[tuple[int, int]]
    download_url: Optional[HttpUrl]


class ExtractionResult(BaseModel):
    """Extraction job results"""

    job_id: str
    status: JobStatus
    created_at: datetime
    completed_at: Optional[datetime]
    processing_time_ms: Optional[int]

    source_image: Dict[str, Any]
    grid_info: Optional[Dict[str, Any]]
    background_info: Optional[Dict[str, Any]]

    icons_extracted: int
    icons: List[IconInfo]

    export_urls: Dict[ExportFormat, HttpUrl]
    error: Optional[str] = None


class JobStatusResponse(BaseModel):
    """Job status query response"""

    job_id: str
    status: str  # Changed from JobStatus to str for flexibility
    progress: Optional[float] = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    estimated_completion: Optional[datetime] = None
    result_url: Optional[str] = None
    intermediate_result_url: Optional[str] = None
    error_message: Optional[str] = None
    original_url: Optional[str] = None
    error: Optional[str] = None


class BatchStatusResponse(BaseModel):
    """Batch job status response"""

    batch_id: str
    total_jobs: int
    completed_jobs: int
    failed_jobs: int
    processing_jobs: Optional[int] = 0
    status: JobStatus
    progress: Optional[float] = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    estimated_completion: Optional[datetime] = None
    points_used: Optional[int] = 0
    points_reserved: Optional[int] = 0
    jobs: List[JobStatusResponse]


class ErrorResponse(BaseModel):
    """Standard error response"""

    error: str
    error_code: str
    detail: Optional[str] = None
    request_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    """Health check response"""

    status: str = "healthy"
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    services: Dict[str, str]


class UsageStats(BaseModel):
    """API usage statistics"""

    period_start: datetime
    period_end: datetime
    total_requests: int
    successful_extractions: int
    failed_extractions: int
    total_icons_extracted: int
    storage_used_mb: float
    compute_time_seconds: float


class ApiKeyInfo(BaseModel):
    """API key information"""

    key_id: str
    name: str
    created_at: datetime
    last_used: Optional[datetime]
    rate_limit: int
    usage_stats: Optional[UsageStats]


class GradientConfig(BaseModel):
    """Gradient background configuration"""

    start_color: str = Field(
        ..., pattern="^#[0-9A-Fa-f]{6}$", description="Start color in hex format"
    )
    end_color: str = Field(
        ..., pattern="^#[0-9A-Fa-f]{6}$", description="End color in hex format"
    )
    direction: str = Field(
        default="vertical", pattern="^(vertical|horizontal|diagonal)$"
    )


class PatternConfig(BaseModel):
    """Pattern background configuration"""

    pattern_type: str = Field(
        ..., description="Pattern type (stripes, dots, grid, etc.)"
    )
    primary_color: str = Field(
        ..., pattern="^#[0-9A-Fa-f]{6}$", description="Primary color"
    )
    secondary_color: Optional[str] = Field(
        None, pattern="^#[0-9A-Fa-f]{6}$", description="Secondary color"
    )
    scale: float = Field(default=1.0, ge=0.1, le=10.0, description="Pattern scale")


class BackgroundConfig(BaseModel):
    """Background configuration for applying to processed images"""

    background_type: BackgroundType
    color: Optional[str] = Field(
        None, pattern="^#[0-9A-Fa-f]{6}$", description="Solid color in hex format"
    )
    gradient: Optional[GradientConfig] = None
    pattern: Optional[PatternConfig] = None
    image_url: Optional[HttpUrl] = Field(None, description="Background image URL")
    image_key: Optional[str] = Field(None, description="Background image storage key")
    blur_radius: Optional[int] = Field(
        None, ge=0, le=100, description="Blur radius for image backgrounds"
    )

    @model_validator(mode="after")
    def validate_background_config(self):
        """Validate background configuration based on type"""
        bg_type = self.background_type

        if bg_type == BackgroundType.COLOR and not self.color:
            raise ValueError("Color must be provided for COLOR background type")
        elif bg_type == BackgroundType.GRADIENT and not self.gradient:
            raise ValueError(
                "Gradient config must be provided for GRADIENT background type"
            )
        elif bg_type == BackgroundType.PATTERN and not self.pattern:
            raise ValueError(
                "Pattern config must be provided for PATTERN background type"
            )
        elif (
            bg_type == BackgroundType.IMAGE
            and not self.image_url
            and not self.image_key
        ):
            raise ValueError(
                "Either image_url or image_key must be provided for IMAGE background type"
            )

        return self


class BackgroundRemovalRequest(BaseModel):
    """Request to remove background from an image"""

    image_url: Optional[HttpUrl] = Field(None, description="URL of image to process")
    image_key: Optional[str] = Field(None, description="Storage key of uploaded image")
    output_format: str = Field(
        default="png",
        pattern="^(png|webp)$",
        description="Output format (must support transparency)",
    )
    quality: int = Field(default=95, ge=1, le=100, description="Output quality (1-100)")
    webhook_url: Optional[HttpUrl] = Field(
        None, description="Webhook URL for completion notification"
    )
    metadata: Optional[Dict[str, Any]] = Field(None, description="Custom metadata")

    @model_validator(mode="after")
    def validate_input(self):
        if not self.image_key and not self.image_url:
            raise ValueError("Either image_url or image_key must be provided")
        return self


class BackgroundRemovalResponse(BaseModel):
    """Response for background removal request"""

    job_id: str
    status: JobStatus
    created_at: datetime
    estimated_completion: Optional[datetime]
    intermediate_result_url: Optional[HttpUrl] = Field(
        None, description="URL to preview background-removed image"
    )


class BackgroundApplyRequest(BaseModel):
    """Request to apply background to a processed image"""

    job_id: str = Field(..., description="Job ID from background removal step")
    background: BackgroundConfig = Field(
        ..., description="Background configuration to apply"
    )
    output_format: str = Field(
        default="png", pattern="^(png|jpeg|webp)$", description="Output format"
    )
    quality: int = Field(default=95, ge=1, le=100, description="Output quality (1-100)")
    webhook_url: Optional[HttpUrl] = Field(
        None, description="Webhook URL for completion notification"
    )
    metadata: Optional[Dict[str, Any]] = Field(None, description="Custom metadata")


class BackgroundApplyResponse(BaseModel):
    """Response for background apply request"""

    job_id: str
    parent_job_id: str
    status: JobStatus
    created_at: datetime
    estimated_completion: Optional[datetime]
    result_url: Optional[HttpUrl] = Field(
        None, description="URL to download final result"
    )


# User Management Schemas


class AuthProvider(str, Enum):
    """Supported authentication providers"""

    EMAIL = "email"
    GOOGLE = "google"
    APPLE = "apple"
    FACEBOOK = "facebook"


class UserStatus(str, Enum):
    """User account status"""

    ACTIVE = "active"
    SUSPENDED = "suspended"
    DELETED = "deleted"


class UserRole(str, Enum):
    """User roles"""

    USER = "user"
    ADMIN = "admin"


class SubscriptionStatus(str, Enum):
    """Subscription status"""

    ACTIVE = "active"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    PAST_DUE = "past_due"


class PaymentStatus(str, Enum):
    """Payment status"""

    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class TransactionType(str, Enum):
    """Points transaction types"""

    PURCHASE = "purchase"
    SUBSCRIPTION = "subscription"
    USAGE = "usage"
    REFUND = "refund"
    BONUS = "bonus"
    BATCH_RESERVATION = "batch_reservation"
    BATCH_REFUND = "batch_refund"


# Authentication Schemas


class UserRegisterRequest(BaseModel):
    """User registration request"""

    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    full_name: Optional[str] = Field(None, max_length=255)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in v):
            raise ValueError("Password must contain at least one special character")
        return v


class UserLoginRequest(BaseModel):
    """User login request"""

    email: EmailStr
    password: str


class OAuthCallbackRequest(BaseModel):
    """OAuth callback request"""

    code: str
    state: str


class AppleIDAuthRequest(BaseModel):
    """Apple ID authentication request"""

    id_token: str
    authorization_code: Optional[str] = None


class RefreshTokenRequest(BaseModel):
    """Token refresh request"""

    refresh_token: str


class EmailVerificationRequest(BaseModel):
    """Email verification request"""

    token: str


class ResendVerificationRequest(BaseModel):
    """Resend verification email request"""

    email: EmailStr


class VerificationStatusResponse(BaseModel):
    """Email verification status response"""

    email_verified: bool
    email: str


class ForgotPasswordRequest(BaseModel):
    """Forgot password request"""

    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """Password reset request"""

    token: str
    new_password: str = Field(..., min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v):
        # Same validation as registration
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in v):
            raise ValueError("Password must contain at least one special character")
        return v


class AuthTokenResponse(BaseModel):
    """Authentication token response"""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 900  # 15 minutes
    user: "UserResponse"


class OAuthInitiateResponse(BaseModel):
    """OAuth initiation response"""

    redirect_url: HttpUrl
    state: str


# User Management Schemas


class UserBase(BaseModel):
    """Base user fields"""

    email: EmailStr
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None


class UserResponse(UserBase):
    """User response model"""

    id: uuid.UUID
    email_verified: bool
    auth_provider: AuthProvider
    status: UserStatus
    role: UserRole
    points_balance: int
    created_at: datetime
    last_login_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserProfileResponse(UserResponse):
    """Extended user profile response"""

    subscription: Optional["SubscriptionResponse"] = None
    usage_stats: Optional["UserUsageStats"] = None


class UserUpdateRequest(BaseModel):
    """User profile update request"""

    full_name: Optional[str] = Field(None, max_length=255)
    avatar_url: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None


class UserDeleteRequest(BaseModel):
    """User account deletion request"""

    confirmation: str = Field(..., pattern="^DELETE$")


# Points and Subscription Schemas


class PointsTransaction(BaseModel):
    """Points transaction model"""

    id: str
    type: TransactionType
    amount: int
    balance_after: int
    description: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PointsBalanceResponse(BaseModel):
    """Points balance response"""

    balance: int
    transactions: List[PointsTransaction]


class SubscriptionPlan(BaseModel):
    """Subscription plan information"""

    id: str
    name: str
    price: Decimal
    currency: str
    interval: str  # 'month' or 'year'
    monthly_credits: int
    features: List[str]

    class Config:
        # Serialize Decimal as float for JSON
        json_encoders = {Decimal: float}


class SubscriptionResponse(BaseModel):
    """Subscription response"""

    id: uuid.UUID
    plan_id: str
    status: str
    monthly_credits: int
    credits_remaining: int
    current_period_start: datetime
    current_period_end: datetime
    cancelled_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserUsageStats(BaseModel):
    """User usage statistics"""

    total_extractions: int
    points_used: int
    extractions_this_month: int
    points_used_this_month: int
    watermarked_extractions: int
    # Style generation statistics
    total_style_generations: int = 0
    style_generations_this_month: int = 0
    completed_styles: int = 0
    failed_styles: int = 0


# Payment Schemas


class PointsPackage(BaseModel):
    """Points package information"""

    id: str
    name: str
    points: int
    price: Decimal
    currency: str
    discount_percentage: Optional[int] = None

    class Config:
        # Serialize Decimal as float for JSON
        json_encoders = {Decimal: float}


class PaymentProductsResponse(BaseModel):
    """Available payment products"""

    points_packages: List[PointsPackage]
    subscription_plans: List[SubscriptionPlan]


class CheckoutRequest(BaseModel):
    """Checkout request"""

    package_id: Optional[str] = None
    plan_id: Optional[str] = None

    @model_validator(mode="after")
    def validate_checkout(self):
        if not self.package_id and not self.plan_id:
            raise ValueError("Either package_id or plan_id must be provided")
        if self.package_id and self.plan_id:
            raise ValueError("Cannot specify both package_id and plan_id")
        return self


class CheckoutResponse(BaseModel):
    """Checkout response"""

    checkout_url: HttpUrl
    session_id: str


class PaymentResponse(BaseModel):
    """Payment record response"""

    id: str
    type: str
    amount: Decimal
    currency: str
    status: str
    product_type: str
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True
        # Serialize Decimal as float for JSON
        json_encoders = {Decimal: float}


class PaymentHistoryResponse(BaseModel):
    """Payment history response"""

    payments: List[PaymentResponse]
    total_spent: Decimal
    currency: str

    class Config:
        # Serialize Decimal as float for JSON
        json_encoders = {Decimal: float}


# Payment Creation Schemas


class PointsPurchaseRequest(BaseModel):
    """Points purchase request"""

    points_amount: int = Field(..., gt=0, description="Number of points to purchase")
    payment_method: str = Field(default="stripe", description="Payment method")


class SubscriptionCreateRequest(BaseModel):
    """Subscription creation request"""

    plan_id: str = Field(
        ..., description="Subscription plan ID (monthly_40, annual_400)"
    )
    payment_method: str = Field(default="stripe", description="Payment method")


class PaymentIntentResponse(BaseModel):
    """Payment intent response for Stripe integration"""

    payment_intent_id: str
    client_secret: str
    amount: Decimal
    currency: str
    status: str

    class Config:
        # Serialize Decimal as float for JSON
        json_encoders = {Decimal: float}


# API Key Management Schemas


class ApiKeyCreateRequest(BaseModel):
    """API key creation request"""

    name: str = Field(..., min_length=1, max_length=100)
    permissions: List[str] = Field(default=["extract"])


class ApiKeyResponse(BaseModel):
    """API key response (without the actual key)"""

    id: str
    name: str
    created_at: datetime
    last_used_at: Optional[datetime] = None
    rate_limit: int
    is_active: bool
    permissions: List[str]

    class Config:
        from_attributes = True


class ApiKeyCreateResponse(BaseModel):
    """API key creation response (includes the secret key)"""

    api_key: str  # Only returned once
    key_info: ApiKeyResponse


# Watermark Schemas


class WatermarkConfigResponse(BaseModel):
    """Watermark configuration response"""

    id: str
    name: str
    is_default: bool
    text: str
    font_family: str
    font_size_percentage: int
    font_color: str
    opacity: Decimal
    rotation: Decimal

    class Config:
        from_attributes = True
        # Serialize Decimal as float for JSON
        json_encoders = {Decimal: float}


# Enhanced Extraction Schemas with User Context


class AuthenticatedExtractionRequest(ExtractionRequest):
    """Extraction request with user authentication context"""

    accept_watermark: bool = Field(
        default=False, description="Accept watermarked result to save points"
    )


class ExtractionResponseWithAuth(JobResponse):
    """Extraction response with authentication info"""

    is_watermarked: bool
    points_used: int
    points_remaining: Optional[int] = None


# Rate Limiting Schema


class RateLimitInfo(BaseModel):
    """Rate limit information"""

    limit: int
    remaining: int
    reset_at: datetime
    retry_after: Optional[int] = None


class RateLimitError(BaseModel):
    """Rate limit exceeded error"""

    error: str = "Rate limit exceeded"
    error_code: str = "RATE_LIMIT_EXCEEDED"
    limit_info: RateLimitInfo


# Admin Management Schemas


class AdminUserListResponse(BaseModel):
    """Admin user list item"""

    id: str
    email: str
    full_name: Optional[str]
    role: UserRole
    status: UserStatus
    auth_provider: str
    points_balance: int
    created_at: datetime
    last_login_at: Optional[datetime]
    total_extractions: int
    total_points_used: int

    class Config:
        from_attributes = True


class AdminUserDetailsResponse(AdminUserListResponse):
    """Extended user details for admin"""

    subscription: Optional[SubscriptionResponse] = None
    recent_extractions: List[Dict[str, Any]] = []
    recent_transactions: List[Dict[str, Any]] = []
    api_keys_count: int = 0


class AdminUserUpdateRequest(BaseModel):
    """Admin user update request"""

    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None
    points_balance: Optional[int] = Field(None, ge=0)
    full_name: Optional[str] = None


class AdminUserSearchRequest(BaseModel):
    """User search request"""

    query: Optional[str] = Field(None, description="Search by email or name")
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None
    auth_provider: Optional[str] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    page: int = Field(1, ge=1)
    size: int = Field(20, ge=1, le=100)


class AdminSystemStatsResponse(BaseModel):
    """System statistics for admin dashboard"""

    total_users: int
    active_users: int
    admin_users: int
    total_extractions: int
    extractions_today: int
    total_style_generations: int
    style_generations_today: int
    total_points_used: int
    points_used_today: int
    revenue_total: Decimal
    revenue_this_month: Decimal
    active_subscriptions: int
    api_keys_active: int

    # Growth metrics
    users_growth_7d: int
    extractions_growth_7d: int
    style_generations_growth_7d: int
    revenue_growth_7d: Decimal

    class Config:
        # Serialize Decimal as float for JSON
        json_encoders = {Decimal: float}


class AdminDashboardResponse(BaseModel):
    """Complete admin dashboard data"""

    stats: AdminSystemStatsResponse
    recent_users: List[AdminUserListResponse]
    recent_extractions: List[Dict[str, Any]]
    recent_style_jobs: Optional[List[Dict[str, Any]]] = []
    recent_payments: List[PaymentResponse]
    system_health: Dict[str, Any]


class AdminActionLogResponse(BaseModel):
    """Admin action log entry"""

    id: str
    admin_user_id: str
    admin_user_email: str
    action: str
    target_type: str  # 'user', 'system', 'config'
    target_id: Optional[str]
    details: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


class AdminBulkActionRequest(BaseModel):
    """Bulk action request"""

    user_ids: List[str] = Field(..., min_length=1, max_length=100)
    action: str = Field(..., pattern="^(suspend|activate|delete|adjust_points)$")
    parameters: Optional[Dict[str, Any]] = None


class AdminBulkActionResponse(BaseModel):
    """Bulk action response"""

    success_count: int
    failure_count: int
    results: List[Dict[str, Any]]


# Rebuild models to resolve forward references
ExtractionRequest.model_rebuild()
AuthTokenResponse.model_rebuild()
UserProfileResponse.model_rebuild()
