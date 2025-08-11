"""merge heads for password reset

Revision ID: 4e42cd91e4ec
Revises: 007_add_payment_analytics_fields, 008_add_missing_stripe_fields, 009_consolidation, fix_processing_step_enum
Create Date: 2025-08-03 15:49:39.732127

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "4e42cd91e4ec"
down_revision: Union[str, None] = (
    "007_add_payment_analytics_fields",
    "008_add_missing_stripe_fields",
    "009_consolidation",
    "fix_processing_step_enum",
)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
