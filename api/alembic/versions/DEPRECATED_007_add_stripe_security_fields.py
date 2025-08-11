"""Add Stripe security fields

Revision ID: 007_add_stripe_security_fields
Revises: 006_add_email_verification_tokens
Create Date: 2025-01-31 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "007_add_stripe_security_fields"
down_revision = "006_email_verification"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add security fields to payments table
    op.add_column(
        "payments", sa.Column("stripe_event_id", sa.String(255), nullable=True)
    )
    op.add_column("payments", sa.Column("ip_address", sa.String(45), nullable=True))
    op.add_column("payments", sa.Column("user_agent", sa.String(255), nullable=True))
    op.add_column("payments", sa.Column("risk_score", sa.Float, nullable=True))

    # Add metadata column if it doesn't exist
    # Note: This might already exist from migration 003
    try:
        op.add_column(
            "payments",
            sa.Column(
                "metadata",
                postgresql.JSON(astext_type=sa.Text()),
                server_default="{}",
                nullable=True,
            ),
        )
    except Exception:
        # Column might already exist
        pass

    # Add index for webhook deduplication
    op.create_index(
        "idx_payments_stripe_event_id",
        "payments",
        ["stripe_event_id"],
        unique=True,
        postgresql_where=sa.text("stripe_event_id IS NOT NULL"),
    )

    # Add Stripe customer ID to users table
    op.add_column(
        "users", sa.Column("stripe_customer_id", sa.String(255), nullable=True)
    )
    op.create_index("idx_users_stripe_customer_id", "users", ["stripe_customer_id"])

    # Create payment security events table for fraud tracking
    op.create_table(
        "payment_security_events",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column(
            "user_id", sa.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=False
        ),
        sa.Column("event_type", sa.String(50), nullable=False),
        sa.Column("severity", sa.String(20), nullable=False),
        sa.Column("details", postgresql.JSON(astext_type=sa.Text()), nullable=False),
        sa.Column("ip_address", sa.String(45), nullable=True),
        sa.Column("user_agent", sa.String(255), nullable=True),
        sa.Column(
            "created_at", sa.DateTime, nullable=False, server_default=sa.func.now()
        ),
        sa.Column("resolved", sa.Boolean, server_default="false"),
        sa.Column("resolved_at", sa.DateTime, nullable=True),
        sa.Column("resolved_by", sa.UUID(as_uuid=True), nullable=True),
        sa.Column("resolution_notes", sa.Text, nullable=True),
    )

    op.create_index(
        "idx_payment_security_events_user_id", "payment_security_events", ["user_id"]
    )
    op.create_index(
        "idx_payment_security_events_event_type",
        "payment_security_events",
        ["event_type"],
    )
    op.create_index(
        "idx_payment_security_events_created_at",
        "payment_security_events",
        ["created_at"],
    )

    # Add balance tracking to points_transactions for integrity
    op.add_column(
        "points_transactions", sa.Column("balance_before", sa.Integer, nullable=True)
    )

    # Add metadata to points_transactions if not exists
    op.add_column(
        "points_transactions",
        sa.Column(
            "metadata",
            postgresql.JSON(astext_type=sa.Text()),
            server_default="{}",
            nullable=True,
        ),
    )


def downgrade() -> None:
    # Drop payment security events table
    op.drop_table("payment_security_events")

    # Remove indexes
    op.drop_index("idx_payments_stripe_event_id")
    op.drop_index("idx_users_stripe_customer_id")

    # Remove columns from payments
    op.drop_column("payments", "stripe_event_id")
    op.drop_column("payments", "ip_address")
    op.drop_column("payments", "user_agent")
    op.drop_column("payments", "risk_score")

    # Remove columns from users
    op.drop_column("users", "stripe_customer_id")

    # Remove columns from points_transactions
    op.drop_column("points_transactions", "balance_before")
    op.drop_column("points_transactions", "metadata")
