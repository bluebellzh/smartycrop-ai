"""
Payment analytics service for calculating metrics and trends
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from sqlalchemy import select, func, and_, or_, case
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from app.models.database import (
    Payment,
    PaymentStatus,
    Subscription,
    SubscriptionStatus,
    User,
)
from app.core.config import get_settings

logger = structlog.get_logger()


class PaymentAnalyticsService:
    """Service for calculating payment and subscription analytics"""

    def __init__(self):
        self.settings = get_settings()

    async def get_payment_success_rates(
        self,
        db: AsyncSession,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        time_bucket: str = "day",
    ) -> Dict[str, any]:
        """
        Calculate payment success/failure rates over time

        Args:
            db: Database session
            start_date: Start of analysis period (default: 30 days ago)
            end_date: End of analysis period (default: now)
            time_bucket: Time grouping (hour, day, week, month)

        Returns:
            Dict with success rates and trending data
        """
        if not end_date:
            end_date = datetime.utcnow()
        if not start_date:
            start_date = end_date - timedelta(days=30)

        # Overall success/failure counts
        overall_query = (
            select(Payment.status, func.count(Payment.id).label("count"))
            .where(
                and_(Payment.created_at >= start_date, Payment.created_at <= end_date)
            )
            .group_by(Payment.status)
        )

        result = await db.execute(overall_query)
        status_counts = {row.status: row.count for row in result}

        total_payments = sum(status_counts.values())
        succeeded = status_counts.get(PaymentStatus.SUCCEEDED, 0)
        failed = status_counts.get(PaymentStatus.FAILED, 0)

        # Calculate rates
        success_rate = (succeeded / total_payments * 100) if total_payments > 0 else 0
        failure_rate = (failed / total_payments * 100) if total_payments > 0 else 0

        # Time-bucketed success rates for trending
        if time_bucket == "hour":
            date_trunc = func.date_trunc("hour", Payment.created_at)
        elif time_bucket == "week":
            date_trunc = func.date_trunc("week", Payment.created_at)
        elif time_bucket == "month":
            date_trunc = func.date_trunc("month", Payment.created_at)
        else:  # day
            date_trunc = func.date_trunc("day", Payment.created_at)

        trending_query = (
            select(
                date_trunc.label("time_bucket"),
                func.count(case((Payment.status == PaymentStatus.SUCCEEDED, 1))).label(
                    "succeeded"
                ),
                func.count(case((Payment.status == PaymentStatus.FAILED, 1))).label(
                    "failed"
                ),
                func.count(Payment.id).label("total"),
            )
            .where(
                and_(Payment.created_at >= start_date, Payment.created_at <= end_date)
            )
            .group_by(date_trunc)
            .order_by(date_trunc)
        )

        trending_result = await db.execute(trending_query)
        trending_data = []

        for row in trending_result:
            success_rate_bucket = (
                (row.succeeded / row.total * 100) if row.total > 0 else 0
            )
            trending_data.append(
                {
                    "date": row.time_bucket.isoformat() if row.time_bucket else None,
                    "success_rate": round(success_rate_bucket, 2),
                    "failure_rate": round(100 - success_rate_bucket, 2),
                    "total_payments": row.total,
                    "succeeded": row.succeeded,
                    "failed": row.failed,
                }
            )

        # Calculate trend direction (comparing last 7 days to previous 7 days)
        week_ago = end_date - timedelta(days=7)
        two_weeks_ago = end_date - timedelta(days=14)

        recent_rate = await self._calculate_period_success_rate(db, week_ago, end_date)
        previous_rate = await self._calculate_period_success_rate(
            db, two_weeks_ago, week_ago
        )

        trend_direction = "stable"
        trend_percentage = 0
        if recent_rate and previous_rate:
            trend_percentage = recent_rate - previous_rate
            if trend_percentage > 1:
                trend_direction = "improving"
            elif trend_percentage < -1:
                trend_direction = "declining"

        return {
            "overall": {
                "success_rate": round(success_rate, 2),
                "failure_rate": round(failure_rate, 2),
                "total_payments": total_payments,
                "succeeded": succeeded,
                "failed": failed,
                "cancelled": status_counts.get(PaymentStatus.CANCELLED, 0),
                "pending": status_counts.get(PaymentStatus.PENDING, 0),
                "refunded": status_counts.get(PaymentStatus.REFUNDED, 0),
            },
            "trending": trending_data,
            "trend_analysis": {
                "direction": trend_direction,
                "percentage_change": round(trend_percentage, 2),
                "recent_rate": round(recent_rate, 2) if recent_rate else 0,
                "previous_rate": round(previous_rate, 2) if previous_rate else 0,
            },
        }

    async def get_average_transaction_value(
        self,
        db: AsyncSession,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        segment_by: Optional[str] = None,
    ) -> Dict[str, any]:
        """
        Calculate average transaction value with optional segmentation

        Args:
            db: Database session
            start_date: Start of analysis period
            end_date: End of analysis period
            segment_by: Segmentation type (payment_type, plan, user_type)

        Returns:
            Dict with average transaction values
        """
        if not end_date:
            end_date = datetime.utcnow()
        if not start_date:
            start_date = end_date - timedelta(days=30)

        # Base query for successful payments
        base_conditions = and_(
            Payment.status == PaymentStatus.SUCCEEDED,
            Payment.created_at >= start_date,
            Payment.created_at <= end_date,
        )

        # Overall average
        overall_query = select(
            func.avg(Payment.amount).label("avg_value"),
            func.count(Payment.id).label("count"),
            func.sum(Payment.amount).label("total_revenue"),
            func.min(Payment.amount).label("min_value"),
            func.max(Payment.amount).label("max_value"),
            func.stddev(Payment.amount).label("std_dev"),
        ).where(base_conditions)

        result = await db.execute(overall_query)
        overall = result.one()

        response = {
            "overall": {
                "average_value": float(overall.avg_value) if overall.avg_value else 0,
                "transaction_count": overall.count or 0,
                "total_revenue": float(overall.total_revenue)
                if overall.total_revenue
                else 0,
                "min_value": float(overall.min_value) if overall.min_value else 0,
                "max_value": float(overall.max_value) if overall.max_value else 0,
                "std_deviation": float(overall.std_dev) if overall.std_dev else 0,
            }
        }

        # Segmented analysis
        if segment_by == "payment_type":
            # Segment by one-time vs subscription payments
            segmented_query = (
                select(
                    case(
                        (Payment.subscription_id.is_(None), "one_time"),
                        else_="subscription",
                    ).label("payment_type"),
                    func.avg(Payment.amount).label("avg_value"),
                    func.count(Payment.id).label("count"),
                    func.sum(Payment.amount).label("total"),
                )
                .where(base_conditions)
                .group_by("payment_type")
            )

            seg_result = await db.execute(segmented_query)
            segments = {}
            for row in seg_result:
                segments[row.payment_type] = {
                    "average_value": float(row.avg_value) if row.avg_value else 0,
                    "transaction_count": row.count,
                    "total_revenue": float(row.total) if row.total else 0,
                }
            response["segments"] = segments

        elif segment_by == "plan":
            # Segment by plan type
            segmented_query = (
                select(
                    Payment.plan_id,
                    func.avg(Payment.amount).label("avg_value"),
                    func.count(Payment.id).label("count"),
                    func.sum(Payment.amount).label("total"),
                )
                .where(and_(base_conditions, Payment.plan_id.is_not(None)))
                .group_by(Payment.plan_id)
            )

            seg_result = await db.execute(segmented_query)
            segments = {}
            for row in seg_result:
                segments[row.plan_id or "unknown"] = {
                    "average_value": float(row.avg_value) if row.avg_value else 0,
                    "transaction_count": row.count,
                    "total_revenue": float(row.total) if row.total else 0,
                }
            response["segments"] = segments

        # Time series for trending
        date_trunc = func.date_trunc("day", Payment.created_at)
        trending_query = (
            select(
                date_trunc.label("date"),
                func.avg(Payment.amount).label("avg_value"),
                func.count(Payment.id).label("count"),
            )
            .where(base_conditions)
            .group_by(date_trunc)
            .order_by(date_trunc)
        )

        trending_result = await db.execute(trending_query)
        trending = []
        for row in trending_result:
            trending.append(
                {
                    "date": row.date.isoformat() if row.date else None,
                    "average_value": float(row.avg_value) if row.avg_value else 0,
                    "transaction_count": row.count,
                }
            )

        response["trending"] = trending

        return response

    async def get_subscription_churn_analytics(
        self,
        db: AsyncSession,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        cohort_period: str = "month",
    ) -> Dict[str, any]:
        """
        Calculate subscription churn rates and cohort analysis

        Args:
            db: Database session
            start_date: Start of analysis period
            end_date: End of analysis period
            cohort_period: Period for cohort grouping (week, month, quarter)

        Returns:
            Dict with churn rates and cohort analysis
        """
        if not end_date:
            end_date = datetime.utcnow()
        if not start_date:
            start_date = end_date - timedelta(days=365)  # 1 year for churn analysis

        # Current churn rate (subscriptions cancelled in last 30 days / active at start)
        month_ago = end_date - timedelta(days=30)

        # Active subscriptions 30 days ago
        active_month_ago_query = select(func.count(Subscription.id)).where(
            and_(
                Subscription.created_at <= month_ago,
                or_(
                    Subscription.cancelled_at.is_(None),
                    Subscription.cancelled_at > month_ago,
                ),
            )
        )
        active_month_ago = await db.scalar(active_month_ago_query) or 0

        # Subscriptions cancelled in last 30 days
        cancelled_last_month_query = select(func.count(Subscription.id)).where(
            and_(
                Subscription.cancelled_at >= month_ago,
                Subscription.cancelled_at <= end_date,
            )
        )
        cancelled_last_month = await db.scalar(cancelled_last_month_query) or 0

        # Calculate monthly churn rate
        monthly_churn_rate = (
            (cancelled_last_month / active_month_ago * 100)
            if active_month_ago > 0
            else 0
        )

        # Cohort analysis
        if cohort_period == "week":
            date_trunc = func.date_trunc("week", Subscription.created_at)
        elif cohort_period == "quarter":
            date_trunc = func.date_trunc("quarter", Subscription.created_at)
        else:  # month
            date_trunc = func.date_trunc("month", Subscription.created_at)

        # Cohort retention analysis
        cohort_query = (
            select(
                date_trunc.label("cohort"),
                func.count(Subscription.id).label("total_subscribers"),
                func.count(case((Subscription.cancelled_at.is_not(None), 1))).label(
                    "churned"
                ),
                func.count(
                    case((Subscription.status == SubscriptionStatus.ACTIVE, 1))
                ).label("active"),
                func.avg(
                    case(
                        (
                            Subscription.cancelled_at.is_not(None),
                            func.extract(
                                "epoch",
                                Subscription.cancelled_at - Subscription.created_at,
                            )
                            / 86400,
                        )
                    )
                ).label("avg_lifetime_days"),
            )
            .where(Subscription.created_at >= start_date)
            .group_by(date_trunc)
            .order_by(date_trunc)
        )

        cohort_result = await db.execute(cohort_query)
        cohorts = []

        for row in cohort_result:
            retention_rate = (
                (row.active / row.total_subscribers * 100)
                if row.total_subscribers > 0
                else 0
            )
            churn_rate = (
                (row.churned / row.total_subscribers * 100)
                if row.total_subscribers > 0
                else 0
            )

            cohorts.append(
                {
                    "cohort": row.cohort.isoformat() if row.cohort else None,
                    "total_subscribers": row.total_subscribers,
                    "active": row.active,
                    "churned": row.churned,
                    "retention_rate": round(retention_rate, 2),
                    "churn_rate": round(churn_rate, 2),
                    "avg_lifetime_days": round(row.avg_lifetime_days, 1)
                    if row.avg_lifetime_days
                    else 0,
                }
            )

        # Calculate average customer lifetime value
        avg_subscription_value_query = select(func.avg(Payment.amount)).where(
            and_(
                Payment.subscription_id.is_not(None),
                Payment.status == PaymentStatus.SUCCEEDED,
            )
        )
        avg_subscription_value = await db.scalar(avg_subscription_value_query) or 0

        # Monthly churn trending
        monthly_trending = await self._calculate_churn_trending(
            db, start_date, end_date
        )

        return {
            "current_metrics": {
                "monthly_churn_rate": round(monthly_churn_rate, 2),
                "annual_churn_rate": round(
                    monthly_churn_rate * 12, 2
                ),  # Simplified annual estimate
                "active_subscriptions_30d_ago": active_month_ago,
                "cancelled_last_30d": cancelled_last_month,
            },
            "cohort_analysis": cohorts,
            "trending": monthly_trending,
            "lifetime_value": {
                "average_subscription_value": float(avg_subscription_value),
                "estimated_ltv": float(avg_subscription_value)
                / (monthly_churn_rate / 100)
                if monthly_churn_rate > 0
                else 0,
            },
        }

    async def check_alert_conditions(self, db: AsyncSession) -> List[Dict[str, any]]:
        """
        Check for alert conditions and return any triggered alerts

        Returns:
            List of alert dictionaries
        """
        alerts = []

        # Check payment success rate
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_success_rate = await self._calculate_period_success_rate(
            db, week_ago, datetime.utcnow()
        )

        if recent_success_rate and recent_success_rate < 90:  # Alert if below 90%
            alerts.append(
                {
                    "type": "payment_success_rate",
                    "severity": "high" if recent_success_rate < 80 else "medium",
                    "message": f"Payment success rate is {recent_success_rate:.1f}% (below 90% threshold)",
                    "value": recent_success_rate,
                    "threshold": 90,
                }
            )

        # Check for sudden churn spike
        churn_analytics = await self.get_subscription_churn_analytics(db)
        current_churn = churn_analytics["current_metrics"]["monthly_churn_rate"]

        if current_churn > 10:  # Alert if monthly churn above 10%
            alerts.append(
                {
                    "type": "subscription_churn",
                    "severity": "high" if current_churn > 15 else "medium",
                    "message": f"Monthly churn rate is {current_churn:.1f}% (above 10% threshold)",
                    "value": current_churn,
                    "threshold": 10,
                }
            )

        # Check average transaction value drop
        atv_data = await self.get_average_transaction_value(db)
        if atv_data["trending"] and len(atv_data["trending"]) >= 7:
            recent_avg = sum(d["average_value"] for d in atv_data["trending"][-7:]) / 7
            previous_avg = (
                sum(d["average_value"] for d in atv_data["trending"][-14:-7]) / 7
            )

            if previous_avg > 0:
                change_pct = ((recent_avg - previous_avg) / previous_avg) * 100
                if change_pct < -20:  # Alert if ATV dropped more than 20%
                    alerts.append(
                        {
                            "type": "average_transaction_value",
                            "severity": "medium",
                            "message": f"Average transaction value dropped {abs(change_pct):.1f}% in last 7 days",
                            "value": recent_avg,
                            "previous_value": previous_avg,
                            "change_percentage": change_pct,
                        }
                    )

        return alerts

    async def _calculate_period_success_rate(
        self, db: AsyncSession, start_date: datetime, end_date: datetime
    ) -> Optional[float]:
        """Calculate success rate for a specific period"""
        query = select(
            func.count(case((Payment.status == PaymentStatus.SUCCEEDED, 1))).label(
                "succeeded"
            ),
            func.count(Payment.id).label("total"),
        ).where(and_(Payment.created_at >= start_date, Payment.created_at <= end_date))

        result = await db.execute(query)
        row = result.one()

        if row.total > 0:
            return (row.succeeded / row.total) * 100
        return None

    async def _calculate_churn_trending(
        self, db: AsyncSession, start_date: datetime, end_date: datetime
    ) -> List[Dict[str, any]]:
        """Calculate monthly churn rate trending"""
        trending = []
        current = start_date

        while current < end_date:
            month_end = current + timedelta(days=30)

            # Active at start of month
            active_start_query = select(func.count(Subscription.id)).where(
                and_(
                    Subscription.created_at <= current,
                    or_(
                        Subscription.cancelled_at.is_(None),
                        Subscription.cancelled_at > current,
                    ),
                )
            )
            active_start = await db.scalar(active_start_query) or 0

            # Cancelled during month
            cancelled_query = select(func.count(Subscription.id)).where(
                and_(
                    Subscription.cancelled_at >= current,
                    Subscription.cancelled_at < month_end,
                )
            )
            cancelled = await db.scalar(cancelled_query) or 0

            churn_rate = (cancelled / active_start * 100) if active_start > 0 else 0

            trending.append(
                {
                    "date": current.isoformat(),
                    "churn_rate": round(churn_rate, 2),
                    "active_start": active_start,
                    "cancelled": cancelled,
                }
            )

            current = month_end

        return trending


# Singleton instance
payment_analytics_service = PaymentAnalyticsService()
