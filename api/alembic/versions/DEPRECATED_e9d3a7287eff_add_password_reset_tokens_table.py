"""add password reset tokens table

Revision ID: e9d3a7287eff
Revises: 4e42cd91e4ec
Create Date: 2025-08-03 11:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "e9d3a7287eff"
down_revision = "4e42cd91e4ec"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create password_reset_tokens table
    op.create_table(
        "password_reset_tokens",
        sa.Column(
            "id", postgresql.UUID(as_uuid=True), nullable=False, primary_key=True
        ),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("token", sa.String(255), nullable=False, unique=True),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("used_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create indexes for better performance
    op.create_index("idx_password_reset_token", "password_reset_tokens", ["token"])
    op.create_index(
        "idx_password_reset_expires", "password_reset_tokens", ["expires_at"]
    )
    op.create_index("idx_password_reset_user_id", "password_reset_tokens", ["user_id"])


def downgrade() -> None:
    # Drop indexes
    op.drop_index("idx_password_reset_user_id", table_name="password_reset_tokens")
    op.drop_index("idx_password_reset_expires", table_name="password_reset_tokens")
    op.drop_index("idx_password_reset_token", table_name="password_reset_tokens")

    # Drop table
    op.drop_table("password_reset_tokens")
