"""Create batch processing tables

Revision ID: create_batch_tables_001
Revises: 30e839e41699
Create Date: 2025-08-31

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers
revision = 'create_batch_tables_001'
down_revision = '30e839e41699'
branch_labels = None
depends_on = None


def upgrade():
    # Create batch_jobs table
    op.create_table(
        'batch_jobs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('status', sa.String(50), nullable=False),
        sa.Column('mode', sa.String(50), nullable=False, server_default='icon'),
        sa.Column('total_jobs', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('completed_jobs', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('failed_jobs', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('priority', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('points_reserved', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('points_used', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('webhook_url', sa.String(1000), nullable=True),
        sa.Column('job_metadata', postgresql.JSON(), nullable=True),
        sa.Column('api_key_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('processing_started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('average_processing_time', sa.Float(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['api_key_id'], ['api_keys.id'], ondelete='SET NULL')
    )
    
    # Create batch_job_items table
    op.create_table(
        'batch_job_items',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('batch_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('job_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('original_url', sa.String(500), nullable=True),
        sa.Column('result_url', sa.String(500), nullable=True),
        sa.Column('status', sa.String(50), nullable=False, server_default='pending'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('processing_time', sa.Float(), nullable=True),
        sa.Column('metadata', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['batch_id'], ['batch_jobs.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['job_id'], ['extraction_jobs.id'], ondelete='CASCADE')
    )
    
    # Create batch_analytics table for aggregated metrics
    op.create_table(
        'batch_analytics',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('date', sa.Date(), nullable=False),
        sa.Column('total_batches', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_images', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('successful_images', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('failed_images', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('points_spent', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('average_processing_time', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('user_id', 'date', name='uix_user_date')
    )
    
    # Create indexes for performance
    op.create_index('ix_batch_jobs_user_id', 'batch_jobs', ['user_id'])
    op.create_index('ix_batch_jobs_status', 'batch_jobs', ['status'])
    op.create_index('ix_batch_jobs_created_at', 'batch_jobs', ['created_at'])
    op.create_index('ix_batch_job_items_batch_id', 'batch_job_items', ['batch_id'])
    op.create_index('ix_batch_job_items_job_id', 'batch_job_items', ['job_id'])
    op.create_index('ix_batch_job_items_status', 'batch_job_items', ['status'])
    op.create_index('ix_batch_analytics_user_id', 'batch_analytics', ['user_id'])
    op.create_index('ix_batch_analytics_date', 'batch_analytics', ['date'])


def downgrade():
    # Drop indexes
    op.drop_index('ix_batch_analytics_date', 'batch_analytics')
    op.drop_index('ix_batch_analytics_user_id', 'batch_analytics')
    op.drop_index('ix_batch_job_items_status', 'batch_job_items')
    op.drop_index('ix_batch_job_items_job_id', 'batch_job_items')
    op.drop_index('ix_batch_job_items_batch_id', 'batch_job_items')
    op.drop_index('ix_batch_jobs_created_at', 'batch_jobs')
    op.drop_index('ix_batch_jobs_status', 'batch_jobs')
    op.drop_index('ix_batch_jobs_user_id', 'batch_jobs')
    
    # Drop tables
    op.drop_table('batch_analytics')
    op.drop_table('batch_job_items')
    op.drop_table('batch_jobs')