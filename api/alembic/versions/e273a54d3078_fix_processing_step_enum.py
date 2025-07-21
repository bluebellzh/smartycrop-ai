"""fix_processing_step_enum

Revision ID: e273a54d3078
Revises: 001_initial_schema
Create Date: 2025-07-17 02:25:18.721983

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e273a54d3078'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Drop the incorrect processingstepenum if it exists
    op.execute("DROP TYPE IF EXISTS processingstepenum CASCADE")
    
    # The processingstep enum already exists with correct values (remove, apply, single)
    # We just need to ensure the column uses it correctly
    
    # Update any existing data that might have uppercase values to lowercase
    op.execute("""
        UPDATE extraction_jobs 
        SET processing_step = LOWER(processing_step::text)::processingstep 
        WHERE processing_step IS NOT NULL
    """)


def downgrade() -> None:
    # Create the processingstepenum type back if needed
    op.execute("CREATE TYPE processingstepenum AS ENUM ('REMOVE', 'APPLY', 'SINGLE')")