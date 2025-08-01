"""
Monitoring and metrics endpoints
"""
from fastapi import APIRouter, Depends
from typing import Dict, Any
from sqlalchemy import text

from app.core.config import get_settings
from app.services.metrics_collector import get_system_stats
from app.core.auth import get_current_api_key

router = APIRouter(prefix="/api/v1/monitoring", tags=["monitoring"])
settings = get_settings()


@router.get("/stats", response_model=Dict[str, Any])
async def get_current_stats():
    """
    Get current system statistics
    
    Returns real-time system and process metrics including:
    - CPU usage
    - Memory usage
    - Disk usage
    - Network I/O
    - Process-specific metrics
    """
    stats = await get_system_stats()
    return stats


@router.get("/health/detailed")
async def get_detailed_health():
    """
    Get detailed health status with metrics
    
    Returns comprehensive health check including:
    - Service status
    - Database connectivity
    - Redis connectivity
    - AI model status
    - Queue depths
    - Storage usage
    """
    from app.core.redis import get_redis
    from app.core.dependencies import get_db
    from app.core.ai_models import ai_models
    from app.services.metrics_collector import metrics_collector
    
    health_status = {
        "status": "healthy",
        "timestamp": await get_system_stats(),
        "services": {}
    }
    
    # Check database
    try:
        db = await get_db()
        await db.execute(text("SELECT 1"))
        health_status["services"]["database"] = {
            "status": "healthy",
            "connected": True
        }
    except Exception as e:
        health_status["status"] = "degraded"
        health_status["services"]["database"] = {
            "status": "unhealthy",
            "connected": False,
            "error": str(e)
        }
    
    # Check Redis
    try:
        redis_client = await get_redis()
        await redis_client.ping()
        
        # Get queue depths
        queue_depths = {}
        for queue in ["celery", "high", "low", "icon", "portrait", "object"]:
            depth = await redis_client.llen(f"celery:{queue}" if queue != "celery" else queue)
            queue_depths[queue] = depth
        
        health_status["services"]["redis"] = {
            "status": "healthy",
            "connected": True,
            "queue_depths": queue_depths
        }
    except Exception as e:
        health_status["status"] = "degraded"
        health_status["services"]["redis"] = {
            "status": "unhealthy",
            "connected": False,
            "error": str(e)
        }
    
    # Check AI models
    ai_model_status = {}
    if hasattr(ai_models, 'rembg_model'):
        ai_model_status["rembg"] = ai_models.rembg_model is not None
    if hasattr(ai_models, 'portrait_model'):
        ai_model_status["portrait"] = ai_models.portrait_model is not None
    
    health_status["services"]["ai_models"] = {
        "status": "healthy" if any(ai_model_status.values()) else "degraded",
        "models": ai_model_status
    }
    
    # Check Runware integration
    health_status["services"]["runware"] = {
        "status": "enabled" if settings.enable_runware_portrait else "disabled",
        "model": settings.runware_model if settings.enable_runware_portrait else None,
        "api_key_configured": bool(settings.runware_api_key)
    }
    
    # Storage metrics
    storage_stats = await metrics_collector.collect_realtime_stats()
    if storage_stats:
        health_status["services"]["storage"] = {
            "status": "healthy",
            "disk_usage_percent": storage_stats["system"]["disk"]["percent"],
            "temp_files": await metrics_collector._calculate_directory_stats(settings.temp_dir)[1]
        }
    
    return health_status