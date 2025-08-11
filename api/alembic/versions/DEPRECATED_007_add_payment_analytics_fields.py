"""Add payment analytics fields

Revision ID: 007_add_payment_analytics_fields
Revises: 006_add_email_verification_tokens
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "007_add_payment_analytics_fields"
down_revision = "006_email_verification"
branch_labels = None
depends_on = None


def upgrade():
    # Add plan_id column to payments table
    op.add_column("payments", sa.Column("plan_id", sa.String(50), nullable=True))

    # Add subscription_id column to payments table
    op.add_column(
        "payments",
        sa.Column("subscription_id", postgresql.UUID(as_uuid=True), nullable=True),
    )

    # Add foreign key constraint
    op.create_foreign_key(
        "fk_payments_subscription_id",
        "payments",
        "subscriptions",
        ["subscription_id"],
        ["id"],
        ondelete="SET NULL",
    )

    # Add indexes for analytics queries
    op.create_index("idx_payments_created_at", "payments", ["created_at"])
    op.create_index("idx_payments_plan_id", "payments", ["plan_id"])
    op.create_index("idx_payments_subscription_id", "payments", ["subscription_id"])
    op.create_index("idx_subscriptions_created_at", "subscriptions", ["created_at"])
    op.create_index("idx_subscriptions_cancelled_at", "subscriptions", ["cancelled_at"])


def downgrade():
    # Drop indexes
    op.drop_index("idx_subscriptions_cancelled_at", table_name="subscriptions")
    op.drop_index("idx_subscriptions_created_at", table_name="subscriptions")
    op.drop_index("idx_payments_subscription_id", table_name="payments")
    op.drop_index("idx_payments_plan_id", table_name="payments")
    op.drop_index("idx_payments_created_at", table_name="payments")

    # Drop foreign key
    op.drop_constraint("fk_payments_subscription_id", "payments", type_="foreignkey")

    # Drop columns
    op.drop_column("payments", "subscription_id")
    op.drop_column("payments", "plan_id")
