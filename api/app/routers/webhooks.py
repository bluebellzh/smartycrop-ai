"""
Webhook endpoints for external services
"""
from fastapi import APIRouter, Request, Header, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session
import structlog

from app.core.dependencies import get_db
from app.core.stripe_config import StripeConfig
from app.services.stripe_service import StripeService

logger = structlog.get_logger()
router = APIRouter(prefix="/webhooks", tags=["webhooks"])

# Initialize Stripe service
try:
    stripe_config = StripeConfig()
    stripe_service = StripeService(stripe_config)
except Exception as e:
    logger.error(f"Failed to initialize Stripe service: {str(e)}")
    stripe_service = None


@router.post("/stripe")
async def stripe_webhook(
    request: Request,
    stripe_signature: str = Header(None),
    db: AsyncSession = Depends(get_db)
):
    """Handle Stripe webhooks with signature verification"""
    if not stripe_service:
        raise HTTPException(status_code=503, detail="Stripe service unavailable")
    
    # Security: Verify webhook comes from Stripe
    if not stripe_signature:
        logger.warning("Stripe webhook received without signature")
        raise HTTPException(status_code=400, detail="Missing signature")
    
    # Get raw body for signature verification
    body = await request.body()
    
    try:
        # Verify signature and get event
        event = await stripe_service.verify_webhook_signature(body, stripe_signature)
        
        # Log event for audit trail
        logger.info(
            "Stripe webhook received",
            event_type=event["type"],
            event_id=event["id"]
        )
        
        # Convert AsyncSession to sync Session for Stripe service
        sync_db = Session(bind=db.bind.sync_engine)
        
        try:
            # Handle different event types
            if event["type"] == "payment_intent.succeeded":
                payment_intent = event["data"]["object"]
                await stripe_service.handle_payment_success(
                    payment_intent_id=payment_intent["id"],
                    stripe_event_id=event["id"],
                    db=sync_db
                )
                
            elif event["type"] == "payment_intent.payment_failed":
                payment_intent = event["data"]["object"]
                failure_message = payment_intent.get("last_payment_error", {}).get("message", "Unknown error")
                await stripe_service.handle_payment_failure(
                    payment_intent_id=payment_intent["id"],
                    stripe_event_id=event["id"],
                    failure_reason=failure_message,
                    db=sync_db
                )
                
            elif event["type"] == "invoice.payment_succeeded":
                # Handle subscription renewal
                invoice = event["data"]["object"]
                if invoice.get("subscription"):
                    logger.info(
                        "Subscription payment succeeded",
                        subscription_id=invoice["subscription"],
                        invoice_id=invoice["id"]
                    )
                    # TODO: Add subscription renewal logic
                    
            elif event["type"] == "customer.subscription.created":
                subscription = event["data"]["object"]
                logger.info(
                    "Subscription created",
                    stripe_subscription_id=subscription["id"],
                    customer_id=subscription["customer"]
                )
                # TODO: Activate subscription in database
                
            elif event["type"] == "customer.subscription.updated":
                subscription = event["data"]["object"]
                logger.info(
                    "Subscription updated",
                    stripe_subscription_id=subscription["id"],
                    status=subscription["status"]
                )
                # TODO: Update subscription status
                
            elif event["type"] == "customer.subscription.deleted":
                subscription = event["data"]["object"]
                logger.info(
                    "Subscription cancelled",
                    stripe_subscription_id=subscription["id"]
                )
                # TODO: Cancel subscription in database
                
            else:
                logger.info(f"Unhandled webhook event type: {event['type']}")
            
            sync_db.commit()
            sync_db.close()
            
            return {"status": "success", "event_id": event["id"]}
            
        except Exception as e:
            sync_db.rollback()
            sync_db.close()
            logger.error(f"Error processing webhook: {str(e)}")
            raise HTTPException(status_code=500, detail="Webhook processing failed")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Webhook error: {str(e)}")
        raise HTTPException(status_code=400, detail="Invalid webhook")


@router.options("/stripe")
async def stripe_webhook_options():
    """CORS preflight for Stripe webhooks"""
    return {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "POST",
        "Access-Control-Allow-Headers": "Content-Type, Stripe-Signature"
    }