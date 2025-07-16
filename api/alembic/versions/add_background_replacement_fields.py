"""Add background replacement fields

Revision ID: add_background_fields
Revises: 
Create Date: 2025-07-15

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "add_background_fields"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Add processing_step enum type
    processing_step_enum = postgresql.ENUM(
        "remove", "apply", "single", name="processingstep", create_type=True
    )
    processing_step_enum.create(op.get_bind())

    # Add new columns to extraction_jobs table
    op.add_column(
        "extraction_jobs",
        sa.Column(
            "processing_step",
            sa.Enum("remove", "apply", "single", name="processingstep"),
            nullable=True,
            server_default="single",
        ),
    )
    op.add_column(
        "extraction_jobs", sa.Column("intermediate_result", sa.JSON(), nullable=True)
    )
    op.add_column(
        "extraction_jobs", sa.Column("background_config", sa.JSON(), nullable=True)
    )
    op.add_column(
        "extraction_jobs",
        sa.Column("parent_job_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "extraction_jobs",
        sa.Column("celery_task_id", sa.String(length=200), nullable=True),
    )

    # Add foreign key constraint for parent_job_id
    op.create_foreign_key(
        "fk_extraction_jobs_parent_job_id",
        "extraction_jobs",
        "extraction_jobs",
        ["parent_job_id"],
        ["id"],
    )

    # Add index for parent_job_id
    op.create_index(
        "idx_job_parent", "extraction_jobs", ["parent_job_id"], unique=False
    )

    # Update status columns to use enum
    op.execute("ALTER TABLE extraction_jobs ALTER COLUMN status TYPE VARCHAR(20)")
    op.execute("ALTER TABLE batch_jobs ALTER COLUMN status TYPE VARCHAR(20)")


def downgrade():
    # Drop index
    op.drop_index("idx_job_parent", table_name="extraction_jobs")

    # Drop foreign key
    op.drop_constraint(
        "fk_extraction_jobs_parent_job_id", "extraction_jobs", type_="foreignkey"
    )

    # Drop columns
    op.drop_column("extraction_jobs", "celery_task_id")
    op.drop_column("extraction_jobs", "parent_job_id")
    op.drop_column("extraction_jobs", "background_config")
    op.drop_column("extraction_jobs", "intermediate_result")
    op.drop_column("extraction_jobs", "processing_step")

    # Drop enum type
    processing_step_enum = postgresql.ENUM(
        "remove", "apply", "single", name="processingstep"
    )
    processing_step_enum.drop(op.get_bind())
