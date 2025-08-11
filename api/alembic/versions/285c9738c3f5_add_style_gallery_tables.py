"""Add style gallery tables

Revision ID: 285c9738c3f5
Revises: 002_enum_python_compat
Create Date: 2025-08-11 16:26:54.660330

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '285c9738c3f5'
down_revision: Union[str, None] = '002_enum_python_compat'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add STYLE_TRANSFORMATION to extraction_mode enum
    op.execute("ALTER TYPE extraction_mode ADD VALUE IF NOT EXISTS 'style_transformation'")
    
    # Create styles table
    op.create_table('styles',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('gradient', sa.String(length=100), nullable=True),
        sa.Column('icon', sa.String(length=50), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('display_order', sa.Integer(), nullable=True),
        sa.Column('generation_cost', sa.Integer(), nullable=True),
        sa.Column('hd_download_cost', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_styles_code'), 'styles', ['code'], unique=True)
    
    # Create style_templates table
    op.create_table('style_templates',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('style_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('preview_image_path', sa.String(length=500), nullable=True),
        sa.Column('thumbnail_image_path', sa.String(length=500), nullable=True),
        sa.Column('preview_image_url', sa.String(length=1000), nullable=True),
        sa.Column('thumbnail_image_url', sa.String(length=1000), nullable=True),
        sa.Column('default_model', sa.String(length=100), nullable=True),
        sa.Column('default_prompt', sa.Text(), nullable=True),
        sa.Column('default_parameters', sa.JSON(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('display_order', sa.Integer(), nullable=True),
        sa.Column('usage_count', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['style_id'], ['styles.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('style_id', 'code', name='uq_style_template_code')
    )
    op.create_index('idx_style_template_active', 'style_templates', ['style_id', 'is_active'], unique=False)
    
    # Create ai_models table
    op.create_table('ai_models',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('code', sa.String(length=50), nullable=False),
        sa.Column('model_id', sa.String(length=100), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('provider', sa.String(length=50), nullable=True),
        sa.Column('task_type', sa.String(length=50), nullable=True),
        sa.Column('supports_styles', sa.JSON(), nullable=True),
        sa.Column('default_parameters', sa.JSON(), nullable=True),
        sa.Column('parameter_schema', sa.JSON(), nullable=True),
        sa.Column('cost_per_generation', sa.Float(), nullable=True),
        sa.Column('max_resolution', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('is_premium', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code'),
        sa.UniqueConstraint('model_id')
    )
    
    # Create style_jobs table
    op.create_table('style_jobs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('status', sa.Enum('pending', 'processing', 'completed', 'failed', 'cancelled', 
                                   name='job_status', create_type=False), nullable=False),
        sa.Column('style_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('template_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('model_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('custom_prompt', sa.Text(), nullable=True),
        sa.Column('final_prompt', sa.Text(), nullable=True),
        sa.Column('model_parameters', sa.JSON(), nullable=True),
        sa.Column('original_filename', sa.String(length=255), nullable=True),
        sa.Column('original_file_key', sa.String(length=500), nullable=True),
        sa.Column('processed_file_key', sa.String(length=500), nullable=True),
        sa.Column('preview_file_key', sa.String(length=500), nullable=True),
        sa.Column('celery_task_id', sa.String(length=200), nullable=True),
        sa.Column('processing_time_ms', sa.Integer(), nullable=True),
        sa.Column('api_response', sa.JSON(), nullable=True),
        sa.Column('api_cost', sa.Float(), nullable=True),
        sa.Column('points_charged', sa.Integer(), nullable=True),
        sa.Column('hd_downloaded', sa.Boolean(), nullable=True),
        sa.Column('hd_download_points', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('retry_count', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['model_id'], ['ai_models.id'], ),
        sa.ForeignKeyConstraint(['style_id'], ['styles.id'], ),
        sa.ForeignKeyConstraint(['template_id'], ['style_templates.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_style_job_created', 'style_jobs', ['created_at'], unique=False)
    op.create_index('idx_style_job_user_status', 'style_jobs', ['user_id', 'status'], unique=False)
    op.create_index(op.f('ix_style_jobs_status'), 'style_jobs', ['status'], unique=False)
    
    # Create style_analytics table
    op.create_table('style_analytics',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('style_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('template_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('model_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('generation_count', sa.Integer(), nullable=True),
        sa.Column('hd_download_count', sa.Integer(), nullable=True),
        sa.Column('total_points_spent', sa.Integer(), nullable=True),
        sa.Column('total_processing_time_ms', sa.BigInteger(), nullable=True),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('hour', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['model_id'], ['ai_models.id'], ),
        sa.ForeignKeyConstraint(['style_id'], ['styles.id'], ),
        sa.ForeignKeyConstraint(['template_id'], ['style_templates.id'], ),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'style_id', 'template_id', 'model_id', 'date', 'hour', 
                           name='uq_style_analytics_dimensions')
    )
    op.create_index('idx_style_analytics_date', 'style_analytics', ['date'], unique=False)
    op.create_index('idx_style_analytics_user', 'style_analytics', ['user_id', 'date'], unique=False)


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index('idx_style_analytics_user', table_name='style_analytics')
    op.drop_index('idx_style_analytics_date', table_name='style_analytics')
    op.drop_table('style_analytics')
    
    op.drop_index(op.f('ix_style_jobs_status'), table_name='style_jobs')
    op.drop_index('idx_style_job_user_status', table_name='style_jobs')
    op.drop_index('idx_style_job_created', table_name='style_jobs')
    op.drop_table('style_jobs')
    
    op.drop_table('ai_models')
    
    op.drop_index('idx_style_template_active', table_name='style_templates')
    op.drop_table('style_templates')
    
    op.drop_index(op.f('ix_styles_code'), table_name='styles')
    op.drop_table('styles')
    
    # Note: Cannot remove enum value from extraction_mode in PostgreSQL