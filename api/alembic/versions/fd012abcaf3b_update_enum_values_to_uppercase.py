"""update_enum_values_to_uppercase

Revision ID: fd012abcaf3b
Revises: e273a54d3078
Create Date: 2025-07-17 14:34:31.784377

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fd012abcaf3b'
down_revision: Union[str, None] = 'e273a54d3078'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Update enum values to uppercase
    
    # Update jobstatusenum enum values to uppercase
    op.execute("ALTER TYPE jobstatusenum RENAME TO jobstatusenum_old")
    op.execute("CREATE TYPE jobstatusenum AS ENUM ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED', 'CANCELLED')")
    
    # Change column type and update data
    op.execute("ALTER TABLE extraction_jobs ALTER COLUMN status TYPE jobstatusenum USING UPPER(status::text)::jobstatusenum")
    # Note: batch_jobs table does not exist in this schema, so we skip it
    
    # Drop old enum
    op.execute("DROP TYPE jobstatusenum_old")
    
    # Update processingstep enum values to uppercase
    op.execute("ALTER TYPE processingstep RENAME TO processingstep_old")
    op.execute("CREATE TYPE processingstep AS ENUM ('REMOVE', 'APPLY', 'SINGLE')")
    
    # Change column type and update data
    op.execute("ALTER TABLE extraction_jobs ALTER COLUMN processing_step TYPE processingstep USING UPPER(processing_step::text)::processingstep")
    
    # Drop old enum
    op.execute("DROP TYPE processingstep_old")


def downgrade() -> None:
    # Revert enum values to lowercase
    op.execute("""
        -- Revert jobstatusenum enum values to lowercase
        ALTER TYPE jobstatusenum RENAME TO jobstatusenum_old;
        CREATE TYPE jobstatusenum AS ENUM ('pending', 'processing', 'completed', 'failed', 'cancelled');
        
        -- Update existing data
        UPDATE extraction_jobs 
        SET status = LOWER(status::text)::jobstatusenum
        WHERE status IS NOT NULL;
        
        -- Note: batch_jobs table does not exist in this schema, so we skip it
        
        -- Drop old enum
        DROP TYPE jobstatusenum_old;
        
        -- Revert processingstep enum values to lowercase
        ALTER TYPE processingstep RENAME TO processingstep_old;
        CREATE TYPE processingstep AS ENUM ('remove', 'apply', 'single');
        
        -- Update existing data
        UPDATE extraction_jobs 
        SET processing_step = LOWER(processing_step::text)::processingstep
        WHERE processing_step IS NOT NULL;
        
        -- Drop old enum
        DROP TYPE processingstep_old;
    """)