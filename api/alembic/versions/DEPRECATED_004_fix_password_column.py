"""Fix password column naming

Revision ID: 004_fix_password_column
Revises: 003_add_payment_metadata
Create Date: 2025-07-25 19:30:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "004_fix_password_column"
down_revision = "003_add_payment_metadata"
branch_labels = None
depends_on = None


def upgrade():
    # Check if columns exist before making changes
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    columns = [col["name"] for col in inspector.get_columns("users")]

    # If hashed_password exists and password_hash doesn't, rename it
    if "hashed_password" in columns and "password_hash" not in columns:
        op.alter_column("users", "hashed_password", new_column_name="password_hash")

    # If both exist, migrate data and drop the old column
    elif "hashed_password" in columns and "password_hash" in columns:
        # Copy data from hashed_password to password_hash where password_hash is null
        op.execute(
            """
            UPDATE users 
            SET password_hash = hashed_password 
            WHERE password_hash IS NULL AND hashed_password IS NOT NULL
        """
        )

        # Drop the old column
        op.drop_column("users", "hashed_password")

    # Add missing columns if they don't exist
    if "auth_provider_id" not in columns:
        op.add_column(
            "users", sa.Column("auth_provider_id", sa.String(255), nullable=True)
        )

    if "subscription_id" not in columns:
        op.add_column(
            "users",
            sa.Column("subscription_id", postgresql.UUID(as_uuid=True), nullable=True),
        )

    if "settings" not in columns:
        op.add_column(
            "users",
            sa.Column(
                "settings", postgresql.JSONB(), nullable=True, server_default="{}"
            ),
        )

    if "preferences" not in columns:
        op.add_column(
            "users",
            sa.Column(
                "preferences", postgresql.JSONB(), nullable=True, server_default="{}"
            ),
        )

    if "deleted_at" not in columns:
        op.add_column("users", sa.Column("deleted_at", sa.DateTime(), nullable=True))

    # Update constraints
    op.drop_constraint("check_auth_provider", "users", type_="check")
    op.create_check_constraint(
        "check_auth_provider",
        "users",
        "(auth_provider = 'email' AND password_hash IS NOT NULL) OR "
        "(auth_provider IN ('google', 'apple', 'facebook') AND auth_provider_id IS NOT NULL)",
    )

    # Add indexes if they don't exist
    op.create_index(
        "idx_users_auth_provider",
        "users",
        ["auth_provider", "auth_provider_id"],
        if_not_exists=True,
    )
    op.create_index("idx_users_status", "users", ["status"], if_not_exists=True)


def downgrade():
    # Revert column name
    op.alter_column("users", "password_hash", new_column_name="hashed_password")

    # Drop added columns
    op.drop_column("users", "auth_provider_id")
    op.drop_column("users", "subscription_id")
    op.drop_column("users", "settings")
    op.drop_column("users", "preferences")
    op.drop_column("users", "deleted_at")

    # Revert constraint
    op.drop_constraint("check_auth_provider", "users", type_="check")
    op.create_check_constraint(
        "check_auth_provider",
        "users",
        "(auth_provider = 'email' AND hashed_password IS NOT NULL) OR "
        "(auth_provider IN ('google', 'apple', 'facebook') AND oauth_id IS NOT NULL)",
    )

    # Drop indexes
    op.drop_index("idx_users_auth_provider", "users")
    op.drop_index("idx_users_status", "users")
