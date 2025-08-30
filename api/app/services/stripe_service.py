"""Stripe payment service with comprehensive security"""
import stripe
import logging
from typing import Dict, Optional, Any, List
from datetime import datetime, timedelta
import hashlib
import hmac
import json
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from ..core.stripe_config import StripeConfig
from ..core.pricing_config import pricing_config
from ..models.database import (
    Payment,
    Subscription,
    PointsTransaction,
    User,
    PaymentStatus,
)
from ..models.schemas import SubscriptionStatus

logger = logging.getLogger(__name__)


class StripeService:
    """Secure Stripe payment service implementation"""

    def __init__(self, config: StripeConfig):
        self.config = config
        stripe.api_key = config.stripe_secret_key
        stripe.api_version = config.stripe_api_version
        self._security_logger = self._setup_security_logger()

    def _setup_security_logger(self):
        """Setup dedicated security logger for payment events"""
        security_logger = logging.getLogger("payment_security")
        if not security_logger.handlers:
            handler = logging.FileHandler("payment_security.log")
            handler.setFormatter(
                logging.Formatter(
                    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
                )
            )
            security_logger.addHandler(handler)
            security_logger.setLevel(logging.INFO)
        return security_logger

    def _generate_idempotency_key(self, user_id: Any, action: str) -> str:
        """Generate idempotency key for Stripe operations"""
        timestamp = int(datetime.utcnow().timestamp())
        raw = f"{str(user_id)}:{action}:{timestamp}"
        return hashlib.sha256(raw.encode()).hexdigest()

    def _log_payment_event(
        self, event_type: str, user_id: Any, details: Dict[str, Any]
    ) -> None:
        """Log payment events for security audit"""
        self._security_logger.info(
            json.dumps(
                {
                    "event": event_type,
                    "user_id": str(user_id),
                    "timestamp": datetime.utcnow().isoformat(),
                    "details": details,
                }
            )
        )

    async def create_or_get_customer(self, user: User, db: AsyncSession) -> str:
        """Create or retrieve Stripe customer with security checks"""
        try:
            # Check if user already has stripe_customer_id
            if user.stripe_customer_id:
                # Verify customer still exists in Stripe
                try:
                    customer = stripe.Customer.retrieve(user.stripe_customer_id)
                    # Check if customer exists and is not deleted
                    if hasattr(customer, "deleted") and customer.deleted:
                        logger.warning(
                            f"Customer {user.stripe_customer_id} is deleted for user {user.id}"
                        )
                        # Clear the deleted customer ID
                        user.stripe_customer_id = None
                        await db.commit()
                    else:
                        return customer.id
                except stripe.error.InvalidRequestError as e:
                    logger.warning(f"Invalid customer ID for user {user.id}: {str(e)}")
                    # Clear invalid customer ID
                    user.stripe_customer_id = None
                    await db.commit()
                except Exception as e:
                    logger.warning(
                        f"Error retrieving customer for user {user.id}: {str(e)}"
                    )

            # Create new customer with metadata for security tracking
            customer = stripe.Customer.create(
                email=user.email,
                name=user.full_name
                or user.email,  # Use full_name if available, otherwise email
                metadata={
                    "user_id": str(user.id),
                    "created_at": datetime.utcnow().isoformat(),
                    "environment": "production"
                    if self.config.is_production
                    else "test",
                },
                idempotency_key=self._generate_idempotency_key(
                    user.id, "create_customer"
                ),
            )

            # Update user with customer ID
            user.stripe_customer_id = customer.id
            await db.commit()

            self._log_payment_event(
                "customer_created", user.id, {"stripe_customer_id": customer.id}
            )

            logger.info(f"Created Stripe customer {customer.id} for user {user.id}")
            return customer.id

        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating customer: {str(e)}")
            self._log_payment_event(
                "customer_creation_failed", user.id, {"error": str(e)}
            )
            raise HTTPException(status_code=400, detail="Failed to create customer")

    async def create_payment_intent(
        self,
        user: User,
        amount_cents: int,
        points: int,
        package_type: str,
        db: AsyncSession,
        client_ip: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create payment intent with comprehensive security"""
        try:
            # Validate amount matches expected package price from configuration
            expected_prices = pricing_config.get_price_mapping()

            if package_type not in expected_prices:
                self._log_payment_event(
                    "invalid_package_type", user.id, {"package_type": package_type}
                )
                raise HTTPException(status_code=400, detail="Invalid package type")

            if amount_cents != expected_prices[package_type]:
                self._log_payment_event(
                    "price_manipulation_attempt",
                    user.id,
                    {
                        "expected": expected_prices[package_type],
                        "received": amount_cents,
                        "package_type": package_type,
                    },
                )
                raise HTTPException(status_code=400, detail="Invalid price")

            # Check for velocity/fraud patterns
            recent_attempts = await self._check_velocity_limits(user.id, db)
            if recent_attempts > 10:  # More than 10 attempts in last hour
                self._log_payment_event(
                    "velocity_limit_exceeded", user.id, {"attempts": recent_attempts}
                )
                raise HTTPException(status_code=429, detail="Too many payment attempts")

            # Get or create customer
            customer_id = await self.create_or_get_customer(user, db)

            # Determine payment type based on package_type
            is_subscription = package_type.startswith("monthly_") or package_type.startswith("annual_")
            payment_type = "subscription" if is_subscription else "points"
            
            # Create payment record first (for audit trail)
            payment = Payment(
                user_id=user.id,
                type=payment_type,
                amount=amount_cents / 100,  # Store as decimal
                currency="usd",
                status=PaymentStatus.PENDING,
                product_type=package_type,
                product_details={
                    "package": package_type,
                    "points": points,
                    "points_included": points if is_subscription else 0,
                    "period_days": 365 if package_type.startswith("annual_") else 30 if package_type.startswith("monthly_") else 0,
                    "request_timestamp": datetime.utcnow().isoformat(),
                    "client_ip": client_ip,
                    "user_agent": user_agent,
                    "payment_intent_id": None,  # Will be set after creating intent
                },
            )
            db.add(payment)
            await db.commit()

            # Get Stripe price ID
            price_id = self.config.get_price_id_for_package(package_type)

            # Create payment intent with security metadata
            intent_params = {
                "amount": amount_cents,
                "currency": "usd",
                "customer": customer_id,
                "metadata": {
                    "user_id": str(user.id),
                    "payment_id": str(payment.id),
                    "package_type": package_type,
                    "points": str(points),
                    "timestamp": datetime.utcnow().isoformat(),
                    "environment": "production"
                    if self.config.is_production
                    else "test",
                },
                # Security: Require 3D Secure for European cards
                "payment_method_options": {
                    "card": {"request_three_d_secure": "automatic"}
                },
                # Prevent duplicate charges
                "idempotency_key": self._generate_idempotency_key(
                    user.id, f"payment_{str(payment.id)}"
                ),
                # Automatic confirmation disabled for security review
                "confirm": False,
                # Statement descriptor
                "statement_descriptor": "ICONEXTRACT PTS",
                "statement_descriptor_suffix": package_type.upper()[:7],
            }

            # Add price ID if configured
            if price_id:
                intent_params["metadata"]["price_id"] = price_id

            intent = stripe.PaymentIntent.create(**intent_params)

            # Update payment with Stripe ID
            payment.stripe_payment_intent_id = intent.id
            # Also update the product_details with the payment_intent_id
            if payment.product_details:
                payment.product_details["payment_intent_id"] = intent.id
            await db.commit()

            self._log_payment_event(
                "payment_intent_created",
                user.id,
                {
                    "payment_id": str(payment.id),
                    "stripe_payment_intent_id": intent.id,
                    "amount": amount_cents,
                    "package_type": package_type,
                },
            )

            logger.info(f"Created payment intent {intent.id} for user {user.id}")

            return {
                "client_secret": intent.client_secret,
                "payment_id": str(payment.id),
                "stripe_payment_intent_id": intent.id,
                "amount": amount_cents,
                "currency": "usd",
            }

        except HTTPException:
            raise
        except stripe.error.CardError as e:
            # Card was declined
            self._log_payment_event("card_declined", user.id, {"error": str(e)})
            raise HTTPException(status_code=400, detail="Card was declined")
        except stripe.error.RateLimitError as e:
            # Too many requests to Stripe
            logger.error(f"Stripe rate limit: {str(e)}")
            raise HTTPException(status_code=429, detail="Too many requests")
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error: {str(e)}")
            self._log_payment_event("payment_intent_failed", user.id, {"error": str(e)})
            raise HTTPException(status_code=400, detail="Payment processing failed")

    async def _check_velocity_limits(self, user_id: int, db: AsyncSession) -> int:
        """Check payment velocity for fraud prevention"""
        # Count payment attempts in last hour
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        stmt = select(func.count(Payment.id)).where(
            Payment.user_id == user_id, Payment.created_at >= one_hour_ago
        )
        result = await db.execute(stmt)
        return result.scalar() or 0

    async def verify_webhook_signature(
        self, payload: bytes, signature: str
    ) -> Dict[str, Any]:
        """Verify webhook signature for security"""
        try:
            event = stripe.Webhook.construct_event(
                payload,
                signature,
                self.config.stripe_webhook_secret,
                tolerance=self.config.stripe_webhook_tolerance,
            )

            # Log webhook receipt
            self._security_logger.info(
                json.dumps(
                    {
                        "event": "webhook_received",
                        "type": event["type"],
                        "id": event["id"],
                        "timestamp": datetime.utcnow().isoformat(),
                    }
                )
            )

            return event
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Invalid webhook signature: {str(e)}")
            self._security_logger.warning(
                json.dumps(
                    {
                        "event": "webhook_signature_invalid",
                        "error": str(e),
                        "timestamp": datetime.utcnow().isoformat(),
                    }
                )
            )
            raise HTTPException(status_code=400, detail="Invalid signature")
        except Exception as e:
            logger.error(f"Webhook error: {str(e)}")
            raise HTTPException(status_code=400, detail="Webhook processing failed")

    async def handle_payment_success(
        self, payment_intent_id: str, stripe_event_id: str, db: AsyncSession
    ) -> None:
        """Handle successful payment with transaction integrity"""
        try:
            # Check for duplicate webhook processing
            result = await db.execute(
                select(Payment).where(Payment.stripe_event_id == stripe_event_id)
            )
            existing = result.scalar_one_or_none()
            if existing:
                logger.info(f"Webhook {stripe_event_id} already processed")
                return

            # Retrieve payment from database
            result = await db.execute(
                select(Payment).where(
                    Payment.stripe_payment_intent_id == payment_intent_id
                )
            )
            payment = result.scalar_one_or_none()

            if not payment:
                logger.error(f"Payment not found for intent {payment_intent_id}")
                self._log_payment_event(
                    "payment_not_found", 0, {"payment_intent_id": payment_intent_id}
                )
                return

            # Prevent double processing
            if payment.status == PaymentStatus.SUCCEEDED:
                logger.info(f"Payment {str(payment.id)} already processed")
                return

            # Verify payment intent in Stripe
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            if intent.status != "succeeded":
                logger.error(f"Payment intent {payment_intent_id} not succeeded")
                return

            # Verify amount matches
            if intent.amount != int(payment.amount * 100):
                self._log_payment_event(
                    "amount_mismatch",
                    payment.user_id,
                    {"expected": int(payment.amount * 100), "received": intent.amount},
                )
                raise ValueError("Payment amount mismatch")

            # Start transaction for atomic updates
            try:
                # Update payment status
                payment.status = PaymentStatus.SUCCEEDED
                payment.completed_at = datetime.utcnow()
                payment.stripe_event_id = stripe_event_id

                # Add points to user
                points = payment.product_details.get("points", 0)
                # Fetch user to ensure we have the latest data
                result = await db.execute(
                    select(User).where(User.id == payment.user_id)
                )
                user = result.scalar_one()
                old_balance = user.points_balance
                user.points_balance += points

                # Create points transaction for audit
                points_tx = PointsTransaction(
                    user_id=user.id,
                    type="purchase",
                    amount=points,  # Use amount instead of points
                    description=f"Purchased {points} points - {payment.product_details.get('package', 'unknown')} package",
                    reference_type="payment",
                    reference_id=payment.id,  # Use UUID directly, not string
                    balance_before=old_balance,
                    balance_after=user.points_balance,
                    payment_amount=payment.amount,
                    currency=payment.currency.lower(),
                    stripe_payment_intent_id=payment_intent_id,
                    transaction_metadata={
                        "package_type": payment.product_details.get("package"),
                        "stripe_event_id": stripe_event_id,
                    },
                )
                db.add(points_tx)

                await db.commit()

                self._log_payment_event(
                    "payment_succeeded",
                    user.id,
                    {
                        "payment_id": str(payment.id),
                        "points_added": points,
                        "new_balance": user.points_balance,
                    },
                )

                logger.info(
                    f"Successfully processed payment {str(payment.id)} for user {str(user.id)}"
                )

            except Exception as e:
                await db.rollback()
                logger.error(f"Error processing payment: {str(e)}")
                self._log_payment_event(
                    "payment_processing_error",
                    payment.user_id,
                    {"error": str(e), "payment_id": str(payment.id)},
                )
                raise

        except Exception as e:
            logger.error(f"Error handling payment success: {str(e)}")
            raise

    async def handle_payment_failure(
        self,
        payment_intent_id: str,
        stripe_event_id: str,
        failure_reason: str,
        db: AsyncSession,
    ) -> None:
        """Handle failed payment"""
        try:
            result = await db.execute(
                select(Payment).where(
                    Payment.stripe_payment_intent_id == payment_intent_id
                )
            )
            payment = result.scalar_one_or_none()

            if not payment:
                logger.error(f"Payment not found for failed intent {payment_intent_id}")
                return

            # Update payment status
            payment.status = PaymentStatus.FAILED
            payment.stripe_event_id = stripe_event_id
            payment.metadata = payment.metadata or {}
            payment.metadata["failure_reason"] = failure_reason
            payment.metadata["failed_at"] = datetime.utcnow().isoformat()

            await db.commit()

            self._log_payment_event(
                "payment_failed",
                payment.user_id,
                {"payment_id": str(payment.id), "reason": failure_reason},
            )

        except Exception as e:
            logger.error(f"Error handling payment failure: {str(e)}")
            await db.rollback()

    async def create_subscription(
        self,
        user: User,
        plan_type: str,  # "monthly" or "annual"
        db: AsyncSession,
        payment_method_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create a subscription with security checks"""
        try:
            # Validate plan type
            if plan_type not in ["monthly", "annual"]:
                raise HTTPException(status_code=400, detail="Invalid plan type")

            # Get price ID for plan
            price_id = self.config.get_price_id_for_package(plan_type)
            if not price_id:
                raise HTTPException(status_code=400, detail="Plan not configured")

            # Get or create customer
            customer_id = await self.create_or_get_customer(user, db)

            # Attach payment method if provided
            if payment_method_id:
                stripe.PaymentMethod.attach(payment_method_id, customer=customer_id)
                # Set as default payment method
                stripe.Customer.modify(
                    customer_id,
                    invoice_settings={"default_payment_method": payment_method_id},
                )

            # Create subscription
            subscription_params = {
                "customer": customer_id,
                "items": [{"price": price_id}],
                "payment_behavior": "default_incomplete",
                "payment_settings": {"save_default_payment_method": "on_subscription"},
                "expand": ["latest_invoice.payment_intent"],
                "metadata": {
                    "user_id": str(user.id),
                    "plan_type": plan_type,
                    "created_at": datetime.utcnow().isoformat(),
                },
            }

            stripe_subscription = stripe.Subscription.create(**subscription_params)

            # Create database subscription record
            monthly_credits = 40 if plan_type == "monthly" else 400
            subscription = Subscription(
                user_id=user.id,
                stripe_subscription_id=stripe_subscription.id,
                stripe_customer_id=customer_id,
                status=SubscriptionStatus.PENDING,
                plan_id=f"{plan_type}_{monthly_credits}",
                monthly_credits=monthly_credits,
                credits_remaining=0,  # Will be set on activation
                current_period_start=datetime.fromtimestamp(
                    stripe_subscription.current_period_start
                ),
                current_period_end=datetime.fromtimestamp(
                    stripe_subscription.current_period_end
                ),
            )
            db.add(subscription)
            db.commit()

            self._log_payment_event(
                "subscription_created",
                user.id,
                {
                    "subscription_id": subscription.id,
                    "plan_type": plan_type,
                    "stripe_subscription_id": stripe_subscription.id,
                },
            )

            # Return client secret for payment confirmation
            return {
                "subscription_id": subscription.id,
                "client_secret": stripe_subscription.latest_invoice.payment_intent.client_secret,
                "status": stripe_subscription.status,
            }

        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating subscription: {str(e)}")
            raise HTTPException(status_code=400, detail="Failed to create subscription")

    async def cancel_subscription(
        self,
        subscription_id: int,
        user_id: int,
        db: AsyncSession,
        at_period_end: bool = True,
    ) -> None:
        """Cancel a subscription with security verification"""
        try:
            # Get subscription and verify ownership
            stmt = select(Subscription).where(
                Subscription.id == subscription_id,
                Subscription.user_id == user_id,
                Subscription.status == SubscriptionStatus.ACTIVE,
            )
            result = await db.execute(stmt)
            subscription = result.scalar_one_or_none()

            if not subscription:
                raise HTTPException(
                    status_code=404, detail="Active subscription not found"
                )

            # Cancel in Stripe
            stripe_sub = stripe.Subscription.modify(
                subscription.stripe_subscription_id, cancel_at_period_end=at_period_end
            )

            # Update database
            if at_period_end:
                subscription.status = SubscriptionStatus.PENDING_CANCELLATION
            else:
                subscription.status = SubscriptionStatus.CANCELLED
                subscription.cancelled_at = datetime.utcnow()

            db.commit()

            self._log_payment_event(
                "subscription_cancelled",
                user_id,
                {"subscription_id": subscription_id, "at_period_end": at_period_end},
            )

        except stripe.error.StripeError as e:
            logger.error(f"Error cancelling subscription: {str(e)}")
            raise HTTPException(status_code=400, detail="Failed to cancel subscription")

    async def list_payment_methods(self, user: User) -> List[Dict[str, Any]]:
        """List user's payment methods"""
        try:
            if not user.stripe_customer_id:
                return []

            payment_methods = stripe.PaymentMethod.list(
                customer=user.stripe_customer_id, type="card"
            )

            return [
                {
                    "id": pm.id,
                    "type": pm.type,
                    "card": {
                        "brand": pm.card.brand,
                        "last4": pm.card.last4,
                        "exp_month": pm.card.exp_month,
                        "exp_year": pm.card.exp_year,
                    },
                    "created": pm.created,
                }
                for pm in payment_methods.data
            ]

        except stripe.error.StripeError as e:
            logger.error(f"Error listing payment methods: {str(e)}")
            return []
