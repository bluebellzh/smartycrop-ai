"""Complete database schema

Revision ID: 001_complete_schema
Revises: 
Create Date: 2025-07-22 14:45:00.000000

This migration creates the complete database schema in one step.
It matches the schema defined in init-db-v2.sql.
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "001_complete_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create enum types if they don't exist
    op.execute(
        "DO $$ BEGIN CREATE TYPE job_status AS ENUM ('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED', 'CANCELLED'); EXCEPTION WHEN duplicate_object THEN null; END $$"
    )
    op.execute(
        "DO $$ BEGIN CREATE TYPE processingstep AS ENUM ('REMOVE', 'APPLY', 'SINGLE'); EXCEPTION WHEN duplicate_object THEN null; END $$"
    )

    # Create api_keys table
    op.create_table(
        "api_keys",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("uuid_generate_v4()"),
            nullable=False,
        ),
        sa.Column("key_hash", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("last_used_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("expires_at", sa.TIMESTAMP(), nullable=True),
        sa.Column(
            "is_active", sa.Boolean(), server_default=sa.text("TRUE"), nullable=False
        ),
        sa.Column(
            "rate_limit", sa.Integer(), server_default=sa.text("100"), nullable=True
        ),
        sa.Column(
            "total_requests", sa.Integer(), server_default=sa.text("0"), nullable=True
        ),
        sa.Column(
            "total_extractions",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=True,
        ),
        sa.Column(
            "total_icons", sa.Integer(), server_default=sa.text("0"), nullable=True
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("key_hash"),
    )

    # Create indexes for api_keys
    op.create_index("idx_api_keys_key_hash", "api_keys", ["key_hash"])
    op.create_index(
        "idx_api_keys_active",
        "api_keys",
        ["is_active"],
        postgresql_where=sa.text("is_active = TRUE"),
    )

    # Create extraction_jobs table
    op.create_table(
        "extraction_jobs",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("uuid_generate_v4()"),
            nullable=False,
        ),
        sa.Column(
            "status",
            postgresql.ENUM(
                "PENDING",
                "PROCESSING",
                "COMPLETED",
                "FAILED",
                "CANCELLED",
                name="job_status",
                create_type=False,
            ),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=True,
        ),
        sa.Column("started_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("completed_at", sa.TIMESTAMP(), nullable=True),
        sa.Column("image_url", sa.String(length=1000), nullable=True),
        sa.Column("image_key", sa.String(length=500), nullable=True),
        sa.Column("grid_rows", sa.Integer(), nullable=True),
        sa.Column("grid_cols", sa.Integer(), nullable=True),
        sa.Column(
            "custom_grid_lines", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.Column(
            "export_formats",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default=sa.text("'[]'::jsonb"),
            nullable=True,
        ),
        sa.Column("webhook_url", sa.String(length=1000), nullable=True),
        sa.Column(
            "processing_step",
            postgresql.ENUM(
                "REMOVE", "APPLY", "SINGLE", name="processingstep", create_type=False
            ),
            server_default=sa.text("'SINGLE'"),
            nullable=True,
        ),
        sa.Column(
            "intermediate_result",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=True,
        ),
        sa.Column(
            "background_config", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.Column("parent_job_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("progress", sa.Float(), server_default=sa.text("0.0"), nullable=True),
        sa.Column("processing_time_ms", sa.Integer(), nullable=True),
        sa.Column(
            "result_data", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.Column("error_message", sa.String(length=1000), nullable=True),
        sa.Column(
            "user_metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
        sa.Column("api_key_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("celery_task_id", sa.String(length=200), nullable=True),
        sa.ForeignKeyConstraint(
            ["api_key_id"],
            ["api_keys.id"],
        ),
        sa.ForeignKeyConstraint(
            ["parent_job_id"],
            ["extraction_jobs.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create indexes for extraction_jobs
    op.create_index(
        "idx_job_status_created", "extraction_jobs", ["status", "created_at"]
    )
    op.create_index("idx_job_api_key", "extraction_jobs", ["api_key_id", "created_at"])
    op.create_index("idx_job_parent", "extraction_jobs", ["parent_job_id"])
    op.create_index("idx_job_celery_task", "extraction_jobs", ["celery_task_id"])

    # Create webhook_deliveries table
    op.create_table(
        "webhook_deliveries",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("uuid_generate_v4()"),
            nullable=False,
        ),
        sa.Column("job_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("url", sa.String(length=1000), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("attempt", sa.Integer(), server_default=sa.text("1"), nullable=True),
        sa.Column("status_code", sa.Integer(), nullable=True),
        sa.Column("response_body", sa.String(length=1000), nullable=True),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=True,
        ),
        sa.Column("delivered_at", sa.TIMESTAMP(), nullable=True),
        sa.Column(
            "success", sa.Boolean(), server_default=sa.text("FALSE"), nullable=True
        ),
        sa.ForeignKeyConstraint(
            ["job_id"],
            ["extraction_jobs.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create indexes for webhook_deliveries
    op.create_index("idx_webhook_job", "webhook_deliveries", ["job_id", "created_at"])

    # Create update trigger function
    op.execute(
        """
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = CURRENT_TIMESTAMP;
            RETURN NEW;
        END;
        $$ language 'plpgsql'
    """
    )

    # Create trigger for extraction_jobs
    op.execute(
        """
        CREATE TRIGGER update_extraction_jobs_updated_at 
        BEFORE UPDATE ON extraction_jobs 
        FOR EACH ROW 
        EXECUTE FUNCTION update_updated_at_column()
    """
    )


def downgrade() -> None:
    # Drop trigger and function
    op.execute(
        "DROP TRIGGER IF EXISTS update_extraction_jobs_updated_at ON extraction_jobs"
    )
    op.execute("DROP FUNCTION IF EXISTS update_updated_at_column()")

    # Drop tables
    op.drop_table("webhook_deliveries")
    op.drop_table("extraction_jobs")
    op.drop_table("api_keys")

    # Drop enum types
    op.execute("DROP TYPE IF EXISTS job_status")
    op.execute("DROP TYPE IF EXISTS processingstep")
