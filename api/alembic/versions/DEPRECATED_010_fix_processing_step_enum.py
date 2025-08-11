"""Fix processing_step enum type

Revision ID: fix_processing_step_enum
Revises: cb03998a7374
Create Date: 2025-08-01 10:45:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "fix_processing_step_enum"
down_revision = "cb03998a7374"
branch_labels = None
depends_on = None


def upgrade():
    # Create the processing_step enum type if it doesn't exist
    op.execute(
        """
        DO $$ 
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'processingstep') THEN
                CREATE TYPE processingstep AS ENUM ('SINGLE', 'BACKGROUND_REMOVAL', 'BACKGROUND_APPLICATION', 'COMPLETED');
            END IF;
        END $$;
    """
    )

    # Also ensure the extraction_mode enum exists
    op.execute(
        """
        DO $$ 
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'extraction_mode') THEN
                CREATE TYPE extraction_mode AS ENUM ('icon_extraction', 'portrait_removal', 'object_segmentation', 'background_replace');
            END IF;
        END $$;
    """
    )

    # And job_status enum
    op.execute(
        """
        DO $$ 
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'job_status') THEN
                CREATE TYPE job_status AS ENUM ('pending', 'processing', 'completed', 'failed', 'cancelled');
            END IF;
        END $$;
    """
    )


def downgrade():
    # We don't drop the enums in downgrade as they might be in use
    pass
