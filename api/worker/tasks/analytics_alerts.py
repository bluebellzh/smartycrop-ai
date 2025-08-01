"""
Background task for checking analytics alerts and notifying admins
"""
from datetime import datetime
from typing import List, Dict, Any
from celery import shared_task
from sqlalchemy.ext.asyncio import AsyncSession
import structlog

from app.models.database import User
from app.services.payment_analytics import payment_analytics_service
from app.services.email_service import email_service
from app.core.dependencies import AsyncSessionLocal
from app.core.config import get_settings

logger = structlog.get_logger()
settings = get_settings()


@shared_task(name="check_analytics_alerts")
def check_analytics_alerts():
    """
    Check for analytics alerts and notify admins
    Runs every hour
    """
    import asyncio
    asyncio.run(_check_analytics_alerts())


async def _check_analytics_alerts():
    """Async implementation of alert checking"""
    async with AsyncSessionLocal() as db:
        try:
            # Check for alerts
            alerts = await payment_analytics_service.check_alert_conditions(db)
            
            if not alerts:
                logger.info("No analytics alerts triggered")
                return
            
            logger.warning(
                "Analytics alerts triggered",
                alert_count=len(alerts),
                alert_types=[a['type'] for a in alerts]
            )
            
            # Get admin users to notify
            admin_emails = await _get_admin_emails(db)
            
            if not admin_emails:
                logger.error("No admin users found to notify about alerts")
                return
            
            # Send alert emails
            await _send_alert_emails(admin_emails, alerts)
            
            # Log alerts to database for audit trail
            await _log_alerts_to_database(db, alerts)
            
        except Exception as e:
            logger.error(f"Error checking analytics alerts: {str(e)}")
            raise


async def _get_admin_emails(db: AsyncSession) -> List[str]:
    """Get all admin user emails"""
    from sqlalchemy import select
    
    stmt = select(User.email).where(User.role == 'admin')
    result = await db.execute(stmt)
    return [email for (email,) in result]


async def _send_alert_emails(admin_emails: List[str], alerts: List[Dict[str, Any]]):
    """Send alert notification emails to admins"""
    # Group alerts by severity
    high_severity_alerts = [a for a in alerts if a['severity'] == 'high']
    medium_severity_alerts = [a for a in alerts if a['severity'] == 'medium']
    
    subject = "🚨 SmartCrop Analytics Alert"
    if high_severity_alerts:
        subject = "🚨 URGENT: SmartCrop Analytics Alert - Action Required"
    
    # Build email content
    html_content = f"""
    <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <h2 style="color: #e53e3e;">Analytics Alerts Triggered</h2>
        <p>The following analytics alerts have been triggered and require your attention:</p>
        
        {"<h3 style='color: #e53e3e;'>⚠️ High Severity Alerts</h3>" if high_severity_alerts else ""}
        {"".join(_format_alert_html(alert) for alert in high_severity_alerts)}
        
        {"<h3 style='color: #d69e2e;'>⚠️ Medium Severity Alerts</h3>" if medium_severity_alerts else ""}
        {"".join(_format_alert_html(alert) for alert in medium_severity_alerts)}
        
        <hr style="margin: 30px 0;">
        <p style="color: #666;">
            <a href="{settings.frontend_url}/admin/analytics" style="background: #3182ce; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block;">
                View Analytics Dashboard
            </a>
        </p>
        <p style="color: #999; font-size: 12px;">
            This is an automated alert from SmartCrop Analytics System.<br>
            Alert generated at: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC
        </p>
    </div>
    """
    
    # Send to each admin
    for email in admin_emails:
        try:
            await email_service.send_email(
                to_email=email,
                subject=subject,
                html_content=html_content
            )
            logger.info(f"Alert email sent to admin: {email}")
        except Exception as e:
            logger.error(f"Failed to send alert email to {email}: {str(e)}")


def _format_alert_html(alert: Dict[str, Any]) -> str:
    """Format a single alert as HTML"""
    color = "#e53e3e" if alert['severity'] == 'high' else "#d69e2e"
    return f"""
    <div style="border: 1px solid {color}; padding: 15px; margin: 10px 0; border-radius: 5px; background: #fef2f2;">
        <h4 style="margin: 0 0 10px 0; color: {color};">{alert['message']}</h4>
        <p style="margin: 5px 0; color: #666;">
            <strong>Type:</strong> {alert['type'].replace('_', ' ').title()}<br>
            <strong>Current Value:</strong> {alert.get('value', 'N/A')}<br>
            <strong>Threshold:</strong> {alert.get('threshold', 'N/A')}
        </p>
        {f"<p style='margin: 5px 0; color: #666;'><strong>Change:</strong> {alert.get('change_percentage', 0):.1f}%</p>" if 'change_percentage' in alert else ""}
    </div>
    """


async def _log_alerts_to_database(db: AsyncSession, alerts: List[Dict[str, Any]]):
    """Log alerts to database for audit trail"""
    # TODO: Create an AlertLog table to track historical alerts
    # For now, just log to structured logs
    for alert in alerts:
        logger.info(
            "Analytics alert logged",
            alert_type=alert['type'],
            severity=alert['severity'],
            message=alert['message'],
            value=alert.get('value'),
            threshold=alert.get('threshold'),
            timestamp=datetime.utcnow()
        )


# Celery beat schedule entry
# Add this to your celerybeat schedule:
# 'check-analytics-alerts': {
#     'task': 'check_analytics_alerts',
#     'schedule': crontab(minute=0),  # Run every hour
# }