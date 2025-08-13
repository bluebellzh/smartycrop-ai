"""add_background_removal_to_style_jobs

Revision ID: 2a1a74436fd1
Revises: 285c9738c3f5
Create Date: 2025-08-12 16:12:01.831293

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2a1a74436fd1'
down_revision: Union[str, None] = '285c9738c3f5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add new columns to style_jobs table
    op.add_column('style_jobs', sa.Column('remove_background', sa.Boolean(), nullable=False, server_default='true'))
    op.add_column('style_jobs', sa.Column('background_removed_url', sa.Text(), nullable=True))
    op.add_column('style_jobs', sa.Column('processing_steps', sa.JSON(), nullable=True, server_default='[]'))
    op.add_column('style_jobs', sa.Column('current_step', sa.String(100), nullable=True))
    op.add_column('style_jobs', sa.Column('step_progress', sa.Float(), nullable=True, server_default='0'))


def downgrade() -> None:
    # Remove columns
    op.drop_column('style_jobs', 'step_progress')
    op.drop_column('style_jobs', 'current_step')
    op.drop_column('style_jobs', 'processing_steps')
    op.drop_column('style_jobs', 'background_removed_url')
    op.drop_column('style_jobs', 'remove_background')