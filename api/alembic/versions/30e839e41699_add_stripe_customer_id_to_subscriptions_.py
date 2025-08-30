"""Add stripe_customer_id to subscriptions table

Revision ID: 30e839e41699
Revises: 2a1a74436fd1
Create Date: 2025-08-30 11:34:48.756613

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '30e839e41699'
down_revision: Union[str, None] = '2a1a74436fd1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('subscriptions', sa.Column('stripe_customer_id', sa.String(255), nullable=True))


def downgrade() -> None:
    op.drop_column('subscriptions', 'stripe_customer_id')