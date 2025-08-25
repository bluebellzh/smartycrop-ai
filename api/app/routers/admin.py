"""
Admin management endpoints
"""
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func, and_, or_, text
from sqlalchemy.orm import selectinload
import structlog

from app.core.auth import get_current_admin_user, require_admin_role
from app.core.dependencies import get_db
from app.models.database import (
    User,
    ApiKey,
    ExtractionJob,
    StyleJob,
    PointsTransaction,
    Payment,
    Subscription,
    UserApiKey,
    PaymentStatus,
    SubscriptionStatus,
)
from app.models.schemas import (
    AdminUserListResponse,
    AdminUserDetailsResponse,
    AdminUserUpdateRequest,
    AdminUserSearchRequest,
    AdminSystemStatsResponse,
    AdminDashboardResponse,
    AdminActionLogResponse,
    AdminBulkActionRequest,
    AdminBulkActionResponse,
    UserRole,
    UserStatus,
    PaymentResponse,
)
from app.models.settings import (
    SystemSettingsResponse,
    SystemSettingsUpdate,
    TestEmailRequest,
    TestEmailResponse,
)
from app.services.settings_service import settings_service
from app.services.payment_analytics import payment_analytics_service
from app.core.redis import get_redis
from app.core.celery_app import app as celery_app
from app.core.config import get_settings

logger = structlog.get_logger()
router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


async def get_system_health_status(db: AsyncSession) -> Dict[str, Any]:
    """Get real-time system health status"""
    settings = get_settings()
    health_status = {"services": {}, "last_check": datetime.utcnow()}

    # Check database
    try:
        await db.execute(text("SELECT 1"))
        health_status["services"]["database"] = {
            "status": "healthy",
            "message": "Connected",
        }
    except Exception as e:
        health_status["services"]["database"] = {
            "status": "unhealthy",
            "message": str(e),
        }

    # Check Redis
    try:
        redis = await get_redis()
        await redis.ping()

        # Get queue depths
        queue_info = {}
        for queue_name in ["celery", "default"]:
            try:
                queue_key = (
                    f"celery:{queue_name}" if queue_name != "celery" else queue_name
                )
                depth = await redis.llen(queue_key)
                queue_info[queue_name] = depth
            except:
                queue_info[queue_name] = 0

        health_status["services"]["redis"] = {
            "status": "healthy",
            "message": "Connected",
            "queue_depths": queue_info,
        }
    except Exception as e:
        health_status["services"]["redis"] = {"status": "unhealthy", "message": str(e)}

    # Check Celery workers
    try:
        # Use celery inspect to check worker status
        inspector = celery_app.control.inspect()
        stats = inspector.stats()
        active_workers = len(stats) if stats else 0

        if active_workers > 0:
            health_status["services"]["worker"] = {
                "status": "healthy",
                "message": f"{active_workers} worker(s) active",
                "workers": list(stats.keys()) if stats else [],
            }
        else:
            health_status["services"]["worker"] = {
                "status": "unhealthy",
                "message": "No active workers",
            }
    except Exception as e:
        health_status["services"]["worker"] = {
            "status": "unhealthy",
            "message": f"Failed to check workers: {str(e)}",
        }

    # Check Celery beat
    try:
        # Check if beat is scheduled
        beat_status = await redis.get("celery:beat:last_heartbeat")
        if beat_status:
            last_heartbeat = datetime.fromisoformat(
                beat_status.decode() if isinstance(beat_status, bytes) else beat_status
            )
            time_since = (datetime.utcnow() - last_heartbeat).total_seconds()
            if time_since < 120:  # Beat should heartbeat every minute
                health_status["services"]["beat"] = {
                    "status": "healthy",
                    "message": f"Last heartbeat {int(time_since)}s ago",
                }
            else:
                health_status["services"]["beat"] = {
                    "status": "unhealthy",
                    "message": f"Last heartbeat {int(time_since)}s ago",
                }
        else:
            health_status["services"]["beat"] = {
                "status": "unknown",
                "message": "No heartbeat data",
            }
    except:
        health_status["services"]["beat"] = {
            "status": "unknown",
            "message": "Unable to check beat status",
        }

    # Check Flower
    health_status["services"]["flower"] = {
        "status": "healthy",
        "message": "Monitor available at port 5555",
    }

    # Check storage
    import os

    if settings.storage_backend == "local":
        try:
            storage_path = settings.local_storage_path
            if os.path.exists(storage_path):
                # Get disk usage
                import shutil

                total, used, free = shutil.disk_usage(storage_path)
                usage_percent = (used / total) * 100

                health_status["services"]["storage"] = {
                    "status": "healthy" if usage_percent < 90 else "warning",
                    "message": f"Local storage: {usage_percent:.1f}% used",
                    "details": {
                        "total_gb": round(total / (1024**3), 2),
                        "used_gb": round(used / (1024**3), 2),
                        "free_gb": round(free / (1024**3), 2),
                    },
                }
            else:
                health_status["services"]["storage"] = {
                    "status": "unhealthy",
                    "message": "Storage path not found",
                }
        except Exception as e:
            health_status["services"]["storage"] = {
                "status": "unhealthy",
                "message": str(e),
            }
    else:
        health_status["services"]["storage"] = {
            "status": "healthy",
            "message": "S3 storage configured",
        }

    # Check Runware integration
    health_status["services"]["runware"] = {
        "status": "enabled" if settings.enable_runware_portrait else "disabled",
        "message": f"Model: {settings.runware_model}"
        if settings.enable_runware_portrait
        else "Runware portrait mode disabled",
        "api_key_configured": bool(settings.runware_api_key),
    }

    # Calculate overall health
    statuses = [s.get("status", "unknown") for s in health_status["services"].values()]
    if all(s == "healthy" for s in statuses):
        health_status["overall_status"] = "healthy"
    elif any(s == "unhealthy" for s in statuses):
        health_status["overall_status"] = "unhealthy"
    else:
        health_status["overall_status"] = "degraded"

    return health_status


@router.get("/dashboard", response_model=AdminDashboardResponse)
async def get_admin_dashboard(
    admin_user: User = Depends(require_admin_role), db: AsyncSession = Depends(get_db)
):
    """Get complete admin dashboard data"""

    # Get system statistics
    stats = await get_system_stats(db)

    # Get recent users (last 10)
    recent_users_stmt = (
        select(User)
        .where(User.status == UserStatus.ACTIVE)
        .order_by(User.created_at.desc())
        .limit(10)
    )
    recent_users_result = await db.execute(recent_users_stmt)
    recent_users = recent_users_result.scalars().all()

    # Get recent extractions (last 20)
    recent_extractions_stmt = (
        select(ExtractionJob)
        .options(selectinload(ExtractionJob.user))
        .order_by(ExtractionJob.created_at.desc())
        .limit(20)
    )
    recent_extractions_result = await db.execute(recent_extractions_stmt)
    recent_extractions = [
        {
            "id": str(job.id),
            "user_email": job.user.email if job.user else "anonymous",
            "status": job.status,
            "created_at": job.created_at,
            "processing_time": job.processing_time_ms / 1000.0
            if job.processing_time_ms
            else None,
            "is_watermarked": job.is_watermarked,
        }
        for job in recent_extractions_result.scalars().all()
    ]

    # Get recent style jobs (last 20)
    recent_style_jobs_stmt = (
        select(StyleJob)
        .options(selectinload(StyleJob.user), selectinload(StyleJob.style))
        .order_by(StyleJob.created_at.desc())
        .limit(20)
    )
    recent_style_jobs_result = await db.execute(recent_style_jobs_stmt)
    recent_style_jobs = [
        {
            "id": str(job.id),
            "user_email": job.user.email if job.user else "anonymous",
            "style_name": job.style.name if job.style else "Unknown",
            "status": job.status.value if hasattr(job.status, 'value') else job.status,
            "created_at": job.created_at,
            "processing_time": job.processing_time_ms / 1000.0
            if job.processing_time_ms
            else None,
            "points_charged": job.points_charged,
        }
        for job in recent_style_jobs_result.scalars().all()
    ]

    # Get recent payments (last 10)
    recent_payments_stmt = (
        select(Payment)
        .where(Payment.status == PaymentStatus.SUCCEEDED)
        .order_by(Payment.created_at.desc())
        .limit(10)
    )
    recent_payments_result = await db.execute(recent_payments_stmt)
    recent_payments = recent_payments_result.scalars().all()

    # Get real system health status
    system_health = await get_system_health_status(db)

    # Convert users to response format
    users_list = []
    for user in recent_users:
        # Get user stats
        extractions_count = (
            await db.scalar(
                select(func.count(ExtractionJob.id)).where(
                    ExtractionJob.user_id == user.id
                )
            )
            or 0
        )

        points_used = (
            await db.scalar(
                select(func.sum(PointsTransaction.amount)).where(
                    and_(
                        PointsTransaction.user_id == user.id,
                        PointsTransaction.amount < 0,
                    )
                )
            )
            or 0
        )

        users_list.append(
            AdminUserListResponse(
                id=str(user.id),
                email=user.email,
                full_name=user.full_name,
                role=user.role,
                status=user.status,
                auth_provider=user.auth_provider,
                points_balance=user.points_balance,
                created_at=user.created_at,
                last_login_at=user.last_login_at,
                total_extractions=extractions_count,
                total_points_used=abs(points_used),
            )
        )

    # Convert payments to response format
    payments_list = []
    for payment in recent_payments:
        payments_list.append(
            PaymentResponse(
                id=str(payment.id),
                type=payment.type,
                amount=payment.amount,
                currency=payment.currency,
                status=payment.status,
                product_type=payment.product_type,
                created_at=payment.created_at,
                completed_at=payment.completed_at,
            )
        )

    logger.info("Admin dashboard accessed", admin_user_id=str(admin_user.id))

    return AdminDashboardResponse(
        stats=stats,
        recent_users=users_list,
        recent_extractions=recent_extractions,
        recent_style_jobs=recent_style_jobs,
        recent_payments=payments_list,
        system_health=system_health,
    )


@router.get("/stats", response_model=AdminSystemStatsResponse)
async def get_system_statistics(
    admin_user: User = Depends(require_admin_role), db: AsyncSession = Depends(get_db)
):
    """Get detailed system statistics"""
    stats = await get_system_stats(db)
    logger.info("System stats accessed", admin_user_id=str(admin_user.id))
    return stats


@router.get("/users", response_model=List[AdminUserListResponse])
async def list_users(
    admin_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db),
    query: Optional[str] = Query(None, description="Search by email or name"),
    role: Optional[UserRole] = Query(None),
    status: Optional[UserStatus] = Query(None),
    auth_provider: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    """List and search users"""

    # Build query
    stmt = select(User)

    # Apply filters
    if query:
        stmt = stmt.where(
            or_(
                User.email.ilike(f"%{query}%"),
                User.full_name.ilike(f"%{query}%") if query else False,
            )
        )

    if role:
        stmt = stmt.where(User.role == role)

    if status:
        stmt = stmt.where(User.status == status)

    if auth_provider:
        stmt = stmt.where(User.auth_provider == auth_provider)

    # Order and paginate
    stmt = stmt.order_by(User.created_at.desc())
    offset = (page - 1) * size
    stmt = stmt.offset(offset).limit(size)

    result = await db.execute(stmt)
    users = result.scalars().all()

    # Get additional stats for each user
    users_list = []
    for user in users:
        # Get extraction count
        extractions_count = (
            await db.scalar(
                select(func.count(ExtractionJob.id)).where(
                    ExtractionJob.user_id == user.id
                )
            )
            or 0
        )

        # Get total points used (negative transactions)
        points_used = (
            await db.scalar(
                select(func.sum(PointsTransaction.amount)).where(
                    and_(
                        PointsTransaction.user_id == user.id,
                        PointsTransaction.amount < 0,
                    )
                )
            )
            or 0
        )

        users_list.append(
            AdminUserListResponse(
                id=str(user.id),
                email=user.email,
                full_name=user.full_name,
                role=user.role,
                status=user.status,
                auth_provider=user.auth_provider,
                points_balance=user.points_balance,
                created_at=user.created_at,
                last_login_at=user.last_login_at,
                total_extractions=extractions_count,
                total_points_used=abs(points_used),
            )
        )

    logger.info(
        "Users list accessed",
        admin_user_id=str(admin_user.id),
        filters={"query": query, "role": role, "status": status},
        result_count=len(users_list),
    )

    return users_list


@router.get("/users/{user_id}", response_model=AdminUserDetailsResponse)
async def get_user_details(
    user_id: str,
    admin_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db),
):
    """Get detailed user information"""

    # Get user with subscription
    user_stmt = (
        select(User).options(selectinload(User.subscription)).where(User.id == user_id)
    )
    result = await db.execute(user_stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Get additional stats
    extractions_count = (
        await db.scalar(
            select(func.count(ExtractionJob.id)).where(ExtractionJob.user_id == user.id)
        )
        or 0
    )

    points_used = (
        await db.scalar(
            select(func.sum(PointsTransaction.amount)).where(
                and_(PointsTransaction.user_id == user.id, PointsTransaction.amount < 0)
            )
        )
        or 0
    )

    # Get recent extractions
    recent_extractions_stmt = (
        select(ExtractionJob)
        .where(ExtractionJob.user_id == user.id)
        .order_by(ExtractionJob.created_at.desc())
        .limit(10)
    )
    recent_extractions_result = await db.execute(recent_extractions_stmt)
    recent_extractions = [
        {
            "id": str(job.id),
            "status": job.status,
            "created_at": job.created_at,
            "processing_time": job.processing_time,
            "is_watermarked": job.is_watermarked,
        }
        for job in recent_extractions_result.scalars().all()
    ]

    # Get recent transactions
    recent_transactions_stmt = (
        select(PointsTransaction)
        .where(PointsTransaction.user_id == user.id)
        .order_by(PointsTransaction.created_at.desc())
        .limit(10)
    )
    recent_transactions_result = await db.execute(recent_transactions_stmt)
    recent_transactions = [
        {
            "id": str(tx.id),
            "type": tx.type,
            "amount": tx.amount,
            "balance_after": tx.balance_after,
            "created_at": tx.created_at,
            "description": tx.description,
        }
        for tx in recent_transactions_result.scalars().all()
    ]

    # Get API keys count
    api_keys_count = (
        await db.scalar(
            select(func.count(UserApiKey.api_key_id)).where(
                UserApiKey.user_id == user.id
            )
        )
        or 0
    )

    logger.info(
        "User details accessed",
        admin_user_id=str(admin_user.id),
        target_user_id=user_id,
    )

    return AdminUserDetailsResponse(
        id=str(user.id),
        email=user.email,
        full_name=user.full_name,
        role=user.role,
        status=user.status,
        auth_provider=user.auth_provider,
        points_balance=user.points_balance,
        created_at=user.created_at,
        last_login_at=user.last_login_at,
        total_extractions=extractions_count,
        total_points_used=abs(points_used),
        subscription=user.subscription,
        recent_extractions=recent_extractions,
        recent_transactions=recent_transactions,
        api_keys_count=api_keys_count,
    )


@router.patch("/users/{user_id}", response_model=AdminUserDetailsResponse)
async def update_user(
    user_id: str,
    update_data: AdminUserUpdateRequest,
    admin_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db),
):
    """Update user information"""

    # Get user
    user_stmt = select(User).where(User.id == user_id)
    result = await db.execute(user_stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Prepare update data
    update_values = {}
    changes = []

    if update_data.role is not None and update_data.role != user.role:
        update_values["role"] = update_data.role
        changes.append(f"role: {user.role} -> {update_data.role}")

    if update_data.status is not None and update_data.status != user.status:
        update_values["status"] = update_data.status
        changes.append(f"status: {user.status} -> {update_data.status}")

    if (
        update_data.points_balance is not None
        and update_data.points_balance != user.points_balance
    ):
        old_balance = user.points_balance
        update_values["points_balance"] = update_data.points_balance
        changes.append(f"points_balance: {old_balance} -> {update_data.points_balance}")

        # Create points transaction for audit trail
        if update_data.points_balance != old_balance:
            amount = update_data.points_balance - old_balance
            transaction = PointsTransaction(
                user_id=user.id,
                type="admin_adjustment",
                amount=amount,
                balance_after=update_data.points_balance,
                description=f"Admin adjustment by {admin_user.email}",
                reference_type="admin_action",
                reference_id=str(admin_user.id),
            )
            db.add(transaction)

    if update_data.full_name is not None and update_data.full_name != user.full_name:
        update_values["full_name"] = update_data.full_name
        changes.append(f"full_name: {user.full_name} -> {update_data.full_name}")

    if not update_values:
        # No changes to make
        return await get_user_details(user_id, admin_user, db)

    # Update user
    update_stmt = update(User).where(User.id == user_id).values(**update_values)
    await db.execute(update_stmt)
    await db.commit()

    logger.info(
        "User updated by admin",
        admin_user_id=str(admin_user.id),
        target_user_id=user_id,
        changes=changes,
    )

    # Return updated user details
    return await get_user_details(user_id, admin_user, db)


@router.post("/users/bulk-action", response_model=AdminBulkActionResponse)
async def bulk_user_action(
    action_request: AdminBulkActionRequest,
    admin_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db),
):
    """Perform bulk actions on users"""

    results = []
    success_count = 0
    failure_count = 0

    for user_id in action_request.user_ids:
        try:
            # Get user
            user_stmt = select(User).where(User.id == user_id)
            result = await db.execute(user_stmt)
            user = result.scalar_one_or_none()

            if not user:
                results.append(
                    {"user_id": user_id, "success": False, "error": "User not found"}
                )
                failure_count += 1
                continue

            # Perform action
            if action_request.action == "suspend":
                if user.status != UserStatus.SUSPENDED:
                    await db.execute(
                        update(User)
                        .where(User.id == user_id)
                        .values(status=UserStatus.SUSPENDED)
                    )
                    results.append(
                        {"user_id": user_id, "success": True, "action": "suspended"}
                    )
                    success_count += 1
                else:
                    results.append(
                        {
                            "user_id": user_id,
                            "success": True,
                            "action": "already_suspended",
                        }
                    )
                    success_count += 1

            elif action_request.action == "activate":
                if user.status != UserStatus.ACTIVE:
                    await db.execute(
                        update(User)
                        .where(User.id == user_id)
                        .values(status=UserStatus.ACTIVE)
                    )
                    results.append(
                        {"user_id": user_id, "success": True, "action": "activated"}
                    )
                    success_count += 1
                else:
                    results.append(
                        {
                            "user_id": user_id,
                            "success": True,
                            "action": "already_active",
                        }
                    )
                    success_count += 1

            elif action_request.action == "adjust_points":
                points_adjustment = (
                    action_request.parameters.get("points", 0)
                    if action_request.parameters
                    else 0
                )
                new_balance = max(0, user.points_balance + points_adjustment)

                await db.execute(
                    update(User)
                    .where(User.id == user_id)
                    .values(points_balance=new_balance)
                )

                # Create transaction record
                transaction = PointsTransaction(
                    user_id=user.id,
                    type="admin_adjustment",
                    amount=points_adjustment,
                    balance_after=new_balance,
                    description=f"Bulk admin adjustment by {admin_user.email}",
                    reference_type="admin_bulk_action",
                    reference_id=str(admin_user.id),
                )
                db.add(transaction)

                results.append(
                    {
                        "user_id": user_id,
                        "success": True,
                        "action": f"points_adjusted_by_{points_adjustment}",
                        "new_balance": new_balance,
                    }
                )
                success_count += 1

            else:
                results.append(
                    {
                        "user_id": user_id,
                        "success": False,
                        "error": f"Unknown action: {action_request.action}",
                    }
                )
                failure_count += 1

        except Exception as e:
            results.append({"user_id": user_id, "success": False, "error": str(e)})
            failure_count += 1

    await db.commit()

    logger.info(
        "Bulk user action performed",
        admin_user_id=str(admin_user.id),
        action=action_request.action,
        user_count=len(action_request.user_ids),
        success_count=success_count,
        failure_count=failure_count,
    )

    return AdminBulkActionResponse(
        success_count=success_count, failure_count=failure_count, results=results
    )


async def get_system_stats(db: AsyncSession) -> AdminSystemStatsResponse:
    """Helper function to get system statistics"""

    # Get date ranges
    today = datetime.utcnow().date()
    week_ago = datetime.utcnow() - timedelta(days=7)
    month_start = datetime.utcnow().replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    )

    # User statistics
    total_users = await db.scalar(select(func.count(User.id))) or 0
    active_users = (
        await db.scalar(
            select(func.count(User.id)).where(User.status == UserStatus.ACTIVE)
        )
        or 0
    )
    admin_users = (
        await db.scalar(select(func.count(User.id)).where(User.role == "admin")) or 0
    )

    # Growth metrics
    users_growth_7d = (
        await db.scalar(select(func.count(User.id)).where(User.created_at >= week_ago))
        or 0
    )

    # Extraction statistics
    total_extractions = await db.scalar(select(func.count(ExtractionJob.id))) or 0
    extractions_today = (
        await db.scalar(
            select(func.count(ExtractionJob.id)).where(
                func.date(ExtractionJob.created_at) == today
            )
        )
        or 0
    )
    extractions_growth_7d = (
        await db.scalar(
            select(func.count(ExtractionJob.id)).where(
                ExtractionJob.created_at >= week_ago
            )
        )
        or 0
    )

    # Style generation statistics
    total_style_generations = await db.scalar(select(func.count(StyleJob.id))) or 0
    style_generations_today = (
        await db.scalar(
            select(func.count(StyleJob.id)).where(
                func.date(StyleJob.created_at) == today
            )
        )
        or 0
    )
    style_generations_growth_7d = (
        await db.scalar(
            select(func.count(StyleJob.id)).where(
                StyleJob.created_at >= week_ago
            )
        )
        or 0
    )

    # Points statistics
    total_points_used = (
        await db.scalar(
            select(func.sum(PointsTransaction.amount)).where(
                PointsTransaction.amount < 0
            )
        )
        or 0
    )
    points_used_today = (
        await db.scalar(
            select(func.sum(PointsTransaction.amount)).where(
                and_(
                    PointsTransaction.amount < 0,
                    func.date(PointsTransaction.created_at) == today,
                )
            )
        )
        or 0
    )

    # Revenue statistics
    revenue_total = (
        await db.scalar(
            select(func.sum(Payment.amount)).where(
                Payment.status == PaymentStatus.SUCCEEDED
            )
        )
        or 0
    )
    revenue_this_month = (
        await db.scalar(
            select(func.sum(Payment.amount)).where(
                and_(
                    Payment.status == PaymentStatus.SUCCEEDED,
                    Payment.created_at >= month_start,
                )
            )
        )
        or 0
    )
    revenue_growth_7d = (
        await db.scalar(
            select(func.sum(Payment.amount)).where(
                and_(
                    Payment.status == PaymentStatus.SUCCEEDED,
                    Payment.created_at >= week_ago,
                )
            )
        )
        or 0
    )

    # Active subscriptions
    active_subscriptions = (
        await db.scalar(
            select(func.count(Subscription.id)).where(
                Subscription.status == SubscriptionStatus.ACTIVE
            )
        )
        or 0
    )

    # Active API keys
    api_keys_active = (
        await db.scalar(select(func.count(ApiKey.id)).where(ApiKey.is_active == True))
        or 0
    )

    return AdminSystemStatsResponse(
        total_users=total_users,
        active_users=active_users,
        admin_users=admin_users,
        total_extractions=total_extractions,
        extractions_today=extractions_today,
        total_style_generations=total_style_generations,
        style_generations_today=style_generations_today,
        total_points_used=abs(total_points_used),
        points_used_today=abs(points_used_today),
        revenue_total=revenue_total,
        revenue_this_month=revenue_this_month,
        active_subscriptions=active_subscriptions,
        api_keys_active=api_keys_active,
        users_growth_7d=users_growth_7d,
        extractions_growth_7d=extractions_growth_7d,
        style_generations_growth_7d=style_generations_growth_7d,
        revenue_growth_7d=revenue_growth_7d,
    )


@router.get("/settings", response_model=SystemSettingsResponse)
async def get_system_settings(admin_user: User = Depends(require_admin_role)):
    """Get current system settings"""
    logger.info("Admin retrieving system settings", admin_id=admin_user.id)
    return await settings_service.get_settings_response()


@router.put("/settings", response_model=SystemSettingsResponse)
async def update_system_settings(
    settings_update: SystemSettingsUpdate,
    admin_user: User = Depends(require_admin_role),
):
    """Update system settings"""
    logger.info(
        "Admin updating system settings",
        admin_id=admin_user.id,
        updated_categories=list(settings_update.dict(exclude_unset=True).keys()),
    )

    # Update settings
    updated_settings = await settings_service.update_settings(settings_update)

    # Apply settings to running application
    settings_service.apply_settings_to_app()

    # Return response (without sensitive fields)
    return await settings_service.get_settings_response()


@router.post("/settings/test-email", response_model=TestEmailResponse)
async def test_email_configuration(
    request: TestEmailRequest, admin_user: User = Depends(require_admin_role)
):
    """Test email configuration by sending a test email"""
    logger.info(
        "Admin testing email configuration",
        admin_id=admin_user.id,
        recipient=request.recipient,
    )

    return await settings_service.test_email_configuration(request.recipient)


@router.get("/email/stats")
async def get_email_stats(
    hours: int = Query(default=24, description="Number of hours to look back"),
    admin_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db),
):
    """Get email statistics and monitoring data"""
    from app.services.email_monitor import email_monitor

    # Get basic stats from in-memory monitor
    basic_stats = email_monitor.get_stats()

    # Get detailed stats from database
    detailed_stats = await email_monitor.get_detailed_stats(db, hours)

    logger.info(
        "Admin accessed email statistics", admin_id=str(admin_user.id), hours=hours
    )

    return {**basic_stats, "detailed": detailed_stats}


@router.get("/email/health")
async def get_email_health(admin_user: User = Depends(require_admin_role)):
    """Get email service health status"""
    from app.services.email_monitor import email_monitor

    health_status = email_monitor.get_health_status()

    logger.info(
        "Admin checked email health",
        admin_id=str(admin_user.id),
        status=health_status["status"],
    )

    return health_status


@router.get("/analytics/payment-success-rates")
async def get_payment_success_rates(
    admin_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db),
    days: int = Query(default=30, description="Number of days to analyze"),
    time_bucket: str = Query(
        default="day", description="Time bucket (hour, day, week, month)"
    ),
):
    """Get payment success/failure rates with trending analysis"""
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)

    analytics = await payment_analytics_service.get_payment_success_rates(
        db, start_date, end_date, time_bucket
    )

    logger.info(
        "Admin accessed payment success rates",
        admin_id=str(admin_user.id),
        days=days,
        time_bucket=time_bucket,
    )

    return analytics


@router.get("/analytics/average-transaction-value")
async def get_average_transaction_value(
    admin_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db),
    days: int = Query(default=30, description="Number of days to analyze"),
    segment_by: Optional[str] = Query(
        None, description="Segmentation (payment_type, plan)"
    ),
):
    """Get average transaction value analytics with optional segmentation"""
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)

    analytics = await payment_analytics_service.get_average_transaction_value(
        db, start_date, end_date, segment_by
    )

    logger.info(
        "Admin accessed average transaction value",
        admin_id=str(admin_user.id),
        days=days,
        segment_by=segment_by,
    )

    return analytics


@router.get("/analytics/subscription-churn")
async def get_subscription_churn(
    admin_user: User = Depends(require_admin_role),
    db: AsyncSession = Depends(get_db),
    months: int = Query(default=12, description="Number of months to analyze"),
    cohort_period: str = Query(
        default="month", description="Cohort period (week, month, quarter)"
    ),
):
    """Get subscription churn analytics with cohort analysis"""
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=months * 30)

    analytics = await payment_analytics_service.get_subscription_churn_analytics(
        db, start_date, end_date, cohort_period
    )

    logger.info(
        "Admin accessed subscription churn analytics",
        admin_id=str(admin_user.id),
        months=months,
        cohort_period=cohort_period,
    )

    return analytics


@router.get("/analytics/alerts")
async def check_analytics_alerts(
    admin_user: User = Depends(require_admin_role), db: AsyncSession = Depends(get_db)
):
    """Check for any triggered analytics alerts"""
    alerts = await payment_analytics_service.check_alert_conditions(db)

    logger.info(
        "Admin checked analytics alerts",
        admin_id=str(admin_user.id),
        alert_count=len(alerts),
    )

    return {"alerts": alerts, "checked_at": datetime.utcnow()}
