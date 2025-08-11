"""Add email verification tokens table

Revision ID: 006_add_email_verification_tokens
Revises: 005_add_oauth_states
Create Date: 2024-01-31

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "006_email_verification"
down_revision = "005_add_oauth_states"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create email_verification_tokens table
    op.create_table(
        "email_verification_tokens",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("token", sa.String(255), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("used_at", sa.DateTime(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token"),
    )

    # Create indexes
    op.create_index(
        "idx_email_verification_token", "email_verification_tokens", ["token"]
    )
    op.create_index(
        "idx_email_verification_expires", "email_verification_tokens", ["expires_at"]
    )
    op.create_index(
        "idx_email_verification_user_id", "email_verification_tokens", ["user_id"]
    )


def downgrade() -> None:
    # Drop indexes
    op.drop_index(
        "idx_email_verification_user_id", table_name="email_verification_tokens"
    )
    op.drop_index(
        "idx_email_verification_expires", table_name="email_verification_tokens"
    )
    op.drop_index(
        "idx_email_verification_token", table_name="email_verification_tokens"
    )

    # Drop table
    op.drop_table("email_verification_tokens")
