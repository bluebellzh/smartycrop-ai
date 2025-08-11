"""Add user management tables

Revision ID: 002_user_management
Revises: 001_complete_schema
Create Date: 2025-01-27 10:00:00.000000

This migration adds comprehensive user management tables including:
- Users with OAuth support
- Points transactions
- Subscriptions
- Payments
- User API key relationships
- OAuth state management
- Simplified watermark configurations
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "002_user_management"
down_revision = "001_complete_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        "users",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column(
            "email_verified",
            sa.Boolean(),
            server_default=sa.text("FALSE"),
            nullable=False,
        ),
        sa.Column(
            "password_hash", sa.String(length=255), nullable=True
        ),  # NULL for OAuth users
        sa.Column("full_name", sa.String(length=255), nullable=True),
        sa.Column("avatar_url", sa.Text(), nullable=True),
        sa.Column(
            "auth_provider", sa.String(length=50), nullable=False
        ),  # 'email', 'google', 'apple', 'facebook'
        sa.Column(
            "auth_provider_id", sa.String(length=255), nullable=True
        ),  # OAuth provider user ID
        # User status
        sa.Column(
            "status",
            sa.String(length=20),
            server_default=sa.text("'active'"),
            nullable=False,
        ),  # active, suspended, deleted
        sa.Column(
            "role",
            sa.String(length=20),
            server_default=sa.text("'user'"),
            nullable=False,
        ),  # user, admin
        # Points and subscription
        sa.Column(
            "points_balance", sa.Integer(), server_default=sa.text("3"), nullable=False
        ),
        sa.Column("subscription_id", postgresql.UUID(as_uuid=True), nullable=True),
        # Settings
        sa.Column(
            "settings",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=True,
        ),
        sa.Column(
            "preferences",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=True,
        ),
        # Timestamps
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("last_login_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
        sa.CheckConstraint(
            "(auth_provider = 'email' AND password_hash IS NOT NULL) OR (auth_provider IN ('google', 'apple', 'facebook') AND auth_provider_id IS NOT NULL)",
            name="check_auth_provider",
        ),
    )

    # Create subscriptions table
    op.create_table(
        "subscriptions",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        # Subscription details
        sa.Column(
            "plan_id", sa.String(length=50), nullable=False
        ),  # 'monthly_40', 'annual_400'
        sa.Column(
            "status", sa.String(length=20), nullable=False
        ),  # 'active', 'cancelled', 'expired', 'past_due'
        # Billing
        sa.Column("stripe_subscription_id", sa.String(length=255), nullable=True),
        sa.Column("stripe_customer_id", sa.String(length=255), nullable=True),
        # Points
        sa.Column("points_per_period", sa.Integer(), nullable=False),
        sa.Column("points_remaining", sa.Integer(), nullable=False),
        # Dates
        sa.Column("current_period_start", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("current_period_end", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("cancelled_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("stripe_subscription_id"),
    )

    # Create points transactions table
    op.create_table(
        "points_transactions",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        # Transaction details
        sa.Column(
            "type", sa.String(length=20), nullable=False
        ),  # 'purchase', 'subscription', 'usage', 'refund', 'bonus'
        sa.Column(
            "amount", sa.Integer(), nullable=False
        ),  # positive for credit, negative for debit
        sa.Column("balance_after", sa.Integer(), nullable=False),
        # Reference
        sa.Column(
            "reference_type", sa.String(length=50), nullable=True
        ),  # 'payment', 'extraction', 'subscription_renewal'
        sa.Column("reference_id", postgresql.UUID(as_uuid=True), nullable=True),
        # Payment details (for purchases)
        sa.Column("payment_amount", sa.Numeric(10, 2), nullable=True),
        sa.Column(
            "currency",
            sa.String(length=3),
            server_default=sa.text("'USD'"),
            nullable=True,
        ),
        sa.Column("stripe_payment_intent_id", sa.String(length=255), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "transaction_metadata",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create payments table
    op.create_table(
        "payments",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        # Payment details
        sa.Column(
            "type", sa.String(length=20), nullable=False
        ),  # 'points', 'subscription'
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column(
            "currency",
            sa.String(length=3),
            server_default=sa.text("'USD'"),
            nullable=True,
        ),
        sa.Column(
            "status", sa.String(length=20), nullable=False
        ),  # 'pending', 'completed', 'failed', 'refunded'
        # Stripe
        sa.Column("stripe_payment_intent_id", sa.String(length=255), nullable=True),
        sa.Column("stripe_payment_method_id", sa.String(length=255), nullable=True),
        # What was purchased
        sa.Column(
            "product_type", sa.String(length=50), nullable=False
        ),  # 'points_10', 'subscription_monthly'
        sa.Column(
            "product_quantity", sa.Integer(), server_default=sa.text("1"), nullable=True
        ),
        # Metadata
        sa.Column(
            "transaction_metadata",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=True,
        ),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("completed_at", sa.TIMESTAMP(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("stripe_payment_intent_id"),
    )

    # Create user API keys relationship table
    op.create_table(
        "user_api_keys",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("api_key_id", postgresql.UUID(as_uuid=True), nullable=False),
        # Permissions
        sa.Column(
            "is_primary", sa.Boolean(), server_default=sa.text("FALSE"), nullable=True
        ),
        sa.Column(
            "permissions",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[\"extract\"]'::jsonb"),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["api_key_id"], ["api_keys.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "api_key_id"),
    )

    # Create OAuth state table for security
    op.create_table(
        "oauth_states",
        sa.Column("state", sa.String(length=255), nullable=False),
        sa.Column("provider", sa.String(length=50), nullable=False),
        sa.Column("redirect_uri", sa.Text(), nullable=True),
        sa.Column(
            "transaction_metadata",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'{}'::jsonb"),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("expires_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("state"),
    )

    # Create simplified watermark configurations table
    op.create_table(
        "watermark_configs",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column(
            "is_default", sa.Boolean(), server_default=sa.text("FALSE"), nullable=True
        ),
        # Simple text watermark settings
        sa.Column(
            "text",
            sa.String(length=255),
            server_default=sa.text("'IconExtractor'"),
            nullable=False,
        ),
        sa.Column(
            "font_family",
            sa.String(length=100),
            server_default=sa.text("'Arial'"),
            nullable=True,
        ),
        sa.Column(
            "font_size_percentage",
            sa.Integer(),
            server_default=sa.text("10"),
            nullable=True,
        ),  # % of image dimension
        sa.Column(
            "font_color",
            sa.String(length=7),
            server_default=sa.text("'#CCCCCC'"),
            nullable=True,
        ),
        sa.Column(
            "opacity", sa.Numeric(3, 2), server_default=sa.text("0.3"), nullable=True
        ),
        sa.Column(
            "rotation", sa.Numeric(5, 2), server_default=sa.text("-45"), nullable=True
        ),  # degrees
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    # Add user_id column to extraction_jobs
    op.add_column(
        "extraction_jobs",
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "extraction_jobs",
        sa.Column(
            "is_watermarked",
            sa.Boolean(),
            server_default=sa.text("FALSE"),
            nullable=True,
        ),
    )

    # Add foreign key constraint
    op.create_foreign_key(
        "fk_extraction_jobs_user_id", "extraction_jobs", "users", ["user_id"], ["id"]
    )

    # Add foreign key constraint to users.subscription_id
    op.create_foreign_key(
        "fk_users_subscription_id",
        "users",
        "subscriptions",
        ["subscription_id"],
        ["id"],
    )

    # Create indexes
    op.create_index("idx_users_email", "users", ["email"])
    op.create_index(
        "idx_users_auth_provider", "users", ["auth_provider", "auth_provider_id"]
    )
    op.create_index("idx_users_status", "users", ["status"])
    op.create_index("idx_subscriptions_user_id", "subscriptions", ["user_id"])
    op.create_index("idx_subscriptions_status", "subscriptions", ["status"])
    op.create_index(
        "idx_points_transactions_user_id", "points_transactions", ["user_id"]
    )
    op.create_index("idx_payments_user_id", "payments", ["user_id"])
    op.create_index("idx_payments_status", "payments", ["status"])
    op.create_index("idx_oauth_states_expires_at", "oauth_states", ["expires_at"])
    op.create_index("idx_extraction_jobs_user_id", "extraction_jobs", ["user_id"])

    # Create trigger for users updated_at
    op.execute(
        """
        CREATE TRIGGER update_users_updated_at 
        BEFORE UPDATE ON users 
        FOR EACH ROW 
        EXECUTE FUNCTION update_updated_at_column()
    """
    )

    # Create trigger for subscriptions updated_at
    op.execute(
        """
        CREATE TRIGGER update_subscriptions_updated_at 
        BEFORE UPDATE ON subscriptions 
        FOR EACH ROW 
        EXECUTE FUNCTION update_updated_at_column()
    """
    )

    # Create trigger for watermark_configs updated_at
    op.execute(
        """
        CREATE TRIGGER update_watermark_configs_updated_at 
        BEFORE UPDATE ON watermark_configs 
        FOR EACH ROW 
        EXECUTE FUNCTION update_updated_at_column()
    """
    )

    # Insert default watermark configuration
    op.execute(
        """
        INSERT INTO watermark_configs (name, is_default, text, font_family, font_size_percentage, font_color, opacity, rotation)
        VALUES ('Default', TRUE, 'IconExtractor', 'Arial', 10, '#CCCCCC', 0.3, -45)
    """
    )


def downgrade() -> None:
    # Drop triggers
    op.execute(
        "DROP TRIGGER IF EXISTS update_watermark_configs_updated_at ON watermark_configs"
    )
    op.execute(
        "DROP TRIGGER IF EXISTS update_subscriptions_updated_at ON subscriptions"
    )
    op.execute("DROP TRIGGER IF EXISTS update_users_updated_at ON users")

    # Drop foreign key constraints
    op.drop_constraint("fk_users_subscription_id", "users", type_="foreignkey")
    op.drop_constraint(
        "fk_extraction_jobs_user_id", "extraction_jobs", type_="foreignkey"
    )

    # Drop columns from extraction_jobs
    op.drop_column("extraction_jobs", "is_watermarked")
    op.drop_column("extraction_jobs", "user_id")

    # Drop tables in reverse order
    op.drop_table("watermark_configs")
    op.drop_table("oauth_states")
    op.drop_table("user_api_keys")
    op.drop_table("payments")
    op.drop_table("points_transactions")
    op.drop_table("subscriptions")
    op.drop_table("users")
