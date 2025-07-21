"""
API Request/Response Schemas
"""
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator
import uuid


class JobStatus(str, Enum):
    """Job processing status"""

    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class ExportFormat(str, Enum):
    """Supported export formats"""

    PNG = "png"
    SVG = "svg"
    SPRITE_SHEET = "sprite_sheet"
    ZIP = "zip"


class ProcessingStep(str, Enum):
    """Processing step for two-phase background replacement"""

    REMOVE = "REMOVE"
    APPLY = "APPLY"
    SINGLE = "SINGLE"


class BackgroundType(str, Enum):
    """Background type options"""

    COLOR = "color"
    GRADIENT = "gradient"
    PATTERN = "pattern"
    IMAGE = "image"


class GridLine(BaseModel):
    """Individual grid line specification"""

    id: str = Field(..., description="Unique identifier for the grid line")
    position: float = Field(
        ..., ge=0, le=100, description="Position as percentage (0-100)"
    )


class CustomGridLines(BaseModel):
    """Custom grid line positions"""

    horizontal: List[GridLine] = Field(
        default_factory=list, description="Horizontal grid lines"
    )
    vertical: List[GridLine] = Field(
        default_factory=list, description="Vertical grid lines"
    )


class GridSpecification(BaseModel):
    """Grid specification for icon extraction"""

    rows: Optional[int] = Field(None, ge=1, le=20, description="Number of rows in grid")
    cols: Optional[int] = Field(
        None, ge=1, le=20, description="Number of columns in grid"
    )
    custom_lines: Optional[CustomGridLines] = Field(
        None, description="Custom grid line positions"
    )


class ExtractionRequest(BaseModel):
    """Icon extraction job request"""

    image_url: Optional[HttpUrl] = Field(None, description="URL of image to process")
    grid: Optional[GridSpecification] = Field(
        None, description="Manual grid specification"
    )
    webhook_url: Optional[HttpUrl] = Field(
        None, description="Webhook URL for completion notification"
    )
    export_formats: List[ExportFormat] = Field(
        default=[ExportFormat.PNG], description="Desired export formats"
    )
    processing_step: Optional[ProcessingStep] = Field(
        default=ProcessingStep.SINGLE,
        description="Processing step for two-phase background replacement",
    )
    background_config: Optional["BackgroundConfig"] = Field(
        None, description="Background configuration (for single-step processing)"
    )
    metadata: Optional[Dict[str, Any]] = Field(None, description="Custom metadata")

    @field_validator("export_formats")
    @classmethod
    def validate_formats(cls, v):
        if not v:
            raise ValueError("At least one export format must be specified")
        return list(set(v))  # Remove duplicates


class BatchExtractionRequest(BaseModel):
    """Batch extraction request"""

    jobs: List[ExtractionRequest] = Field(..., min_items=1, max_items=100)
    webhook_url: Optional[HttpUrl] = Field(
        None, description="Webhook URL for batch completion"
    )


class UploadUrlRequest(BaseModel):
    """Request for presigned upload URL"""

    filename: str = Field(..., min_length=1, max_length=255)
    content_type: str = Field(
        default="image/png", pattern="^image/(png|jpg|jpeg|gif|webp)$"
    )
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
    intermediate_result_url: Optional[HttpUrl] = None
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


class GradientConfig(BaseModel):
    """Gradient background configuration"""

    start_color: str = Field(
        ..., pattern="^#[0-9A-Fa-f]{6}$", description="Start color in hex format"
    )
    end_color: str = Field(
        ..., pattern="^#[0-9A-Fa-f]{6}$", description="End color in hex format"
    )
    direction: str = Field(
        default="vertical", pattern="^(vertical|horizontal|diagonal)$"
    )


class PatternConfig(BaseModel):
    """Pattern background configuration"""

    pattern_type: str = Field(
        ..., description="Pattern type (stripes, dots, grid, etc.)"
    )
    primary_color: str = Field(
        ..., pattern="^#[0-9A-Fa-f]{6}$", description="Primary color"
    )
    secondary_color: Optional[str] = Field(
        None, pattern="^#[0-9A-Fa-f]{6}$", description="Secondary color"
    )
    scale: float = Field(default=1.0, ge=0.1, le=10.0, description="Pattern scale")


class BackgroundConfig(BaseModel):
    """Background configuration for applying to processed images"""

    background_type: BackgroundType
    color: Optional[str] = Field(
        None, pattern="^#[0-9A-Fa-f]{6}$", description="Solid color in hex format"
    )
    gradient: Optional[GradientConfig] = None
    pattern: Optional[PatternConfig] = None
    image_url: Optional[HttpUrl] = Field(None, description="Background image URL")
    image_key: Optional[str] = Field(None, description="Background image storage key")
    blur_radius: Optional[int] = Field(
        None, ge=0, le=100, description="Blur radius for image backgrounds"
    )

    @model_validator(mode='after')
    def validate_background_config(self):
        """Validate background configuration based on type"""
        bg_type = self.background_type
        
        if bg_type == BackgroundType.COLOR and not self.color:
            raise ValueError("Color must be provided for COLOR background type")
        elif bg_type == BackgroundType.GRADIENT and not self.gradient:
            raise ValueError("Gradient config must be provided for GRADIENT background type")
        elif bg_type == BackgroundType.PATTERN and not self.pattern:
            raise ValueError("Pattern config must be provided for PATTERN background type")
        elif bg_type == BackgroundType.IMAGE and not self.image_url and not self.image_key:
            raise ValueError("Either image_url or image_key must be provided for IMAGE background type")
        
        return self


class BackgroundRemovalRequest(BaseModel):
    """Request to remove background from an image"""

    image_url: Optional[HttpUrl] = Field(None, description="URL of image to process")
    image_key: Optional[str] = Field(None, description="Storage key of uploaded image")
    output_format: str = Field(
        default="png",
        pattern="^(png|webp)$",
        description="Output format (must support transparency)",
    )
    quality: int = Field(default=95, ge=1, le=100, description="Output quality (1-100)")
    webhook_url: Optional[HttpUrl] = Field(
        None, description="Webhook URL for completion notification"
    )
    metadata: Optional[Dict[str, Any]] = Field(None, description="Custom metadata")

    @model_validator(mode='after')
    def validate_input(self):
        if not self.image_key and not self.image_url:
            raise ValueError("Either image_url or image_key must be provided")
        return self


class BackgroundRemovalResponse(BaseModel):
    """Response for background removal request"""

    job_id: str
    status: JobStatus
    created_at: datetime
    estimated_completion: Optional[datetime]
    intermediate_result_url: Optional[HttpUrl] = Field(
        None, description="URL to preview background-removed image"
    )


class BackgroundApplyRequest(BaseModel):
    """Request to apply background to a processed image"""

    job_id: str = Field(..., description="Job ID from background removal step")
    background: BackgroundConfig = Field(
        ..., description="Background configuration to apply"
    )
    output_format: str = Field(
        default="png", pattern="^(png|jpeg|webp)$", description="Output format"
    )
    quality: int = Field(default=95, ge=1, le=100, description="Output quality (1-100)")
    webhook_url: Optional[HttpUrl] = Field(
        None, description="Webhook URL for completion notification"
    )
    metadata: Optional[Dict[str, Any]] = Field(None, description="Custom metadata")


class BackgroundApplyResponse(BaseModel):
    """Response for background apply request"""

    job_id: str
    parent_job_id: str
    status: JobStatus
    created_at: datetime
    estimated_completion: Optional[datetime]
    result_url: Optional[HttpUrl] = Field(
        None, description="URL to download final result"
    )


# Rebuild models to resolve forward references
ExtractionRequest.model_rebuild()
