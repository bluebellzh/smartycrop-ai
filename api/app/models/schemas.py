"""
API Request/Response Schemas
"""
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, HttpUrl, validator
import uuid


class JobStatus(str, Enum):
    """Job processing status"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ExportFormat(str, Enum):
    """Supported export formats"""
    PNG = "png"
    SVG = "svg"
    SPRITE_SHEET = "sprite_sheet"
    ZIP = "zip"


class GridLine(BaseModel):
    """Individual grid line specification"""
    id: str = Field(..., description="Unique identifier for the grid line")
    position: float = Field(..., ge=0, le=100, description="Position as percentage (0-100)")


class CustomGridLines(BaseModel):
    """Custom grid line positions"""
    horizontal: List[GridLine] = Field(default_factory=list, description="Horizontal grid lines")
    vertical: List[GridLine] = Field(default_factory=list, description="Vertical grid lines")


class GridSpecification(BaseModel):
    """Grid specification for icon extraction"""
    rows: Optional[int] = Field(None, ge=1, le=20, description="Number of rows in grid")
    cols: Optional[int] = Field(None, ge=1, le=20, description="Number of columns in grid")
    custom_lines: Optional[CustomGridLines] = Field(None, description="Custom grid line positions")


class ExtractionRequest(BaseModel):
    """Icon extraction job request"""
    image_url: Optional[HttpUrl] = Field(None, description="URL of image to process")
    grid: Optional[GridSpecification] = Field(None, description="Manual grid specification")
    webhook_url: Optional[HttpUrl] = Field(None, description="Webhook URL for completion notification")
    export_formats: List[ExportFormat] = Field(
        default=[ExportFormat.PNG],
        description="Desired export formats"
    )
    metadata: Optional[Dict[str, Any]] = Field(None, description="Custom metadata")
    
    @validator('export_formats')
    def validate_formats(cls, v):
        if not v:
            raise ValueError("At least one export format must be specified")
        return list(set(v))  # Remove duplicates


class BatchExtractionRequest(BaseModel):
    """Batch extraction request"""
    jobs: List[ExtractionRequest] = Field(..., min_items=1, max_items=100)
    webhook_url: Optional[HttpUrl] = Field(None, description="Webhook URL for batch completion")


class UploadUrlRequest(BaseModel):
    """Request for presigned upload URL"""
    filename: str = Field(..., min_length=1, max_length=255)
    content_type: str = Field(default="image/png", pattern="^image/(png|jpg|jpeg|gif|webp)$")
    expires_in: int = Field(default=3600, ge=300, le=86400)


class UploadUrlResponse(BaseModel):
    """Presigned upload URL response"""
    upload_url: HttpUrl
    file_key: str
    expires_at: datetime


class JobResponse(BaseModel):
    """Job creation response"""
    job_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: JobStatus
    created_at: datetime
    updated_at: datetime
    estimated_completion: Optional[datetime] = None
    progress: Optional[float] = Field(None, ge=0, le=100)


class IconInfo(BaseModel):
    """Individual icon information"""
    name: str
    size: tuple[int, int]
    grid_position: Optional[tuple[int, int]]
    download_url: Optional[HttpUrl]


class ExtractionResult(BaseModel):
    """Extraction job results"""
    job_id: str
    status: JobStatus
    created_at: datetime
    completed_at: Optional[datetime]
    processing_time_ms: Optional[int]
    
    source_image: Dict[str, Any]
    grid_info: Optional[Dict[str, Any]]
    background_info: Optional[Dict[str, Any]]
    
    icons_extracted: int
    icons: List[IconInfo]
    
    export_urls: Dict[ExportFormat, HttpUrl]
    error: Optional[str] = None


class JobStatusResponse(BaseModel):
    """Job status query response"""
    job_id: str
    status: JobStatus
    progress: Optional[float]
    created_at: datetime
    updated_at: datetime
    estimated_completion: Optional[datetime]
    result_url: Optional[HttpUrl] = None
    error: Optional[str] = None


class BatchStatusResponse(BaseModel):
    """Batch job status response"""
    batch_id: str
    total_jobs: int
    completed_jobs: int
    failed_jobs: int
    status: JobStatus
    jobs: List[JobStatusResponse]


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    error_code: str
    detail: Optional[str] = None
    request_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = "healthy"
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    services: Dict[str, str]


class UsageStats(BaseModel):
    """API usage statistics"""
    period_start: datetime
    period_end: datetime
    total_requests: int
    successful_extractions: int
    failed_extractions: int
    total_icons_extracted: int
    storage_used_mb: float
    compute_time_seconds: float


class ApiKeyInfo(BaseModel):
    """API key information"""
    key_id: str
    name: str
    created_at: datetime
    last_used: Optional[datetime]
    rate_limit: int
    usage_stats: Optional[UsageStats]