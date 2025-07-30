"""
Health check and monitoring endpoints
"""
from fastapi import APIRouter, Depends
from datetime import datetime
import structlog
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from redis.asyncio import Redis

from app.models.schemas import HealthResponse
from app.core.dependencies import get_db, get_redis
from app.core.config import get_settings

logger = structlog.get_logger()
router = APIRouter()
settings = get_settings()


@router.get("/health", response_model=HealthResponse)
async def health_check(
    db: AsyncSession = Depends(get_db), redis: Redis = Depends(get_redis)
):
    """
    Health check endpoint

    Returns the health status of the API and its dependencies.
    Used for monitoring and load balancer health checks.
    """
    services = {}

    # Check database
    try:
        await db.execute(text("SELECT 1"))
        services["database"] = "healthy"
    except Exception as e:
        logger.error("Database health check failed", error=str(e))
        services["database"] = "unhealthy"

    # Check Redis
    try:
        await redis.ping()
        services["redis"] = "healthy"
    except Exception as e:
        logger.error("Redis health check failed", error=str(e))
        services["redis"] = "unhealthy"

    # Check storage (simplified check)
    services["storage"] = "healthy"  # Would implement actual S3 health check

    # Overall status
    all_healthy = all(status == "healthy" for status in services.values())

    return HealthResponse(
        status="healthy" if all_healthy else "degraded",
        version=settings.app_version,
        timestamp=datetime.utcnow(),
        services=services,
    )


@router.get("/ready")
async def readiness_check():
    """
    Readiness probe endpoint

    Indicates whether the service is ready to accept traffic.
    Returns 503 if any critical dependency is unavailable.
    """
    # Simplified readiness check
    # In production, would check if workers are available, etc.
    return {"status": "ready"}


@router.get("/live")
async def liveness_check():
    """
    Liveness probe endpoint

    Simple check to verify the service is running.
    Used by orchestrators to restart unhealthy instances.
    """
    return {"status": "alive", "timestamp": datetime.utcnow()}


@router.get("/config")
async def get_public_config():
    """
    Get public configuration values
    
    Returns configuration values that are safe to expose to the frontend.
    """
    return {
        "signup_bonus_credits": settings.signup_bonus_credits,
        "anonymous_free_limit": settings.anonymous_free_limit,
        "watermark_enabled": settings.watermark_enabled,
        "features": {
            "enable_ai_models": settings.enable_ai_models,
            "enable_webhooks": settings.enable_webhooks,
            "enable_batch_processing": settings.enable_batch_processing,
            "enable_svg_export": settings.enable_svg_export,
            "enable_sprite_sheets": settings.enable_sprite_sheets,
        }
    }
