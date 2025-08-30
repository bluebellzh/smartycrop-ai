"""
User management endpoints
"""
from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, and_, text
import sqlalchemy as sa
from sqlalchemy.orm import selectinload
import structlog

from app.core.auth import (
    get_current_user,
    generate_api_key,
    hash_api_key,
    create_user_tokens,
)
from app.core.dependencies import get_db
from app.models.database import (
    User,
    Subscription,
    PointsTransaction,
    Payment,
    ApiKey,
    UserApiKey,
    ExtractionJob,
    SubscriptionStatus,
    PaymentStatus,
    StyleJob,
    JobStatus,
)
from app.models.schemas import (
    UserProfileResponse,
    UserUpdateRequest,
    UserDeleteRequest,
    PointsBalanceResponse,
    PointsTransaction as PointsTransactionSchema,
    SubscriptionResponse,
    PaymentHistoryResponse,
    PaymentResponse,
    PointsPurchaseRequest,
    SubscriptionCreateRequest,
    PaymentIntentResponse,
    ApiKeyCreateRequest,
    ApiKeyResponse,
    ApiKeyCreateResponse,
    UserUsageStats,
    PaymentStatus,
)
from app.core.stripe_config import StripeConfig
from app.core.pricing_config import pricing_config
from app.services.stripe_service import StripeService

logger = structlog.get_logger()
router = APIRouter(prefix="/users", tags=["users"])

# Initialize Stripe service
try:
    stripe_config = StripeConfig()
    stripe_service = StripeService(stripe_config)
except Exception as e:
    logger.error(f"Failed to initialize Stripe service: {str(e)}")
    stripe_service = None

def get_stripe_service() -> StripeService:
    """Get Stripe service instance"""
    if not stripe_service:
        raise HTTPException(status_code=500, detail="Stripe service not available")
    return stripe_service


@router.get("/me", response_model=UserProfileResponse)
async def get_user_profile(
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Get current user profile with subscription and usage stats"""
    # Load subscription if exists
    subscription = None
    if current_user.subscription_id:
        stmt = select(Subscription).where(
            Subscription.id == current_user.subscription_id,
            Subscription.status == SubscriptionStatus.ACTIVE,
        )
        result = await db.execute(stmt)
        subscription = result.scalar_one_or_none()

    # Calculate usage stats
    # Total extractions
    total_stmt = select(func.count(ExtractionJob.id)).where(
        ExtractionJob.user_id == current_user.id
    )
    total_result = await db.execute(total_stmt)
    total_extractions = total_result.scalar() or 0

    # This month's extractions
    start_of_month = datetime.utcnow().replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    )
    month_stmt = select(func.count(ExtractionJob.id)).where(
        and_(
            ExtractionJob.user_id == current_user.id,
            ExtractionJob.created_at >= start_of_month,
        )
    )
    month_result = await db.execute(month_stmt)
    extractions_this_month = month_result.scalar() or 0

    # Points used
    points_stmt = select(func.sum(PointsTransaction.amount)).where(
        and_(
            PointsTransaction.user_id == current_user.id,
            PointsTransaction.type == "usage",
            PointsTransaction.amount < 0,
        )
    )
    points_result = await db.execute(points_stmt)
    total_points_used = abs(points_result.scalar() or 0)

    # Points used this month
    month_points_stmt = select(func.sum(PointsTransaction.amount)).where(
        and_(
            PointsTransaction.user_id == current_user.id,
            PointsTransaction.type == "usage",
            PointsTransaction.amount < 0,
            PointsTransaction.created_at >= start_of_month,
        )
    )
    month_points_result = await db.execute(month_points_stmt)
    points_used_this_month = abs(month_points_result.scalar() or 0)

    # Watermarked extractions
    watermarked_stmt = select(func.count(ExtractionJob.id)).where(
        and_(
            ExtractionJob.user_id == current_user.id,
            ExtractionJob.is_watermarked == True,
        )
    )
    watermarked_result = await db.execute(watermarked_stmt)
    watermarked_extractions = watermarked_result.scalar() or 0

    usage_stats = UserUsageStats(
        total_extractions=total_extractions,
        points_used=total_points_used,
        extractions_this_month=extractions_this_month,
        points_used_this_month=points_used_this_month,
        watermarked_extractions=watermarked_extractions,
    )

    return UserProfileResponse(
        id=str(current_user.id),
        email=current_user.email,
        full_name=current_user.full_name,
        avatar_url=current_user.avatar_url,
        email_verified=current_user.email_verified,
        auth_provider=current_user.auth_provider,
        status=current_user.status,
        role=current_user.role,
        points_balance=current_user.points_balance,
        created_at=current_user.created_at,
        last_login_at=current_user.last_login_at,
        subscription=subscription,
        usage_stats=usage_stats,
    )


@router.patch("/me", response_model=UserProfileResponse)
async def update_user_profile(
    update_data: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update user profile"""
    # Update user fields
    if update_data.full_name is not None:
        current_user.full_name = update_data.full_name
    if update_data.avatar_url is not None:
        current_user.avatar_url = update_data.avatar_url
    if update_data.preferences is not None:
        current_user.preferences = update_data.preferences

    await db.commit()
    await db.refresh(current_user)

    # Return updated profile
    return await get_user_profile(current_user, db)


@router.get("/me/points", response_model=PointsBalanceResponse)
async def get_points_balance(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 20,
    offset: int = 0,
):
    """Get points balance and transaction history"""
    # Get recent transactions
    stmt = (
        select(PointsTransaction)
        .where(PointsTransaction.user_id == current_user.id)
        .order_by(PointsTransaction.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(stmt)
    transactions = result.scalars().all()

    return PointsBalanceResponse(
        balance=current_user.points_balance,
        transactions=[
            PointsTransactionSchema(
                id=str(t.id),
                type=t.type,
                amount=t.amount,
                balance_after=t.balance_after,
                description=t.description,
                created_at=t.created_at,
            )
            for t in transactions
        ],
    )


@router.get("/me/subscription", response_model=Optional[SubscriptionResponse])
async def get_user_subscription(
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """Get current subscription details"""
    if not current_user.subscription_id:
        return None

    stmt = select(Subscription).where(Subscription.id == current_user.subscription_id)
    result = await db.execute(stmt)
    subscription = result.scalar_one_or_none()

    if not subscription:
        return None

    return SubscriptionResponse(
        id=str(subscription.id),
        plan_id=subscription.plan_id,
        status=subscription.status.value
        if hasattr(subscription.status, "value")
        else subscription.status,
        monthly_credits=subscription.monthly_credits,
        credits_remaining=subscription.credits_remaining,
        current_period_start=subscription.current_period_start,
        current_period_end=subscription.current_period_end,
        cancelled_at=subscription.cancelled_at,
    )


@router.post("/me/subscription/cancel", response_model=SubscriptionResponse)
async def cancel_subscription(
    current_user: User = Depends(get_current_user), 
    db: AsyncSession = Depends(get_db),
    stripe_service: StripeService = Depends(get_stripe_service)
):
    """Cancel the current subscription"""
    if not current_user.subscription_id:
        raise HTTPException(status_code=404, detail="No active subscription found")
    
    stmt = select(Subscription).where(Subscription.id == current_user.subscription_id)
    result = await db.execute(stmt)
    subscription = result.scalar_one_or_none()
    
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    # Check if subscription is active (handle both string and enum)
    if hasattr(subscription.status, 'value'):
        status = subscription.status.value
    else:
        status = subscription.status
    
    if status != "active":
        raise HTTPException(status_code=400, detail="Subscription is not active")
    
    # Cancel the subscription in Stripe
    if subscription.stripe_subscription_id:
        try:
            await stripe_service.cancel_subscription(subscription.stripe_subscription_id)
        except Exception as e:
            logger.error(f"Failed to cancel Stripe subscription: {e}")
            raise HTTPException(status_code=500, detail="Failed to cancel subscription")
    
    # Update subscription status
    subscription.status = SubscriptionStatus.CANCELLED
    subscription.cancelled_at = datetime.utcnow()
    
    await db.commit()
    await db.refresh(subscription)
    
    return SubscriptionResponse(
        id=str(subscription.id),
        plan_id=subscription.plan_id,
        status=subscription.status,
        monthly_credits=subscription.monthly_credits,
        credits_remaining=subscription.credits_remaining,
        current_period_start=subscription.current_period_start,
        current_period_end=subscription.current_period_end,
        cancelled_at=subscription.cancelled_at,
    )


@router.get("/me/payments", response_model=PaymentHistoryResponse)
async def get_payment_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 20,
    offset: int = 0,
):
    """Get payment history"""
    # Get payments
    stmt = (
        select(Payment)
        .where(Payment.user_id == current_user.id)
        .order_by(Payment.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    result = await db.execute(stmt)
    payments = result.scalars().all()

    # Calculate total spent
    total_stmt = select(func.sum(func.cast(Payment.amount, sa.Float))).where(
        and_(Payment.user_id == current_user.id, Payment.status == "succeeded")
    )
    total_result = await db.execute(total_stmt)
    total_spent = float(total_result.scalar() or 0)

    return PaymentHistoryResponse(
        payments=[
            PaymentResponse(
                id=str(p.id),
                type=p.type,
                amount=float(p.amount),
                currency=p.currency,
                status=p.status.value if hasattr(p.status, "value") else p.status,
                product_type=p.product_type,
                created_at=p.created_at,
                completed_at=p.completed_at,
            )
            for p in payments
        ],
        total_spent=total_spent,
        currency="USD",
    )


@router.get("/me/api-keys", response_model=List[ApiKeyResponse])
async def list_user_api_keys(
    current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)
):
    """List user's API keys"""
    stmt = (
        select(ApiKey)
        .join(UserApiKey)
        .where(UserApiKey.user_id == current_user.id)
        .options(selectinload(ApiKey.users))
    )
    result = await db.execute(stmt)
    api_keys = result.scalars().all()

    # Get permissions for each key
    responses = []
    for key in api_keys:
        # Get permissions
        perm_stmt = select(UserApiKey).where(
            and_(UserApiKey.user_id == current_user.id, UserApiKey.api_key_id == key.id)
        )
        perm_result = await db.execute(perm_stmt)
        user_api_key = perm_result.scalar_one()

        responses.append(
            ApiKeyResponse(
                id=str(key.id),
                name=key.name,
                created_at=key.created_at,
                last_used_at=key.last_used_at,
                rate_limit=key.rate_limit,
                is_active=key.is_active,
                permissions=user_api_key.permissions,
            )
        )

    return responses


@router.post("/me/api-keys", response_model=ApiKeyCreateResponse)
async def create_user_api_key(
    request: ApiKeyCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new API key for the user"""
    # Generate new API key
    api_key = generate_api_key()
    key_hash = hash_api_key(api_key)

    # Create API key record
    new_key = ApiKey(
        key_hash=key_hash,
        name=request.name,
        rate_limit=60,  # Default rate limit
        is_active=True,
    )
    db.add(new_key)
    await db.flush()

    # Link to user
    user_api_key = UserApiKey(
        user_id=current_user.id,
        api_key_id=new_key.id,
        permissions=request.permissions,
        is_primary=False,
    )
    db.add(user_api_key)

    await db.commit()
    await db.refresh(new_key)

    return ApiKeyCreateResponse(
        api_key=api_key,  # Only returned once
        key_info=ApiKeyResponse(
            id=str(new_key.id),
            name=new_key.name,
            created_at=new_key.created_at,
            last_used_at=new_key.last_used_at,
            rate_limit=new_key.rate_limit,
            is_active=new_key.is_active,
            permissions=request.permissions,
        ),
    )


@router.delete("/me/api-keys/{key_id}")
async def delete_api_key(
    key_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete an API key"""
    # Verify ownership
    stmt = select(UserApiKey).where(
        and_(UserApiKey.user_id == current_user.id, UserApiKey.api_key_id == key_id)
    )
    result = await db.execute(stmt)
    user_api_key = result.scalar_one_or_none()

    if not user_api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="API key not found"
        )

    # Deactivate the key instead of deleting
    update_stmt = update(ApiKey).where(ApiKey.id == key_id).values(is_active=False)
    await db.execute(update_stmt)
    await db.commit()

    return {"message": "API key deleted successfully"}


@router.get("/me/usage", response_model=UserUsageStats)
async def get_usage_statistics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
):
    """Get detailed usage statistics"""
    # Default to current month if no dates provided
    if not start_date:
        start_date = datetime.utcnow().replace(
            day=1, hour=0, minute=0, second=0, microsecond=0
        )
    if not end_date:
        end_date = datetime.utcnow()

    # Build base query conditions
    base_conditions = [ExtractionJob.user_id == current_user.id]
    date_conditions = [
        ExtractionJob.user_id == current_user.id,
        ExtractionJob.created_at >= start_date,
        ExtractionJob.created_at <= end_date,
    ]

    # Total extractions
    total_stmt = select(func.count(ExtractionJob.id)).where(and_(*base_conditions))
    total_result = await db.execute(total_stmt)
    total_extractions = total_result.scalar() or 0

    # Period extractions
    period_stmt = select(func.count(ExtractionJob.id)).where(and_(*date_conditions))
    period_result = await db.execute(period_stmt)
    period_extractions = period_result.scalar() or 0

    # Total points used from PointsTransaction
    points_stmt = select(func.sum(PointsTransaction.amount)).where(
        and_(
            PointsTransaction.user_id == current_user.id,
            PointsTransaction.type == "usage",
            PointsTransaction.amount < 0,
        )
    )
    points_result = await db.execute(points_stmt)
    points_from_transactions = abs(points_result.scalar() or 0)
    
    # Total points used from StyleJobs
    style_points_stmt = select(func.sum(StyleJob.points_charged)).where(
        StyleJob.user_id == current_user.id
    )
    style_points_result = await db.execute(style_points_stmt)
    points_from_styles = style_points_result.scalar() or 0
    
    # Combine both sources
    total_points_used = points_from_transactions + points_from_styles

    # Period points used from PointsTransaction
    period_points_stmt = select(func.sum(PointsTransaction.amount)).where(
        and_(
            PointsTransaction.user_id == current_user.id,
            PointsTransaction.type == "usage",
            PointsTransaction.amount < 0,
            PointsTransaction.created_at >= start_date,
            PointsTransaction.created_at <= end_date,
        )
    )
    period_points_result = await db.execute(period_points_stmt)
    period_points_from_transactions = abs(period_points_result.scalar() or 0)
    
    # Period points used from StyleJobs
    period_style_points_stmt = select(func.sum(StyleJob.points_charged)).where(
        and_(
            StyleJob.user_id == current_user.id,
            StyleJob.created_at >= start_date,
            StyleJob.created_at <= end_date,
        )
    )
    period_style_points_result = await db.execute(period_style_points_stmt)
    period_points_from_styles = period_style_points_result.scalar() or 0
    
    # Combine both sources
    period_points_used = period_points_from_transactions + period_points_from_styles

    # Watermarked extractions
    watermarked_stmt = select(func.count(ExtractionJob.id)).where(
        and_(
            ExtractionJob.user_id == current_user.id,
            ExtractionJob.is_watermarked == True,
        )
    )
    watermarked_result = await db.execute(watermarked_stmt)
    watermarked_extractions = watermarked_result.scalar() or 0


    # Total style generations
    total_styles_stmt = select(func.count(StyleJob.id)).where(
        StyleJob.user_id == current_user.id
    )
    total_styles_result = await db.execute(total_styles_stmt)
    total_style_generations = total_styles_result.scalar() or 0

    # Style generations this month
    styles_month_stmt = select(func.count(StyleJob.id)).where(
        and_(
            StyleJob.user_id == current_user.id,
            StyleJob.created_at >= start_date,
            StyleJob.created_at <= end_date,
        )
    )
    styles_month_result = await db.execute(styles_month_stmt)
    style_generations_this_month = styles_month_result.scalar() or 0

    # Completed style generations
    completed_styles_stmt = select(func.count(StyleJob.id)).where(
        and_(
            StyleJob.user_id == current_user.id,
            text("style_jobs.status::text = 'completed'"),
        )
    )
    completed_styles_result = await db.execute(completed_styles_stmt)
    completed_styles = completed_styles_result.scalar() or 0

    # Failed style generations
    failed_styles_stmt = select(func.count(StyleJob.id)).where(
        and_(
            StyleJob.user_id == current_user.id,
            text("style_jobs.status::text = 'failed'"),
        )
    )
    failed_styles_result = await db.execute(failed_styles_stmt)
    failed_styles = failed_styles_result.scalar() or 0

    return UserUsageStats(
        total_extractions=total_extractions,
        points_used=total_points_used,
        extractions_this_month=period_extractions,
        points_used_this_month=period_points_used,
        watermarked_extractions=watermarked_extractions,
        total_style_generations=total_style_generations,
        style_generations_this_month=style_generations_this_month,
        completed_styles=completed_styles,
        failed_styles=failed_styles,
    )


@router.post("/me/delete")
async def delete_user_account(
    request: UserDeleteRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete user account (soft delete)"""
    if request.confirmation != "DELETE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid confirmation"
        )

    # Cancel any active subscriptions
    if current_user.subscription_id:
        cancel_stmt = (
            update(Subscription)
            .where(Subscription.id == current_user.subscription_id)
            .values(status="cancelled", cancelled_at=datetime.utcnow())
        )
        await db.execute(cancel_stmt)

    # Soft delete user
    update_stmt = (
        update(User)
        .where(User.id == current_user.id)
        .values(status="deleted", deleted_at=datetime.utcnow())
    )
    await db.execute(update_stmt)

    # Deactivate all API keys
    deactivate_keys_stmt = (
        update(ApiKey)
        .where(
            ApiKey.id.in_(
                select(UserApiKey.api_key_id).where(
                    UserApiKey.user_id == current_user.id
                )
            )
        )
        .values(is_active=False)
    )
    await db.execute(deactivate_keys_stmt)

    await db.commit()

    logger.info("User account deleted", user_id=str(current_user.id))

    return {"message": "Account deleted successfully"}


# Payment and Subscription Endpoints


@router.post("/me/purchase-points", response_model=PaymentIntentResponse)
async def purchase_points(
    request: PointsPurchaseRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    req: Request = None,
    idempotency_key: Optional[str] = Header(None, alias="X-Idempotency-Key"),
):
    """Create a payment intent for points purchase with Stripe integration"""
    if not stripe_service:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Payment service is not available",
        )

    # Get package mapping from configuration
    package_mapping = pricing_config.get_package_mapping()

    package_type = package_mapping.get(request.points_amount)
    if not package_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid points amount. Available options: {list(package_mapping.keys())}",
        )

    # Get expected prices from configuration
    expected_prices = pricing_config.get_price_mapping()

    amount_cents = expected_prices[package_type]

    # Get client IP and user agent for security
    client_ip = None
    user_agent = None
    if req:
        if hasattr(req.state, "client_ip"):
            client_ip = req.state.client_ip
        if hasattr(req.state, "user_agent"):
            user_agent = req.state.user_agent

    try:
        # Use the async session directly since StripeService now supports it
        result = await stripe_service.create_payment_intent(
            user=current_user,
            amount_cents=amount_cents,
            points=request.points_amount,
            package_type=package_type,
            db=db,
            client_ip=client_ip,
            user_agent=user_agent,
        )

        logger.info(
            "Stripe payment intent created",
            user_id=str(current_user.id),
            package_type=package_type,
            amount_cents=amount_cents,
        )

        return PaymentIntentResponse(
            payment_intent_id=result["stripe_payment_intent_id"],
            client_secret=result["client_secret"],
            amount=result["amount"] / 100,  # Convert cents to dollars
            currency=result["currency"],
            status="requires_payment_method",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating payment intent: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create payment intent",
        )


@router.post("/me/subscribe", response_model=PaymentIntentResponse)
async def create_subscription(
    request: SubscriptionCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a subscription payment intent using Stripe"""
    if not stripe_service:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Payment service is not available",
        )
    
    # Subscription pricing from configuration
    plan_pricing = {
        f"monthly_{pricing_config.monthly_points}": {
            "amount": float(pricing_config.monthly_price),
            "points": pricing_config.monthly_points,
            "period_days": 30
        },
        f"annual_{pricing_config.monthly_points * 12}": {
            "amount": float(pricing_config.annual_price),
            "points": pricing_config.monthly_points * 12,
            "period_days": 365
        },
    }

    if request.plan_id not in plan_pricing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid plan ID. Available plans: {list(plan_pricing.keys())}",
        )

    plan = plan_pricing[request.plan_id]

    # Check if user already has an active subscription
    existing_sub_stmt = select(Subscription).where(
        and_(
            Subscription.user_id == current_user.id,
            Subscription.status == SubscriptionStatus.ACTIVE,
        )
    )
    existing_sub = await db.execute(existing_sub_stmt)
    if existing_sub.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You already have an active subscription",
        )

    # Create Stripe payment intent for subscription
    try:
        amount_cents = int(plan["amount"] * 100)
        
        result = await stripe_service.create_payment_intent(
            user=current_user,
            amount_cents=amount_cents,
            points=plan["points"],  # Set the points for the subscription
            package_type=request.plan_id,  # Use plan_id as package_type
            db=db,
        )
        
        payment_intent_id = result["stripe_payment_intent_id"]
        client_secret = result["client_secret"]
        
        logger.info(
            "Stripe subscription payment intent created",
            user_id=str(current_user.id),
            plan_id=request.plan_id,
            amount_cents=amount_cents,
        )
        
        return PaymentIntentResponse(
            payment_intent_id=payment_intent_id,
            client_secret=client_secret,
            amount=plan["amount"],
            currency="USD",
            status="requires_payment_method",
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating subscription payment intent: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create payment intent",
        )


@router.post("/me/complete-payment/{payment_intent_id}")
async def complete_payment(
    payment_intent_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Complete a payment (mock endpoint for testing)"""
    # Find the pending payment
    # Find the payment by checking the JSON metadata
    payment_stmt = select(Payment).where(
        and_(Payment.user_id == current_user.id, Payment.status == "pending")
    )
    payments_result = await db.execute(payment_stmt)
    payments = payments_result.scalars().all()

    # Find the payment with matching payment_intent_id
    payment = None
    for p in payments:
        # Check both product_details (for subscription payments) and stripe_payment_intent_id field (for points purchases)
        if (
            p.product_details
            and p.product_details.get("payment_intent_id") == payment_intent_id
        ) or (
            hasattr(p, "stripe_payment_intent_id")
            and p.stripe_payment_intent_id == payment_intent_id
        ):
            payment = p
            break

    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found"
        )

    # Update payment as completed
    payment.status = "succeeded"
    payment.completed_at = datetime.utcnow()

    if payment.type == "points":
        # Add points to user balance
        points_to_add = (
            payment.product_details.get("points", 0) if payment.product_details else 0
        )
        current_user.points_balance += points_to_add

        # Create points transaction record
        points_transaction = PointsTransaction(
            user_id=current_user.id,
            type="purchase",
            amount=points_to_add,
            balance_after=current_user.points_balance,
            reference_type="payment",
            reference_id=payment.id,
            description=f"Purchased {points_to_add} points",
        )
        db.add(points_transaction)

    elif payment.type == "subscription":
        # Create subscription
        plan_metadata = payment.product_details or {}
        period_days = plan_metadata.get("period_days", 30)
        points_included = plan_metadata.get("points_included", 40)

        start_date = datetime.utcnow()
        end_date = start_date + timedelta(days=period_days)

        subscription = Subscription(
            user_id=current_user.id,
            plan_id=payment.product_type,
            status="active",
            monthly_credits=points_included,
            credits_remaining=points_included,
            current_period_start=start_date,
            current_period_end=end_date,
        )

        db.add(subscription)
        await db.flush()  # Get subscription ID

        # Update user subscription reference
        current_user.subscription_id = subscription.id

        # Add subscription points to user balance
        current_user.points_balance += points_included

        # Create points transaction record
        points_transaction = PointsTransaction(
            user_id=current_user.id,
            type="subscription",
            amount=points_included,
            balance_after=current_user.points_balance,
            reference_type="subscription",
            reference_id=subscription.id,
            description=f"Subscription points ({payment.product_type})",
        )
        db.add(points_transaction)

    await db.commit()

    logger.info(
        "Payment completed",
        user_id=str(current_user.id),
        payment_id=str(payment.id),
        payment_type=payment.type,
        amount=str(payment.amount),
    )

    return {"message": "Payment completed successfully", "payment_id": str(payment.id)}
