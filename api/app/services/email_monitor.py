"""
Email monitoring service for tracking email statistics and health
"""
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import deque
import structlog
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
import json

from app.core.dependencies import get_db
from app.models.database import EmailLog

logger = structlog.get_logger()


class EmailMonitor:
    """Monitor email sending statistics and health"""
    
    def __init__(self, max_history: int = 1000):
        self.sent_count = 0
        self.failed_count = 0
        self.last_error: Optional[str] = None
        self.last_sent_at: Optional[datetime] = None
        self.last_failed_at: Optional[datetime] = None
        
        # Keep recent email history in memory for quick access
        self.recent_emails: deque = deque(maxlen=max_history)
        self.recent_failures: deque = deque(maxlen=100)
        
        # Rate limiting tracking
        self.minute_counter: Dict[str, int] = {}
        self.hour_counter: Dict[str, int] = {}
        
    async def log_email_sent(
        self, 
        to: str, 
        subject: str, 
        message_id: Optional[str] = None,
        db: Optional[AsyncSession] = None
    ):
        """Log successful email sent"""
        self.sent_count += 1
        self.last_sent_at = datetime.utcnow()
        
        # Add to recent history
        email_record = {
            "to": to,
            "subject": subject,
            "message_id": message_id,
            "status": "sent",
            "timestamp": self.last_sent_at.isoformat(),
        }
        self.recent_emails.append(email_record)
        
        # Update rate counters
        self._update_rate_counters(to)
        
        # Log to database if session provided
        if db:
            try:
                email_log = EmailLog(
                    to_email=to,
                    subject=subject,
                    message_id=message_id,
                    status="sent",
                    sent_at=self.last_sent_at
                )
                db.add(email_log)
                await db.commit()
            except Exception as e:
                logger.error("Failed to log email to database", error=str(e))
        
        logger.info(
            "Email sent successfully",
            to=to,
            subject=subject,
            total_sent=self.sent_count,
            success_rate=self.get_success_rate()
        )
    
    async def log_email_failed(
        self, 
        to: str, 
        subject: str, 
        error: str,
        db: Optional[AsyncSession] = None
    ):
        """Log failed email attempt"""
        self.failed_count += 1
        self.last_error = error
        self.last_failed_at = datetime.utcnow()
        
        # Add to failure history
        failure_record = {
            "to": to,
            "subject": subject,
            "error": error,
            "timestamp": self.last_failed_at.isoformat(),
        }
        self.recent_failures.append(failure_record)
        self.recent_emails.append({**failure_record, "status": "failed"})
        
        # Log to database if session provided
        if db:
            try:
                email_log = EmailLog(
                    to_email=to,
                    subject=subject,
                    status="failed",
                    error_message=error,
                    sent_at=self.last_failed_at
                )
                db.add(email_log)
                await db.commit()
            except Exception as e:
                logger.error("Failed to log email failure to database", error=str(e))
        
        logger.error(
            "Email sending failed",
            to=to,
            subject=subject,
            error=error,
            total_failed=self.failed_count
        )
    
    def _update_rate_counters(self, email: str):
        """Update rate limiting counters"""
        now = datetime.utcnow()
        minute_key = now.strftime("%Y-%m-%d %H:%M")
        hour_key = now.strftime("%Y-%m-%d %H")
        
        # Clean old entries
        self._clean_old_counters()
        
        # Update counters
        self.minute_counter[minute_key] = self.minute_counter.get(minute_key, 0) + 1
        self.hour_counter[hour_key] = self.hour_counter.get(hour_key, 0) + 1
    
    def _clean_old_counters(self):
        """Remove counters older than needed"""
        now = datetime.utcnow()
        
        # Keep only last 5 minutes
        cutoff_minute = (now - timedelta(minutes=5)).strftime("%Y-%m-%d %H:%M")
        self.minute_counter = {
            k: v for k, v in self.minute_counter.items() 
            if k >= cutoff_minute
        }
        
        # Keep only last 24 hours
        cutoff_hour = (now - timedelta(hours=24)).strftime("%Y-%m-%d %H")
        self.hour_counter = {
            k: v for k, v in self.hour_counter.items() 
            if k >= cutoff_hour
        }
    
    def get_success_rate(self) -> float:
        """Calculate email success rate"""
        total = self.sent_count + self.failed_count
        if total == 0:
            return 100.0
        return (self.sent_count / total) * 100
    
    def get_current_rate(self) -> Dict[str, int]:
        """Get current sending rate"""
        now = datetime.utcnow()
        minute_key = now.strftime("%Y-%m-%d %H:%M")
        hour_key = now.strftime("%Y-%m-%d %H")
        
        return {
            "per_minute": self.minute_counter.get(minute_key, 0),
            "per_hour": self.hour_counter.get(hour_key, 0),
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive email statistics"""
        return {
            "sent": self.sent_count,
            "failed": self.failed_count,
            "success_rate": round(self.get_success_rate(), 2),
            "last_error": self.last_error,
            "last_sent_at": self.last_sent_at.isoformat() if self.last_sent_at else None,
            "last_failed_at": self.last_failed_at.isoformat() if self.last_failed_at else None,
            "current_rate": self.get_current_rate(),
            "recent_failures": list(self.recent_failures)[-10:],  # Last 10 failures
        }
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get email service health status"""
        success_rate = self.get_success_rate()
        current_rate = self.get_current_rate()
        
        # Determine health status
        if success_rate < 50:
            status = "critical"
            message = "High failure rate detected"
        elif success_rate < 80:
            status = "warning"
            message = "Elevated failure rate"
        elif current_rate["per_minute"] > 50:
            status = "warning"
            message = "High sending rate"
        else:
            status = "healthy"
            message = "Email service operating normally"
        
        return {
            "status": status,
            "message": message,
            "success_rate": round(success_rate, 2),
            "current_rate": current_rate,
            "last_check": datetime.utcnow().isoformat(),
        }
    
    async def get_detailed_stats(self, db: AsyncSession, hours: int = 24) -> Dict[str, Any]:
        """Get detailed statistics from database"""
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        
        # Get counts by status
        status_counts = await db.execute(
            select(
                EmailLog.status,
                func.count(EmailLog.id).label("count")
            ).where(
                EmailLog.sent_at >= cutoff
            ).group_by(EmailLog.status)
        )
        
        status_dict = {row.status: row.count for row in status_counts}
        
        # Get hourly breakdown
        hourly_stats = await db.execute(
            select(
                func.date_trunc('hour', EmailLog.sent_at).label("hour"),
                EmailLog.status,
                func.count(EmailLog.id).label("count")
            ).where(
                EmailLog.sent_at >= cutoff
            ).group_by("hour", EmailLog.status)
            .order_by("hour")
        )
        
        hourly_data = {}
        for row in hourly_stats:
            hour = row.hour.isoformat() if row.hour else "unknown"
            if hour not in hourly_data:
                hourly_data[hour] = {"sent": 0, "failed": 0}
            hourly_data[hour][row.status] = row.count
        
        # Get top recipients
        top_recipients = await db.execute(
            select(
                EmailLog.to_email,
                func.count(EmailLog.id).label("count")
            ).where(
                and_(
                    EmailLog.sent_at >= cutoff,
                    EmailLog.status == "sent"
                )
            ).group_by(EmailLog.to_email)
            .order_by(func.count(EmailLog.id).desc())
            .limit(10)
        )
        
        return {
            "period_hours": hours,
            "total_sent": status_dict.get("sent", 0),
            "total_failed": status_dict.get("failed", 0),
            "success_rate": round(
                (status_dict.get("sent", 0) / 
                 (status_dict.get("sent", 0) + status_dict.get("failed", 0)) * 100)
                if (status_dict.get("sent", 0) + status_dict.get("failed", 0)) > 0
                else 100.0,
                2
            ),
            "hourly_breakdown": hourly_data,
            "top_recipients": [
                {"email": row.to_email, "count": row.count}
                for row in top_recipients
            ],
            "recent_emails": list(self.recent_emails)[-20:],
        }


# Global email monitor instance
email_monitor = EmailMonitor()