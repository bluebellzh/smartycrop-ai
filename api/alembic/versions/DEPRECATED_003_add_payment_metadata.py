"""Add payment_metadata column to payments table

Revision ID: 003_add_payment_metadata
Revises: 002_user_management
Create Date: 2025-01-27 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "003_add_payment_metadata"
down_revision = "002_user_management"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add payment_metadata column to payments table
    op.add_column(
        "payments",
        sa.Column(
            "payment_metadata",
            postgresql.JSON(astext_type=sa.Text()),
            server_default="{}",
            nullable=True,
        ),
    )


def downgrade() -> None:
    # Remove payment_metadata column from payments table
    op.drop_column("payments", "payment_metadata")
