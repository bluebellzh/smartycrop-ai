"""
Webhook notification tasks
"""
import httpx
import structlog
from datetime import datetime
from typing import Dict, Any
from celery import Task

from worker.celery_app import app, async_context

logger = structlog.get_logger()


class WebhookTask(Task):
    """Base task for webhook operations"""

    autoretry_for = (httpx.HTTPError, httpx.TimeoutException)
    retry_kwargs = {"max_retries": 3, "countdown": 60}
    retry_backoff = True


@app.task(
    bind=True, base=WebhookTask, name="worker.tasks.webhook.send_webhook_notification"
)
def send_webhook_notification(self, job_id: str) -> Dict[str, Any]:
    """Send webhook notification for completed job"""
    with async_context() as loop:
        return loop.run_until_complete(_send_webhook_async(self, job_id))


async def _send_webhook_async(task: WebhookTask, job_id: str) -> Dict[str, Any]:
    """Async implementation of webhook sending"""
    from sqlalchemy.ext.asyncio import AsyncSession
    from sqlalchemy import select, update
    from app.models.database import ExtractionJob, WebhookDelivery
    from app.core.database import engine
    from app.core.config import get_settings

    settings = get_settings()

    async with AsyncSession(engine) as session:
        # Get job details
        stmt = select(ExtractionJob).where(ExtractionJob.id == job_id)
        result = await session.execute(stmt)
        job = result.scalar_one_or_none()

        if not job or not job.webhook_url:
            logger.warning("Job not found or no webhook URL", job_id=job_id)
            return {"status": "skipped", "reason": "no_webhook_url"}

        # Prepare webhook payload
        payload = {
            "event": "extraction.completed",
            "job_id": str(job.id),
            "status": job.status.value,
            "created_at": job.created_at.isoformat(),
            "completed_at": job.completed_at.isoformat() if job.completed_at else None,
            "processing_time_ms": job.processing_time_ms,
            "result_data": job.result_data,
            "error_message": job.error_message,
            "metadata": job.user_metadata,
        }

        # Create webhook delivery record
        delivery = WebhookDelivery(
            job_id=job.id,
            url=job.webhook_url,
            payload=payload,
            attempt=task.request.retries + 1,
        )
        session.add(delivery)
        await session.flush()

        delivery_start = datetime.utcnow()

        try:
            # Send webhook
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    job.webhook_url,
                    json=payload,
                    headers={
                        "Content-Type": "application/json",
                        "X-Icon-Extractor-Event": "extraction.completed",
                        "X-Icon-Extractor-Signature": generate_webhook_signature(
                            payload, settings.secret_key
                        ),
                    },
                )
                response.raise_for_status()

                # Update delivery record
                delivery.status_code = response.status_code
                delivery.response_body = response.text[:1000]  # Limit response size
                delivery.success = True
                delivery.delivered_at = datetime.utcnow()

                # Update job webhook status
                stmt = (
                    update(ExtractionJob)
                    .where(ExtractionJob.id == job_id)
                    .values(
                        webhook_delivered=True,
                        webhook_attempts=task.request.retries + 1,
                        webhook_last_attempt=datetime.utcnow(),
                    )
                )
                await session.execute(stmt)

                await session.commit()

                logger.info(
                    "Webhook delivered successfully",
                    job_id=job_id,
                    webhook_url=job.webhook_url,
                    status_code=response.status_code,
                    attempt=task.request.retries + 1,
                )

                return {
                    "status": "delivered",
                    "status_code": response.status_code,
                    "attempt": task.request.retries + 1,
                }

        except Exception as e:
            # Log failure
            delivery.status_code = (
                getattr(e, "response", {}).get("status_code")
                if hasattr(e, "response")
                else None
            )
            delivery.response_body = str(e)[:1000]
            delivery.success = False

            # Update job webhook attempts
            stmt = (
                update(ExtractionJob)
                .where(ExtractionJob.id == job_id)
                .values(
                    webhook_attempts=task.request.retries + 1,
                    webhook_last_attempt=datetime.utcnow(),
                )
            )
            await session.execute(stmt)

            await session.commit()

            logger.error(
                "Webhook delivery failed",
                job_id=job_id,
                webhook_url=job.webhook_url,
                error=str(e),
                attempt=task.request.retries + 1,
                exc_info=True,
            )

            # Re-raise to trigger retry
            raise


def generate_webhook_signature(payload: Dict[str, Any], secret: str) -> str:
    """Generate HMAC signature for webhook payload"""
    import hmac
    import hashlib
    import json

    payload_bytes = json.dumps(payload, sort_keys=True).encode()
    signature = hmac.new(secret.encode(), payload_bytes, hashlib.sha256).hexdigest()

    return f"sha256={signature}"
