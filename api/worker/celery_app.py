"""
Celery application configuration
"""
from celery import Celery
from celery.signals import task_prerun, task_postrun, task_failure
import structlog
from contextlib import contextmanager
import asyncio

from app.core.config import get_settings

settings = get_settings()
logger = structlog.get_logger()

# Create Celery app
celery_app = Celery(
    "icon_extractor",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "worker.tasks.extraction",
        "worker.tasks.webhook",
        "worker.tasks.cleanup",
    ],
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    # Task execution limits
    task_time_limit=settings.celery_task_time_limit,
    task_soft_time_limit=settings.celery_task_soft_time_limit,
    # Result backend settings
    result_expires=3600,  # 1 hour
    result_persistent=True,
    # Worker settings
    worker_prefetch_multiplier=4,
    worker_max_tasks_per_child=1000,
    worker_disable_rate_limits=False,
    # Task routing
    task_routes={
        "worker.tasks.extraction.*": {"queue": "extraction"},
        "worker.tasks.webhook.*": {"queue": "webhook"},
        "worker.tasks.cleanup.*": {"queue": "cleanup"},
    },
    # Beat schedule for periodic tasks
    beat_schedule={
        "cleanup-expired-jobs": {
            "task": "worker.tasks.cleanup.cleanup_expired_jobs",
            "schedule": 3600.0,  # Every hour
        },
        "update-usage-stats": {
            "task": "worker.tasks.cleanup.update_usage_stats",
            "schedule": 300.0,  # Every 5 minutes
        },
    },
)


# Signal handlers for logging
@task_prerun.connect
def task_prerun_handler(
    sender=None, task_id=None, task=None, args=None, kwargs=None, **kw
):
    """Log task start"""
    logger.info(
        "Task started", task_name=task.name, task_id=task_id, args=args, kwargs=kwargs
    )


@task_postrun.connect
def task_postrun_handler(
    sender=None,
    task_id=None,
    task=None,
    args=None,
    kwargs=None,
    retval=None,
    state=None,
    **kw
):
    """Log task completion"""
    logger.info(
        "Task completed",
        task_name=task.name,
        task_id=task_id,
        state=state,
        runtime=getattr(task.request, "runtime", None),
    )


@task_failure.connect
def task_failure_handler(
    sender=None,
    task_id=None,
    exception=None,
    args=None,
    kwargs=None,
    traceback=None,
    einfo=None,
    **kw
):
    """Log task failure"""
    logger.error(
        "Task failed",
        task_name=sender.name,
        task_id=task_id,
        exception=str(exception),
        args=args,
        kwargs=kwargs,
        exc_info=einfo.exc_info,
    )


@contextmanager
def async_context():
    """Context manager for running async code in Celery tasks"""
    loop = None
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        yield loop
    finally:
        if loop:
            loop.close()


# Export celery app
app = celery_app
