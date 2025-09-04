"""Add negative_prompt and supports_negative_prompt fields

Revision ID: add_negative_prompt_fields
Revises: add_google_gemini_model
Create Date: 2025-01-03

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_negative_prompt_fields'
down_revision = 'add_google_gemini_model'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add negative_prompt column to style_templates table
    op.add_column('style_templates', 
        sa.Column('negative_prompt', sa.Text(), nullable=True)
    )
    
    # Add supports_negative_prompt column to ai_models table
    op.add_column('ai_models',
        sa.Column('supports_negative_prompt', sa.Boolean(), nullable=False, server_default='false')
    )
    
    # Update Google Gemini model to support negative prompts
    op.execute("""
        UPDATE ai_models 
        SET supports_negative_prompt = true 
        WHERE model_id = 'google:4@1'
    """)


def downgrade() -> None:
    # Remove columns
    op.drop_column('style_templates', 'negative_prompt')
    op.drop_column('ai_models', 'supports_negative_prompt')