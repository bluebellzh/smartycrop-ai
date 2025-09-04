"""
Database models using SQLAlchemy
"""
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    DateTime,
    JSON,
    Float,
    Integer,
    Boolean,
    ForeignKey,
    Index,
    Enum,
    Numeric,
    Text,
    CheckConstraint,
    UniqueConstraint,
    BigInteger,
    Date,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
import enum

Base = declarative_base()


class JobStatus(enum.Enum):
    """Job status enumeration"""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ProcessingStep(enum.Enum):
    """Processing step for two-phase background replacement"""

    REMOVE = "REMOVE"
    APPLY = "APPLY"
    SINGLE = "SINGLE"  # For backward compatibility


class ExtractionMode(enum.Enum):
    """Extraction mode enumeration"""

    ICON_EXTRACTION = "icon_extraction"
    PORTRAIT_REMOVAL = "portrait_removal"
    OBJECT_SEGMENTATION = "object_segmentation"
    STYLE_TRANSFORMATION = "style_transformation"
    STYLE = "style"  # Simpler alias for style transformation


class AuthProvider(enum.Enum):
    """Authentication provider enumeration"""

    EMAIL = "email"
    GOOGLE = "google"
    FACEBOOK = "facebook"
    APPLE = "apple"


class UserStatus(enum.Enum):
    """User status enumeration"""

    ACTIVE = "active"
    SUSPENDED = "suspended"
    INACTIVE = "inactive"


class PaymentStatus(enum.Enum):
    """Payment status enumeration"""

    PENDING = "pending"
    PROCESSING = "processing"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class SubscriptionStatus(enum.Enum):
    """Subscription status enumeration"""

    ACTIVE = "active"
    CANCELLED = "cancelled"
    PAST_DUE = "past_due"
    UNPAID = "unpaid"
    INCOMPLETE = "incomplete"


class ExtractionJob(Base):
    """Icon extraction job model"""

    __tablename__ = "extraction_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    mode = Column(
        Enum(
            ExtractionMode,
            name="extraction_mode",
            create_constraint=True,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=True,
        default=ExtractionMode.ICON_EXTRACTION,
    )
    status = Column(
        Enum(
            JobStatus,
            name="job_status",
            create_constraint=True,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
        index=True,
    )

    # Additional fields from database
    current_step = Column(
        Enum(ProcessingStep, name="processingstep", create_constraint=False),
        nullable=True,
    )
    step_progress = Column(Integer, default=0)
    processing_options = Column(JSON, default=dict)
    original_filename = Column(String(255))
    original_file_key = Column(String(500))
    processed_file_key = Column(String(500))
    watermarked = Column(Boolean, default=False)
    points_used = Column(Integer, default=0)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    # updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # Not in database yet
    started_at = Column(DateTime)
    completed_at = Column(DateTime)

    # Job configuration
    image_url = Column(String(1000))
    image_key = Column(String(500))
    grid_rows = Column(Integer)
    grid_cols = Column(Integer)
    custom_grid_lines = Column(JSON)
    export_formats = Column(JSON, default=list)
    webhook_url = Column(String(1000))

    # Background replacement fields
    processing_step = Column(
        Enum(ProcessingStep, name="processingstep", create_constraint=True),
        nullable=True,
        default="SINGLE",
    )
    intermediate_result = Column(JSON)  # Stores background-removed image data
    background_config = Column(JSON)  # Stores background configuration
    parent_job_id = Column(
        UUID(as_uuid=True), ForeignKey("extraction_jobs.id")
    )  # For linked jobs

    # Progress tracking
    progress = Column(Float, default=0.0)
    processing_time_ms = Column(Integer)

    # Results
    result_data = Column(JSON)
    error_message = Column(String(1000))

    # Metadata
    user_metadata = Column(JSON)
    api_key_id = Column(UUID(as_uuid=True), ForeignKey("api_keys.id"))
    celery_task_id = Column(String(200))  # Added missing field

    # User management fields
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    is_watermarked = Column(Boolean, default=False)

    # Relationships
    api_key = relationship("ApiKey", back_populates="jobs")
    parent_job = relationship("ExtractionJob", remote_side=[id], backref="child_jobs")
    user = relationship("User", back_populates="extraction_jobs")

    # Indexes
    __table_args__ = (
        Index("idx_job_status_created", "status", "created_at"),
        Index("idx_job_api_key", "api_key_id", "created_at"),
        Index("idx_job_parent", "parent_job_id"),
        Index("idx_extraction_jobs_user_id", "user_id"),
    )


class BatchJob(Base):
    """Batch extraction job model"""

    __tablename__ = "batch_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status = Column(
        Enum(
            JobStatus,
            name="job_status",
            create_constraint=True,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
        index=True,
    )

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime)
    processing_started_at = Column(DateTime)

    total_jobs = Column(Integer, nullable=False)
    completed_jobs = Column(Integer, default=0)
    failed_jobs = Column(Integer, default=0)

    # Points management
    priority = Column(Integer, default=0, nullable=False)
    points_reserved = Column(Integer, default=0, nullable=False)
    points_used = Column(Integer, default=0, nullable=False)
    
    # User and mode
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    mode = Column(String(50), default="icon", nullable=False)
    
    # Performance metrics
    average_processing_time = Column(Float)
    job_metadata = Column(JSON)

    webhook_url = Column(String(1000))
    api_key_id = Column(UUID(as_uuid=True), ForeignKey("api_keys.id"))

    # Relationships
    api_key = relationship("ApiKey")
    user = relationship("User", back_populates="batch_jobs")
    jobs = relationship("ExtractionJob", secondary="batch_job_items")
    items = relationship("BatchJobItem", back_populates="batch", cascade="all, delete-orphan")


class BatchJobItem(Base):
    """Association table for batch jobs"""

    __tablename__ = "batch_job_items"

    batch_id = Column(UUID(as_uuid=True), ForeignKey("batch_jobs.id"), primary_key=True)
    job_id = Column(
        UUID(as_uuid=True), ForeignKey("extraction_jobs.id"), primary_key=True
    )
    sequence = Column(Integer, nullable=False)
    
    # Processing details
    status = Column(String(50), default="pending", nullable=False)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    processing_time = Column(Float)
    error_message = Column(Text)
    
    # URLs for results
    original_url = Column(String(1000))
    result_url = Column(String(1000))
    
    # Relationships
    batch = relationship("BatchJob", back_populates="items")
    job = relationship("ExtractionJob")


class ApiKey(Base):
    """API key model"""

    __tablename__ = "api_keys"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    key_hash = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_used_at = Column(DateTime)
    expires_at = Column(DateTime)

    is_active = Column(Boolean, default=True, nullable=False)
    rate_limit = Column(Integer, default=100)  # requests per minute

    # Usage tracking
    total_requests = Column(Integer, default=0)
    total_extractions = Column(Integer, default=0)
    total_icons = Column(Integer, default=0)

    # Relationships
    jobs = relationship("ExtractionJob", back_populates="api_key")
    users = relationship("User", secondary="user_api_keys", back_populates="api_keys")


class WebhookDelivery(Base):
    """Webhook delivery tracking"""

    __tablename__ = "webhook_deliveries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id = Column(UUID(as_uuid=True), ForeignKey("extraction_jobs.id"))

    url = Column(String(1000), nullable=False)
    payload = Column(JSON, nullable=False)

    attempt = Column(Integer, default=1)
    status_code = Column(Integer)
    response_body = Column(String(1000))

    created_at = Column(DateTime, default=datetime.utcnow)
    delivered_at = Column(DateTime)

    success = Column(Boolean, default=False)

    __table_args__ = (Index("idx_webhook_job", "job_id", "created_at"),)


# User Management Models


class User(Base):
    """User model with OAuth support"""

    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    email_verified = Column(Boolean, default=False, nullable=False)
    password_hash = Column(String(255), nullable=True)  # NULL for OAuth users
    full_name = Column(String(255), nullable=True)
    avatar_url = Column(Text, nullable=True)
    auth_provider = Column(
        Enum(
            AuthProvider,
            name="auth_provider",
            create_constraint=True,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
        default=AuthProvider.EMAIL,
    )
    auth_provider_id = Column(String(255), nullable=True)  # OAuth provider user ID

    # User status
    status = Column(
        Enum(
            UserStatus,
            name="user_status",
            create_constraint=True,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        default=UserStatus.ACTIVE,
        nullable=False,
    )
    role = Column(String(20), default="user", nullable=False)  # user, admin

    # Points and subscription
    points_balance = Column(Integer, default=3, nullable=False)
    subscription_id = Column(
        UUID(as_uuid=True), ForeignKey("subscriptions.id"), nullable=True
    )

    # Stripe
    stripe_customer_id = Column(String(255), nullable=True, index=True)

    # Settings
    settings = Column(JSON, default=dict)
    preferences = Column(JSON, default=dict)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    last_login_at = Column(DateTime, nullable=True)
    deleted_at = Column(DateTime, nullable=True)

    # Relationships
    points_transactions = relationship("PointsTransaction", back_populates="user")
    payments = relationship("Payment", back_populates="user")
    api_keys = relationship("ApiKey", secondary="user_api_keys", back_populates="users")
    extraction_jobs = relationship("ExtractionJob", back_populates="user")
    batch_jobs = relationship("BatchJob", back_populates="user")
    style_jobs = relationship("StyleJob", back_populates="user")

    __table_args__ = (
        Index("idx_users_email", "email"),
        Index("idx_users_auth_provider", "auth_provider", "auth_provider_id"),
        Index("idx_users_status", "status"),
        CheckConstraint(
            "(auth_provider = 'email' AND password_hash IS NOT NULL) OR "
            "(auth_provider IN ('google', 'apple', 'facebook') AND auth_provider_id IS NOT NULL)",
            name="check_auth_provider",
        ),
    )


class Subscription(Base):
    """User subscription model"""

    __tablename__ = "subscriptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    # Subscription details
    plan_id = Column(String(50), nullable=False)  # 'monthly_40', 'annual_400'
    status = Column(
        Enum(
            SubscriptionStatus,
            name="subscription_status",
            create_constraint=True,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
        default=SubscriptionStatus.ACTIVE,
    )

    # Billing
    stripe_subscription_id = Column(String(255), unique=True, nullable=True)
    stripe_customer_id = Column(String(255), nullable=True)

    # Points/Credits
    monthly_credits = Column(Integer, nullable=False, default=0)
    credits_remaining = Column(Integer, nullable=False, default=0)

    # Dates
    current_period_start = Column(DateTime, nullable=False)
    current_period_end = Column(DateTime, nullable=False)
    cancelled_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relationships
    user = relationship("User", backref="subscription", foreign_keys=[user_id])

    __table_args__ = (
        Index("idx_subscriptions_user_id", "user_id"),
        Index("idx_subscriptions_status", "status"),
        Index("idx_subscriptions_created_at", "created_at"),
        Index("idx_subscriptions_cancelled_at", "cancelled_at"),
    )


class PointsTransaction(Base):
    """Points transaction history"""

    __tablename__ = "points_transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    # Transaction details
    type = Column(
        String(20), nullable=False
    )  # 'purchase', 'subscription', 'usage', 'refund', 'bonus'
    amount = Column(Integer, nullable=False)  # positive for credit, negative for debit
    balance_before = Column(Integer, nullable=True)
    balance_after = Column(Integer, nullable=False)

    # Reference
    reference_type = Column(
        String(50), nullable=True
    )  # 'payment', 'extraction', 'subscription_renewal'
    reference_id = Column(UUID(as_uuid=True), nullable=True)

    # Payment details (for purchases)
    payment_amount = Column(Numeric(10, 2), nullable=True)
    currency = Column(String(3), default="USD", nullable=True)
    stripe_payment_intent_id = Column(String(255), nullable=True)

    description = Column(Text, nullable=True)
    transaction_metadata = Column(JSON, default=dict)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="points_transactions")

    __table_args__ = (Index("idx_points_transactions_user_id", "user_id"),)


class Payment(Base):
    """Payment records"""

    __tablename__ = "payments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    # Payment details
    type = Column(String(20), nullable=False)  # 'points', 'subscription'
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="USD", nullable=True)
    status = Column(
        Enum(
            PaymentStatus,
            name="payment_status",
            create_constraint=True,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
        default=PaymentStatus.PENDING,
    )

    # Stripe
    stripe_payment_intent_id = Column(String(255), unique=True, nullable=True)
    stripe_payment_method_id = Column(String(255), nullable=True)
    stripe_event_id = Column(String(255), nullable=True, unique=True)

    # What was purchased
    product_type = Column(
        String(50), nullable=True
    )  # 'points_10', 'subscription_monthly'
    product_details = Column(
        JSON, default=dict, nullable=True
    )  # Changed from product_quantity
    plan_id = Column(String(50), nullable=True)  # For subscription payments
    subscription_id = Column(
        UUID(as_uuid=True),
        ForeignKey("subscriptions.id", ondelete="SET NULL"),
        nullable=True,
    )

    # Security fields
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(255), nullable=True)
    risk_score = Column(Float, nullable=True)

    # Metadata
    payment_metadata = Column(JSON, default=dict)
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="payments")

    __table_args__ = (
        Index("idx_payments_user_id", "user_id"),
        Index("idx_payments_status", "status"),
        Index("idx_payments_created_at", "created_at"),
        Index("idx_payments_plan_id", "plan_id"),
        Index("idx_payments_subscription_id", "subscription_id"),
    )


class UserApiKey(Base):
    """Many-to-many relationship between users and API keys"""

    __tablename__ = "user_api_keys"

    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    api_key_id = Column(
        UUID(as_uuid=True),
        ForeignKey("api_keys.id", ondelete="CASCADE"),
        primary_key=True,
    )

    # Permissions
    is_primary = Column(Boolean, default=False)
    permissions = Column(JSON, default=["extract"])

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class OAuthState(Base):
    """OAuth state for CSRF protection"""

    __tablename__ = "oauth_states"

    state = Column(String(255), primary_key=True)
    provider = Column(String(50), nullable=False)
    redirect_uri = Column(Text, nullable=True)
    oauth_metadata = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=False)

    __table_args__ = (Index("idx_oauth_states_expires_at", "expires_at"),)


class PaymentSecurityEvent(Base):
    """Payment security events for fraud tracking"""

    __tablename__ = "payment_security_events"

    id = Column(Integer, primary_key=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    event_type = Column(
        String(50), nullable=False
    )  # 'velocity_limit', 'price_manipulation', 'suspicious_pattern'
    severity = Column(String(20), nullable=False)  # 'low', 'medium', 'high', 'critical'
    details = Column(JSON, nullable=False)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(UUID(as_uuid=True), nullable=True)
    resolution_notes = Column(Text, nullable=True)

    # Relationships
    user = relationship("User", backref="security_events")

    __table_args__ = (
        Index("idx_payment_security_events_user_id", "user_id"),
        Index("idx_payment_security_events_event_type", "event_type"),
        Index("idx_payment_security_events_created_at", "created_at"),
    )


class WatermarkConfig(Base):
    """Simplified watermark configuration"""

    __tablename__ = "watermark_configs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    is_default = Column(Boolean, default=False)

    # Simple text watermark settings
    text = Column(String(255), default="IconExtractor", nullable=False)
    font_family = Column(String(100), default="Arial")
    font_size_percentage = Column(Integer, default=10)  # % of image dimension
    font_color = Column(String(7), default="#CCCCCC")
    opacity = Column(Numeric(3, 2), default=0.3)
    rotation = Column(Numeric(5, 2), default=-45)  # degrees

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class EmailLog(Base):
    """Email sending logs for monitoring"""

    __tablename__ = "email_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    to_email = Column(String(255), nullable=False)
    subject = Column(String(255), nullable=False)
    message_id = Column(String(255), nullable=True)
    status = Column(String(20), nullable=False)  # sent, failed
    error_message = Column(Text, nullable=True)
    sent_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        Index("idx_email_logs_sent_at", "sent_at"),
        Index("idx_email_logs_status", "status"),
        Index("idx_email_logs_to_email", "to_email"),
    )


class EmailVerificationToken(Base):
    """Email verification tokens for user registration"""

    __tablename__ = "email_verification_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    token = Column(String(255), unique=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", backref="verification_tokens")

    __table_args__ = (
        Index("idx_email_verification_token", "token"),
        Index("idx_email_verification_expires", "expires_at"),
        Index("idx_email_verification_user_id", "user_id"),
    )


class PasswordResetToken(Base):
    """Password reset tokens for password recovery"""

    __tablename__ = "password_reset_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    token = Column(String(255), unique=True, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", backref="password_reset_tokens")

    __table_args__ = (
        Index("idx_password_reset_token", "token"),
        Index("idx_password_reset_expires", "expires_at"),
        Index("idx_password_reset_user_id", "user_id"),
    )


# Style Gallery Models


class Style(Base):
    """Style definitions table"""

    __tablename__ = "styles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    gradient = Column(String(100))
    icon = Column(String(50))
    is_active = Column(Boolean, default=True)
    display_order = Column(Integer, default=0)

    # Pricing
    generation_cost = Column(Integer, default=2)
    hd_download_cost = Column(Integer, default=2)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    templates = relationship(
        "StyleTemplate", back_populates="style", cascade="all, delete-orphan"
    )
    jobs = relationship("StyleJob", back_populates="style")


class StyleTemplate(Base):
    """Style templates table"""

    __tablename__ = "style_templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    style_id = Column(UUID(as_uuid=True), ForeignKey("styles.id"), nullable=False)
    code = Column(String(50), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)

    # Template preview image paths (local storage)
    preview_image_path = Column(String(500))
    thumbnail_image_path = Column(String(500))
    preview_image_url = Column(String(1000))
    thumbnail_image_url = Column(String(1000))

    # Default parameters for this template
    default_model = Column(String(100))
    default_prompt = Column(Text)
    negative_prompt = Column(Text)  # For negative prompts (e.g., for real estate enhancements)
    default_parameters = Column(JSON)

    is_active = Column(Boolean, default=True)
    display_order = Column(Integer, default=0)
    usage_count = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    style = relationship("Style", back_populates="templates")

    # Unique constraint
    __table_args__ = (
        UniqueConstraint("style_id", "code", name="uq_style_template_code"),
        Index("idx_style_template_active", "style_id", "is_active"),
    )


class AIModel(Base):
    """AI models configuration table"""

    __tablename__ = "ai_models"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(50), unique=True, nullable=False)
    model_id = Column(String(100), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    provider = Column(String(50))

    # Model capabilities
    task_type = Column(String(50), default="imageInference")
    supports_styles = Column(JSON)
    supports_negative_prompt = Column(Boolean, default=False)  # Only Google's Gemini supports this

    # Default parameters
    default_parameters = Column(JSON)
    parameter_schema = Column(JSON)

    # Cost and limits
    cost_per_generation = Column(Float, default=0.0)
    max_resolution = Column(Integer, default=2048)

    is_active = Column(Boolean, default=True)
    is_premium = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class StyleJob(Base):
    """Style generation jobs table"""

    __tablename__ = "style_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # User and status
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    status = Column(
        Enum(
            JobStatus,
            name="job_status",
            create_constraint=True,
            values_callable=lambda obj: [e.value for e in obj],
        ),
        nullable=False,
        default=JobStatus.PENDING,
        index=True,
    )

    # Style configuration
    style_id = Column(UUID(as_uuid=True), ForeignKey("styles.id"), nullable=False)
    template_id = Column(UUID(as_uuid=True), ForeignKey("style_templates.id"))
    model_id = Column(UUID(as_uuid=True), ForeignKey("ai_models.id"))

    # Generation parameters
    custom_prompt = Column(Text)
    final_prompt = Column(Text)
    model_parameters = Column(JSON)

    # Files
    original_filename = Column(String(255))
    original_file_key = Column(String(500))
    processed_file_key = Column(String(500))
    preview_file_key = Column(String(500))

    # Processing details
    celery_task_id = Column(String(200))
    processing_time_ms = Column(Integer)
    api_response = Column(JSON)
    api_cost = Column(Float)

    # Points and billing
    points_charged = Column(Integer, default=2)
    hd_downloaded = Column(Boolean, default=False)
    hd_download_points = Column(Integer, default=0)

    # Background removal fields
    remove_background = Column(Boolean, default=True, nullable=False)
    background_removed_url = Column(Text)
    processing_steps = Column(JSON, default=list)
    current_step = Column(String(100))
    step_progress = Column(Float, default=0)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)

    # Error handling
    error_message = Column(Text)
    retry_count = Column(Integer, default=0)

    # Relationships
    user = relationship("User", back_populates="style_jobs")
    style = relationship("Style", back_populates="jobs")
    template = relationship("StyleTemplate")
    model = relationship("AIModel")

    # Indexes
    __table_args__ = (
        Index("idx_style_job_user_status", "user_id", "status"),
        Index("idx_style_job_created", "created_at"),
    )


class StyleAnalytics(Base):
    """Analytics for style usage"""

    __tablename__ = "style_analytics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Dimensions
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    style_id = Column(UUID(as_uuid=True), ForeignKey("styles.id"), nullable=False)
    template_id = Column(UUID(as_uuid=True), ForeignKey("style_templates.id"))
    model_id = Column(UUID(as_uuid=True), ForeignKey("ai_models.id"))

    # Metrics
    generation_count = Column(Integer, default=0)
    hd_download_count = Column(Integer, default=0)
    total_points_spent = Column(Integer, default=0)
    total_processing_time_ms = Column(BigInteger, default=0)

    # Time dimensions
    date = Column(Date, nullable=False)
    hour = Column(Integer)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Unique constraint for aggregation
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "style_id",
            "template_id",
            "model_id",
            "date",
            "hour",
            name="uq_style_analytics_dimensions",
        ),
        Index("idx_style_analytics_date", "date"),
        Index("idx_style_analytics_user", "user_id", "date"),
    )


class BatchAnalytics(Base):
    """Analytics tracking for batch processing"""
    
    __tablename__ = "batch_analytics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    batch_id = Column(UUID(as_uuid=True), ForeignKey("batch_jobs.id"), nullable=False)
    
    # Metrics
    total_images = Column(Integer, nullable=False)
    successful_images = Column(Integer, default=0)
    failed_images = Column(Integer, default=0)
    total_processing_time = Column(Float)
    average_processing_time = Column(Float)
    points_spent = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime)
    
    # Relationships
    user = relationship("User")
    batch = relationship("BatchJob")
    
    __table_args__ = (
        Index("idx_batch_analytics_user_id", "user_id"),
        Index("idx_batch_analytics_created_at", "created_at"),
    )


class QueueMetrics(Base):
    """Real-time queue metrics for monitoring"""
    
    __tablename__ = "queue_metrics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Queue depth metrics
    queue_depth = Column(Integer, nullable=False)
    active_workers = Column(Integer, nullable=False)
    pending_batches = Column(Integer, nullable=False)
    processing_batches = Column(Integer, nullable=False)
    
    # Performance metrics
    average_wait_time = Column(Float)
    throughput_per_minute = Column(Float)
    
    # Additional metrics
    failed_jobs_last_hour = Column(Integer, default=0)
    success_rate = Column(Float)
    
    __table_args__ = (
        Index("idx_queue_metrics_timestamp", "timestamp"),
    )
