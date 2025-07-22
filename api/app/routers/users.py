"""
User management endpoints
"""
from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, and_
from sqlalchemy.orm import selectinload
import structlog

from app.core.auth import (
    get_current_user,
    generate_api_key,
    hash_api_key,
    create_user_tokens
)
from app.core.dependencies import get_db
from app.models.database import (
    User, Subscription, PointsTransaction, Payment, 
    ApiKey, UserApiKey, ExtractionJob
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
    ApiKeyCreateRequest,
    ApiKeyResponse,
    ApiKeyCreateResponse,
    UserUsageStats
)

logger = structlog.get_logger()
router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserProfileResponse)
async def get_user_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current user profile with subscription and usage stats"""
    # Load subscription if exists
    subscription = None
    if current_user.subscription_id:
        stmt = select(Subscription).where(
            Subscription.id == current_user.subscription_id,
            Subscription.status == "active"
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
    start_of_month = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    month_stmt = select(func.count(ExtractionJob.id)).where(
        and_(
            ExtractionJob.user_id == current_user.id,
            ExtractionJob.created_at >= start_of_month
        )
    )
    month_result = await db.execute(month_stmt)
    extractions_this_month = month_result.scalar() or 0
    
    # Points used
    points_stmt = select(func.sum(PointsTransaction.amount)).where(
        and_(
            PointsTransaction.user_id == current_user.id,
            PointsTransaction.type == "usage",
            PointsTransaction.amount < 0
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
            PointsTransaction.created_at >= start_of_month
        )
    )
    month_points_result = await db.execute(month_points_stmt)
    points_used_this_month = abs(month_points_result.scalar() or 0)
    
    # Watermarked extractions
    watermarked_stmt = select(func.count(ExtractionJob.id)).where(
        and_(
            ExtractionJob.user_id == current_user.id,
            ExtractionJob.is_watermarked == True
        )
    )
    watermarked_result = await db.execute(watermarked_stmt)
    watermarked_extractions = watermarked_result.scalar() or 0
    
    usage_stats = UserUsageStats(
        total_extractions=total_extractions,
        points_used=total_points_used,
        extractions_this_month=extractions_this_month,
        points_used_this_month=points_used_this_month,
        watermarked_extractions=watermarked_extractions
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
        usage_stats=usage_stats
    )


@router.patch("/me", response_model=UserProfileResponse)
async def update_user_profile(
    update_data: UserUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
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
    offset: int = 0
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
                created_at=t.created_at
            )
            for t in transactions
        ]
    )


@router.get("/me/subscription", response_model=Optional[SubscriptionResponse])
async def get_user_subscription(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current subscription details"""
    if not current_user.subscription_id:
        return None
    
    stmt = select(Subscription).where(
        Subscription.id == current_user.subscription_id
    )
    result = await db.execute(stmt)
    subscription = result.scalar_one_or_none()
    
    if not subscription:
        return None
    
    return SubscriptionResponse(
        id=str(subscription.id),
        plan_id=subscription.plan_id,
        status=subscription.status,
        points_per_period=subscription.points_per_period,
        points_remaining=subscription.points_remaining,
        current_period_start=subscription.current_period_start,
        current_period_end=subscription.current_period_end,
        cancelled_at=subscription.cancelled_at
    )


@router.get("/me/payments", response_model=PaymentHistoryResponse)
async def get_payment_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    limit: int = 20,
    offset: int = 0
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
    total_stmt = (
        select(func.sum(Payment.amount))
        .where(
            and_(
                Payment.user_id == current_user.id,
                Payment.status == "completed"
            )
        )
    )
    total_result = await db.execute(total_stmt)
    total_spent = total_result.scalar() or 0
    
    return PaymentHistoryResponse(
        payments=[
            PaymentResponse(
                id=str(p.id),
                type=p.type,
                amount=p.amount,
                currency=p.currency,
                status=p.status,
                product_type=p.product_type,
                created_at=p.created_at,
                completed_at=p.completed_at
            )
            for p in payments
        ],
        total_spent=total_spent,
        currency="USD"
    )


@router.get("/me/api-keys", response_model=List[ApiKeyResponse])
async def list_user_api_keys(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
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
            and_(
                UserApiKey.user_id == current_user.id,
                UserApiKey.api_key_id == key.id
            )
        )
        perm_result = await db.execute(perm_stmt)
        user_api_key = perm_result.scalar_one()
        
        responses.append(ApiKeyResponse(
            id=str(key.id),
            name=key.name,
            created_at=key.created_at,
            last_used_at=key.last_used_at,
            rate_limit=key.rate_limit,
            is_active=key.is_active,
            permissions=user_api_key.permissions
        ))
    
    return responses


@router.post("/me/api-keys", response_model=ApiKeyCreateResponse)
async def create_user_api_key(
    request: ApiKeyCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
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
        is_active=True
    )
    db.add(new_key)
    await db.flush()
    
    # Link to user
    user_api_key = UserApiKey(
        user_id=current_user.id,
        api_key_id=new_key.id,
        permissions=request.permissions,
        is_primary=False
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
            permissions=request.permissions
        )
    )


@router.delete("/me/api-keys/{key_id}")
async def delete_api_key(
    key_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete an API key"""
    # Verify ownership
    stmt = select(UserApiKey).where(
        and_(
            UserApiKey.user_id == current_user.id,
            UserApiKey.api_key_id == key_id
        )
    )
    result = await db.execute(stmt)
    user_api_key = result.scalar_one_or_none()
    
    if not user_api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    # Deactivate the key instead of deleting
    update_stmt = (
        update(ApiKey)
        .where(ApiKey.id == key_id)
        .values(is_active=False)
    )
    await db.execute(update_stmt)
    await db.commit()
    
    return {"message": "API key deleted successfully"}


@router.get("/me/usage", response_model=UserUsageStats)
async def get_usage_statistics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
):
    """Get detailed usage statistics"""
    # Default to current month if no dates provided
    if not start_date:
        start_date = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    if not end_date:
        end_date = datetime.utcnow()
    
    # Build base query conditions
    base_conditions = [ExtractionJob.user_id == current_user.id]
    date_conditions = [
        ExtractionJob.user_id == current_user.id,
        ExtractionJob.created_at >= start_date,
        ExtractionJob.created_at <= end_date
    ]
    
    # Total extractions
    total_stmt = select(func.count(ExtractionJob.id)).where(and_(*base_conditions))
    total_result = await db.execute(total_stmt)
    total_extractions = total_result.scalar() or 0
    
    # Period extractions
    period_stmt = select(func.count(ExtractionJob.id)).where(and_(*date_conditions))
    period_result = await db.execute(period_stmt)
    period_extractions = period_result.scalar() or 0
    
    # Total points used
    points_stmt = select(func.sum(PointsTransaction.amount)).where(
        and_(
            PointsTransaction.user_id == current_user.id,
            PointsTransaction.type == "usage",
            PointsTransaction.amount < 0
        )
    )
    points_result = await db.execute(points_stmt)
    total_points_used = abs(points_result.scalar() or 0)
    
    # Period points used
    period_points_stmt = select(func.sum(PointsTransaction.amount)).where(
        and_(
            PointsTransaction.user_id == current_user.id,
            PointsTransaction.type == "usage",
            PointsTransaction.amount < 0,
            PointsTransaction.created_at >= start_date,
            PointsTransaction.created_at <= end_date
        )
    )
    period_points_result = await db.execute(period_points_stmt)
    period_points_used = abs(period_points_result.scalar() or 0)
    
    # Watermarked extractions
    watermarked_stmt = select(func.count(ExtractionJob.id)).where(
        and_(
            ExtractionJob.user_id == current_user.id,
            ExtractionJob.is_watermarked == True
        )
    )
    watermarked_result = await db.execute(watermarked_stmt)
    watermarked_extractions = watermarked_result.scalar() or 0
    
    return UserUsageStats(
        total_extractions=total_extractions,
        points_used=total_points_used,
        extractions_this_month=period_extractions,
        points_used_this_month=period_points_used,
        watermarked_extractions=watermarked_extractions
    )


@router.post("/me/delete")
async def delete_user_account(
    request: UserDeleteRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete user account (soft delete)"""
    if request.confirmation != "DELETE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid confirmation"
        )
    
    # Cancel any active subscriptions
    if current_user.subscription_id:
        cancel_stmt = (
            update(Subscription)
            .where(Subscription.id == current_user.subscription_id)
            .values(
                status="cancelled",
                cancelled_at=datetime.utcnow()
            )
        )
        await db.execute(cancel_stmt)
    
    # Soft delete user
    update_stmt = (
        update(User)
        .where(User.id == current_user.id)
        .values(
            status="deleted",
            deleted_at=datetime.utcnow()
        )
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