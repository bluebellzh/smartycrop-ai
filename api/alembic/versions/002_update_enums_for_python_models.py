"""Update enum values to match Python models

Revision ID: 002_update_enums_for_python_models
Revises: 001_complete_database_schema
Create Date: 2025-08-06 00:00:00.000000

Updates database enum values to match Python model definitions:
- payment_status: removes 'processing', 'succeeded', 'cancelled' 
- subscription_status: removes 'unpaid', 'trialing', adds 'expired'
- user_status: removes 'inactive', adds 'deleted'
- subscriptions table: changes 'plan' enum column to 'plan_id' varchar
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "002_enum_python_compat"
down_revision = "e9d3a7287eff"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Step 1: Update payment_status enum
    # First check if we need to update any existing data
    op.execute(
        """
        UPDATE payments 
        SET status = 'completed' 
        WHERE status IN ('processing', 'succeeded')
    """
    )

    op.execute(
        """
        UPDATE payments 
        SET status = 'failed' 
        WHERE status = 'cancelled'
    """
    )

    # Create new enum type with Python model values
    op.execute(
        "CREATE TYPE payment_status_new AS ENUM ('pending', 'completed', 'failed', 'refunded')"
    )

    # Update table to use new enum
    op.execute(
        """
        ALTER TABLE payments 
        ALTER COLUMN status TYPE payment_status_new 
        USING status::text::payment_status_new
    """
    )

    # Drop old enum and rename new one
    op.execute("DROP TYPE payment_status")
    op.execute("ALTER TYPE payment_status_new RENAME TO payment_status")

    # Step 2: Update subscription_status enum
    # Update existing data first
    op.execute(
        """
        UPDATE subscriptions 
        SET status = 'past_due' 
        WHERE status IN ('unpaid', 'trialing')
    """
    )

    # Create new enum type
    op.execute(
        "CREATE TYPE subscription_status_new AS ENUM ('active', 'cancelled', 'expired', 'past_due')"
    )

    # Update table to use new enum
    op.execute(
        """
        ALTER TABLE subscriptions 
        ALTER COLUMN status TYPE subscription_status_new 
        USING status::text::subscription_status_new
    """
    )

    # Drop old enum and rename new one
    op.execute("DROP TYPE subscription_status")
    op.execute("ALTER TYPE subscription_status_new RENAME TO subscription_status")

    # Step 3: Update user_status enum
    # Update existing data first
    op.execute(
        """
        UPDATE users 
        SET status = 'suspended' 
        WHERE status = 'inactive'
    """
    )

    # Create new enum type
    op.execute("CREATE TYPE user_status_new AS ENUM ('active', 'suspended', 'deleted')")

    # Update table to use new enum
    op.execute(
        """
        ALTER TABLE users 
        ALTER COLUMN status TYPE user_status_new 
        USING status::text::user_status_new
    """
    )

    # Drop old enum and rename new one
    op.execute("DROP TYPE user_status")
    op.execute("ALTER TYPE user_status_new RENAME TO user_status")

    # Step 4: Update subscriptions table structure
    # Check if plan column exists (enum-based) and plan_id doesn't exist
    connection = op.get_bind()

    # Check if we have the old 'plan' column
    result = connection.execute(
        sa.text(
            """
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name = 'subscriptions' 
        AND column_name IN ('plan', 'plan_id')
    """
        )
    )

    columns = [row[0] for row in result.fetchall()]

    if "plan" in columns and "plan_id" not in columns:
        # Add new plan_id column
        op.add_column(
            "subscriptions",
            sa.Column(
                "plan_id",
                sa.String(length=50),
                server_default=sa.text("'free'"),
                nullable=False,
            ),
        )

        # Copy data from plan to plan_id (convert enum values to appropriate string IDs)
        op.execute(
            """
            UPDATE subscriptions 
            SET plan_id = CASE 
                WHEN plan = 'free' THEN 'free'
                WHEN plan = 'starter' THEN 'monthly_40'
                WHEN plan = 'pro' THEN 'annual_400'
                WHEN plan = 'enterprise' THEN 'enterprise'
                ELSE 'free'
            END
        """
        )

        # Drop the old plan column
        op.drop_column("subscriptions", "plan")

        # Drop the subscription_plan enum type since it's no longer needed
        op.execute("DROP TYPE IF EXISTS subscription_plan")

    elif "plan_id" not in columns:
        # If neither column exists, add plan_id
        op.add_column(
            "subscriptions",
            sa.Column(
                "plan_id",
                sa.String(length=50),
                server_default=sa.text("'free'"),
                nullable=False,
            ),
        )


def downgrade() -> None:
    # This is a destructive migration that changes enum values
    # Downgrade may result in data loss for incompatible enum values

    # Step 1: Recreate old payment_status enum
    op.execute(
        "CREATE TYPE payment_status_old AS ENUM ('pending', 'processing', 'succeeded', 'failed', 'cancelled', 'refunded')"
    )

    # Map new values back to old values (with potential data loss)
    op.execute(
        """
        UPDATE payments 
        SET status = 'succeeded' 
        WHERE status = 'completed'
    """
    )

    op.execute(
        """
        ALTER TABLE payments 
        ALTER COLUMN status TYPE payment_status_old 
        USING status::text::payment_status_old
    """
    )

    op.execute("DROP TYPE payment_status")
    op.execute("ALTER TYPE payment_status_old RENAME TO payment_status")

    # Step 2: Recreate old subscription_status enum
    op.execute(
        "CREATE TYPE subscription_status_old AS ENUM ('active', 'cancelled', 'past_due', 'unpaid', 'trialing')"
    )

    # Map expired back to cancelled (data loss)
    op.execute(
        """
        UPDATE subscriptions 
        SET status = 'cancelled' 
        WHERE status = 'expired'
    """
    )

    op.execute(
        """
        ALTER TABLE subscriptions 
        ALTER COLUMN status TYPE subscription_status_old 
        USING status::text::subscription_status_old
    """
    )

    op.execute("DROP TYPE subscription_status")
    op.execute("ALTER TYPE subscription_status_old RENAME TO subscription_status")

    # Step 3: Recreate old user_status enum
    op.execute(
        "CREATE TYPE user_status_old AS ENUM ('active', 'suspended', 'inactive')"
    )

    # Map deleted back to suspended (data loss)
    op.execute(
        """
        UPDATE users 
        SET status = 'suspended' 
        WHERE status = 'deleted'
    """
    )

    op.execute(
        """
        ALTER TABLE users 
        ALTER COLUMN status TYPE user_status_old 
        USING status::text::user_status_old
    """
    )

    op.execute("DROP TYPE user_status")
    op.execute("ALTER TYPE user_status_old RENAME TO user_status")

    # Step 4: Recreate subscription_plan enum and revert table structure
    op.execute(
        "CREATE TYPE subscription_plan AS ENUM ('free', 'starter', 'pro', 'enterprise')"
    )

    # Add back the plan column
    op.add_column(
        "subscriptions",
        sa.Column(
            "plan",
            sa.Enum("free", "starter", "pro", "enterprise", name="subscription_plan"),
            server_default=sa.text("'free'"),
            nullable=False,
        ),
    )

    # Map plan_id values back to plan enum values
    op.execute(
        """
        UPDATE subscriptions 
        SET plan = CASE 
            WHEN plan_id = 'free' THEN 'free'
            WHEN plan_id = 'monthly_40' THEN 'starter'
            WHEN plan_id = 'annual_400' THEN 'pro'
            WHEN plan_id = 'enterprise' THEN 'enterprise'
            ELSE 'free'
        END::subscription_plan
    """
    )

    # Drop plan_id column
    op.drop_column("subscriptions", "plan_id")
