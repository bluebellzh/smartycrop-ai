"""
Custom application exceptions
"""
from typing import Optional, Dict, Any


class IconExtractorError(Exception):
    """Base exception for SmartyCrop"""

    def __init__(
        self,
        message: str,
        code: str = "UNKNOWN_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)


class JobNotFoundError(IconExtractorError):
    """Raised when a job is not found"""

    def __init__(self, job_id: str):
        super().__init__(
            message=f"Job {job_id} not found",
            code="JOB_NOT_FOUND",
            details={"job_id": job_id},
        )


class InvalidImageError(IconExtractorError):
    """Raised when image validation fails"""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code="INVALID_IMAGE", details=details)


class ProcessingError(IconExtractorError):
    """Raised when icon extraction fails"""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code="PROCESSING_ERROR", details=details)


class StorageError(IconExtractorError):
    """Raised when storage operations fail"""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message=message, code="STORAGE_ERROR", details=details)


class AuthenticationError(IconExtractorError):
    """Raised when authentication fails"""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message=message, code="AUTHENTICATION_FAILED")


class RateLimitError(IconExtractorError):
    """Raised when rate limit is exceeded"""

    def __init__(self, limit: int, window: str, retry_after: Optional[int] = None):
        super().__init__(
            message=f"Rate limit exceeded: {limit} requests per {window}",
            code="RATE_LIMIT_EXCEEDED",
            details={"limit": limit, "window": window, "retry_after": retry_after},
        )


class WebhookError(IconExtractorError):
    """Raised when webhook delivery fails"""

    def __init__(self, webhook_url: str, status_code: Optional[int] = None):
        super().__init__(
            message=f"Webhook delivery failed: {webhook_url}",
            code="WEBHOOK_FAILED",
            details={"webhook_url": webhook_url, "status_code": status_code},
        )


class InsufficientPointsError(IconExtractorError):
    """Raised when user doesn't have enough points"""

    def __init__(self, message: str, points_needed: Optional[int] = None, points_available: Optional[int] = None):
        super().__init__(
            message=message,
            code="INSUFFICIENT_POINTS",
            details={"points_needed": points_needed, "points_available": points_available},
        )
