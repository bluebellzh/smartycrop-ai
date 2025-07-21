"""Initial schema

Revision ID: 001_initial_schema
Revises: 
Create Date: 2025-07-16

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create JobStatusEnum with proper error handling
    op.execute("""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'jobstatusenum') THEN
                CREATE TYPE jobstatusenum AS ENUM ('pending', 'processing', 'completed', 'failed', 'cancelled');
            END IF;
        END$$;
    """)
    
    # Create ProcessingStepEnum with proper error handling
    op.execute("""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'processingstep') THEN
                CREATE TYPE processingstep AS ENUM ('remove', 'apply', 'single');
            END IF;
        END$$;
    """)
    
    # Create api_keys table first (referenced by extraction_jobs)
    op.create_table(
        'api_keys',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('key_hash', sa.String(length=100), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('last_used_at', sa.DateTime(), nullable=True),
        sa.Column('expires_at', sa.DateTime(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('rate_limit', sa.Integer(), nullable=True),
        sa.Column('total_requests', sa.Integer(), nullable=True),
        sa.Column('total_extractions', sa.Integer(), nullable=True),
        sa.Column('total_icons', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for api_keys
    op.create_index('ix_api_keys_key_hash', 'api_keys', ['key_hash'], unique=True)
    op.create_index('ix_api_keys_is_active', 'api_keys', ['is_active'], unique=False)
    
    # Create extraction_jobs table
    op.create_table(
        'extraction_jobs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('status', postgresql.ENUM('pending', 'processing', 'completed', 'failed', 'cancelled', name='jobstatusenum', create_type=False), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('image_url', sa.String(length=1000), nullable=True),
        sa.Column('image_key', sa.String(length=500), nullable=True),
        sa.Column('grid_rows', sa.Integer(), nullable=True),
        sa.Column('grid_cols', sa.Integer(), nullable=True),
        sa.Column('custom_grid_lines', sa.JSON(), nullable=True),
        sa.Column('export_formats', sa.JSON(), nullable=True),
        sa.Column('webhook_url', sa.String(length=1000), nullable=True),
        sa.Column('processing_step', postgresql.ENUM('remove', 'apply', 'single', name='processingstep', create_type=False), nullable=True),
        sa.Column('intermediate_result', sa.JSON(), nullable=True),
        sa.Column('background_config', sa.JSON(), nullable=True),
        sa.Column('parent_job_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('progress', sa.Float(), nullable=True),
        sa.Column('processing_time_ms', sa.Integer(), nullable=True),
        sa.Column('error_message', sa.String(length=1000), nullable=True),
        sa.Column('result_data', sa.JSON(), nullable=True),
        sa.Column('download_key', sa.String(length=100), nullable=True),
        sa.Column('download_expires_at', sa.DateTime(), nullable=True),
        sa.Column('user_metadata', sa.JSON(), nullable=True),
        sa.Column('api_key_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('celery_task_id', sa.String(length=200), nullable=True),
        sa.ForeignKeyConstraint(['parent_job_id'], ['extraction_jobs.id'], ),
        sa.ForeignKeyConstraint(['api_key_id'], ['api_keys.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for extraction_jobs
    op.create_index('ix_extraction_jobs_status', 'extraction_jobs', ['status'], unique=False)
    op.create_index('ix_extraction_jobs_created_at', 'extraction_jobs', ['created_at'], unique=False)
    op.create_index('ix_extraction_jobs_download_key', 'extraction_jobs', ['download_key'], unique=False)
    op.create_index('idx_job_status_created', 'extraction_jobs', ['status', 'created_at'], unique=False)
    op.create_index('idx_job_api_key', 'extraction_jobs', ['api_key_id', 'created_at'], unique=False)
    op.create_index('idx_job_parent', 'extraction_jobs', ['parent_job_id'], unique=False)


def downgrade():
    # Drop indexes for extraction_jobs
    op.drop_index('idx_job_parent', table_name='extraction_jobs')
    op.drop_index('idx_job_api_key', table_name='extraction_jobs')
    op.drop_index('idx_job_status_created', table_name='extraction_jobs')
    op.drop_index('ix_extraction_jobs_download_key', table_name='extraction_jobs')
    op.drop_index('ix_extraction_jobs_created_at', table_name='extraction_jobs')
    op.drop_index('ix_extraction_jobs_status', table_name='extraction_jobs')
    
    # Drop indexes for api_keys
    op.drop_index('ix_api_keys_is_active', table_name='api_keys')
    op.drop_index('ix_api_keys_key_hash', table_name='api_keys')
    
    # Drop tables (extraction_jobs first due to foreign key)
    op.drop_table('extraction_jobs')
    op.drop_table('api_keys')
    
    # Drop enums
    op.execute('DROP TYPE IF EXISTS processingstep')
    op.execute('DROP TYPE IF EXISTS jobstatusenum')