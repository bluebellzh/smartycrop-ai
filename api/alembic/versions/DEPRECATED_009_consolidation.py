"""Consolidation migration to merge branches

Revision ID: 009_consolidation
Revises: ('007_add_stripe_security_fields', 'cb03998a7374')
Create Date: 2025-08-01 12:30:00.000000

This migration merges the two branches that were created from 006_email_verification.
It doesn't perform any database changes, just resolves the branching in alembic history.
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "009_consolidation"
down_revision = ("007_add_stripe_security_fields", "cb03998a7374")
branch_labels = None
depends_on = None


def upgrade() -> None:
    # This is a merge migration - no database changes needed
    # Both parent migrations have already been applied
    pass


def downgrade() -> None:
    # No changes to revert
    pass
