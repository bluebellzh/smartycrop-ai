"""Make api_key_id nullable for anonymous access

Revision ID: make_api_key_nullable
Revises: fd012abcaf3b
Create Date: 2025-07-20 23:45:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'make_api_key_nullable'
down_revision = 'fd012abcaf3b'
branch_labels = None
depends_on = None


def upgrade():
    # Make api_key_id nullable
    op.alter_column('extraction_jobs', 'api_key_id',
                    existing_type=sa.UUID(),
                    nullable=True)


def downgrade():
    # Make api_key_id not nullable again
    op.alter_column('extraction_jobs', 'api_key_id',
                    existing_type=sa.UUID(),
                    nullable=False)