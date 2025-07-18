"""
Database models using SQLAlchemy
"""
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    DateTime,
    JSON,
    Float,
    Integer,
    Boolean,
    ForeignKey,
    Index,
    Enum,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
import enum

Base = declarative_base()


class JobStatus(enum.Enum):
    """Job status enumeration"""

    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class ProcessingStep(enum.Enum):
    """Processing step for two-phase background replacement"""

    REMOVE = "REMOVE"
    APPLY = "APPLY"
    SINGLE = "SINGLE"  # For backward compatibility


class ExtractionJob(Base):
    """Icon extraction job model"""

    __tablename__ = "extraction_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status = Column(Enum(JobStatus, name="jobstatusenum", create_constraint=True), nullable=False, index=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)

    # Job configuration
    image_url = Column(String(1000))
    image_key = Column(String(500))
    grid_rows = Column(Integer)
    grid_cols = Column(Integer)
    custom_grid_lines = Column(JSON)
    export_formats = Column(JSON, default=list)
    webhook_url = Column(String(1000))

    # Background replacement fields
    processing_step = Column(
        Enum(ProcessingStep, name="processingstep", create_constraint=True), default=ProcessingStep.SINGLE
    )
    intermediate_result = Column(JSON)  # Stores background-removed image data
    background_config = Column(JSON)  # Stores background configuration
    parent_job_id = Column(
        UUID(as_uuid=True), ForeignKey("extraction_jobs.id")
    )  # For linked jobs

    # Progress tracking
    progress = Column(Float, default=0.0)
    processing_time_ms = Column(Integer)

    # Results
    result_data = Column(JSON)
    error_message = Column(String(1000))

    # Metadata
    user_metadata = Column(JSON)
    api_key_id = Column(UUID(as_uuid=True), ForeignKey("api_keys.id"))
    celery_task_id = Column(String(200))  # Added missing field

    # Relationships
    api_key = relationship("ApiKey", back_populates="jobs")
    parent_job = relationship("ExtractionJob", remote_side=[id], backref="child_jobs")

    # Indexes
    __table_args__ = (
        Index("idx_job_status_created", "status", "created_at"),
        Index("idx_job_api_key", "api_key_id", "created_at"),
        Index("idx_job_parent", "parent_job_id"),
    )


class BatchJob(Base):
    """Batch extraction job model"""

    __tablename__ = "batch_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status = Column(Enum(JobStatus, name="jobstatusenum", create_constraint=True), nullable=False, index=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime)

    total_jobs = Column(Integer, nullable=False)
    completed_jobs = Column(Integer, default=0)
    failed_jobs = Column(Integer, default=0)

    webhook_url = Column(String(1000))
    api_key_id = Column(UUID(as_uuid=True), ForeignKey("api_keys.id"))

    # Relationships
    api_key = relationship("ApiKey")
    jobs = relationship("ExtractionJob", secondary="batch_job_items")


class BatchJobItem(Base):
    """Association table for batch jobs"""

    __tablename__ = "batch_job_items"

    batch_id = Column(UUID(as_uuid=True), ForeignKey("batch_jobs.id"), primary_key=True)
    job_id = Column(
        UUID(as_uuid=True), ForeignKey("extraction_jobs.id"), primary_key=True
    )
    sequence = Column(Integer, nullable=False)


class ApiKey(Base):
    """API key model"""

    __tablename__ = "api_keys"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    key_hash = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_used_at = Column(DateTime)
    expires_at = Column(DateTime)

    is_active = Column(Boolean, default=True, nullable=False)
    rate_limit = Column(Integer, default=100)  # requests per minute

    # Usage tracking
    total_requests = Column(Integer, default=0)
    total_extractions = Column(Integer, default=0)
    total_icons = Column(Integer, default=0)

    # Relationships
    jobs = relationship("ExtractionJob", back_populates="api_key")


class WebhookDelivery(Base):
    """Webhook delivery tracking"""

    __tablename__ = "webhook_deliveries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_id = Column(UUID(as_uuid=True), ForeignKey("extraction_jobs.id"))

    url = Column(String(1000), nullable=False)
    payload = Column(JSON, nullable=False)

    attempt = Column(Integer, default=1)
    status_code = Column(Integer)
    response_body = Column(String(1000))

    created_at = Column(DateTime, default=datetime.utcnow)
    delivered_at = Column(DateTime)

    success = Column(Boolean, default=False)

    __table_args__ = (Index("idx_webhook_job", "job_id", "created_at"),)
