"""Add oauth_states table

Revision ID: 005_add_oauth_states
Revises: 004_fix_password_column
Create Date: 2025-07-30 19:40:00.000000

This migration adds the oauth_states table that was missing.
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "005_add_oauth_states"
down_revision = "004_fix_password_column"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create OAuth state table for security
    op.create_table(
        "oauth_states",
        sa.Column("state", sa.String(length=255), nullable=False),
        sa.Column("provider", sa.String(length=50), nullable=False),
        sa.Column("redirect_uri", sa.Text(), nullable=True),
        sa.Column(
            "oauth_metadata",
            postgresql.JSON(astext_type=sa.Text()),
            server_default=sa.text("'{}'::json"),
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

    # Create index
    op.create_index("idx_oauth_states_expires_at", "oauth_states", ["expires_at"])


def downgrade() -> None:
    # Drop table
    op.drop_table("oauth_states")
