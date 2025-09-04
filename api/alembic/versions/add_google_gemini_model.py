"""Add Google Gemini Flash Image model

Revision ID: add_google_gemini_model
Revises: create_batch_tables_001
Create Date: 2025-01-03 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid
from datetime import datetime

# revision identifiers, used by Alembic.
revision = 'add_google_gemini_model'
down_revision = 'create_batch_tables_001'
branch_labels = None
depends_on = None


def upgrade():
    """Add Google Gemini Flash Image 2.5 model to ai_models table"""
    
    # Insert Google Gemini model
    op.execute(f"""
        INSERT INTO ai_models (
            id,
            code,
            model_id,
            name,
            provider,
            task_type,
            supports_styles,
            default_parameters,
            cost_per_generation,
            max_resolution,
            is_active,
            is_premium,
            created_at,
            updated_at
        ) VALUES (
            '{uuid.uuid4()}',
            'google_gemini_flash',
            'google:4@1',
            'Google Gemini Flash Image 2.5',
            'runware',
            'imageInference',
            '["one-line", "watercolor", "oil-painting", "sketch", "anime", "portrait", "professional", "hairstyle"]',
            '{{"taskType": "imageInference", "numberResults": 1, "outputType": ["dataURI", "URL"], "outputFormat": "JPEG", "outputQuality": 85, "includeCost": true, "CFGScale": 5.5, "supportsNegativePrompt": true}}',
            0.0,
            2048,
            true,
            true,
            CURRENT_TIMESTAMP,
            CURRENT_TIMESTAMP
        )
        ON CONFLICT (model_id) DO UPDATE SET
            name = EXCLUDED.name,
            supports_styles = EXCLUDED.supports_styles,
            default_parameters = EXCLUDED.default_parameters,
            is_premium = EXCLUDED.is_premium,
            updated_at = CURRENT_TIMESTAMP
    """)


def downgrade():
    """Remove Google Gemini model"""
    op.execute("""
        DELETE FROM ai_models WHERE model_id = 'google:4@1'
    """)