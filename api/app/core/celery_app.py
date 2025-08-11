"""
Shared Celery app configuration for API
"""
from celery import Celery
from app.core.config import get_settings

settings = get_settings()

# Create Celery app with same configuration as worker
celery_app = Celery(
    "icon_extractor",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

# Export for easy import
app = celery_app
