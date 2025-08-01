"""
Celery Beat schedule configuration for periodic tasks
"""
from celery.schedules import crontab
from datetime import timedelta

# Celery Beat Schedule
beat_schedule = {
    # Analytics-aware cleanup - runs daily at 3 AM
    'cleanup-old-extraction-jobs': {
        'task': 'worker.tasks.analytics_cleanup.cleanup_with_analytics',
        'schedule': crontab(hour=3, minute=0),
        'kwargs': {
            'retention_days': 7,  # Keep logs for 7 days
            'dry_run': False
        },
        'options': {
            'queue': 'cleanup',
            'priority': 5  # Medium priority
        }
    },
    
    # Generate daily analytics report - runs at 4 AM
    'generate-daily-analytics': {
        'task': 'worker.tasks.analytics_cleanup.generate_analytics_report',
        'schedule': crontab(hour=4, minute=0),
        'kwargs': {
            'group_by': 'day'
        },
        'options': {
            'queue': 'analytics',
            'priority': 3  # Lower priority
        }
    },
    
    # Original cleanup task for other maintenance (optional, can be disabled)
    'cleanup-expired-jobs-legacy': {
        'task': 'worker.tasks.cleanup.cleanup_expired_jobs',
        'schedule': crontab(hour=2, minute=0),
        'options': {
            'queue': 'cleanup',
            'priority': 5,
            'enabled': False  # Disabled by default since we have the new cleanup
        }
    },
    
    # Update usage statistics - runs every hour
    'update-usage-stats': {
        'task': 'worker.tasks.cleanup.update_usage_stats',
        'schedule': crontab(minute=0),  # Every hour
        'options': {
            'queue': 'analytics',
            'priority': 3
        }
    },
    
    # Cleanup temporary files - runs every 6 hours
    'cleanup-temp-files': {
        'task': 'worker.tasks.cleanup.cleanup_temp_files',
        'schedule': timedelta(hours=6),
        'options': {
            'queue': 'cleanup',
            'priority': 4
        }
    },
    
    # Aggregate recent analytics - runs every 30 minutes for real-time data
    'aggregate-recent-analytics': {
        'task': 'worker.tasks.analytics_cleanup.aggregate_recent_data',
        'schedule': timedelta(minutes=30),
        'options': {
            'queue': 'analytics',
            'priority': 6  # Higher priority for real-time data
        }
    },
    
    # Weekly analytics summary - runs on Mondays at 9 AM
    'weekly-analytics-summary': {
        'task': 'worker.tasks.analytics_cleanup.generate_analytics_report',
        'schedule': crontab(hour=9, minute=0, day_of_week=1),
        'kwargs': {
            'group_by': 'week'
        },
        'options': {
            'queue': 'analytics',
            'priority': 3
        }
    },
    
    # Monthly analytics summary - runs on the 1st of each month at 9 AM
    'monthly-analytics-summary': {
        'task': 'worker.tasks.analytics_cleanup.generate_analytics_report',
        'schedule': crontab(hour=9, minute=0, day_of_month=1),
        'kwargs': {
            'group_by': 'month'
        },
        'options': {
            'queue': 'analytics',
            'priority': 3
        }
    },
    
    # Check analytics alerts - runs every hour
    'check-analytics-alerts': {
        'task': 'check_analytics_alerts',
        'schedule': crontab(minute=0),  # Every hour at minute 0
        'options': {
            'queue': 'analytics',
            'priority': 8  # High priority for alerts
        }
    }
}

# Task routing configuration
task_routes = {
    'worker.tasks.analytics_cleanup.*': {'queue': 'analytics'},
    'worker.tasks.analytics_alerts.*': {'queue': 'analytics'},
    'worker.tasks.cleanup.*': {'queue': 'cleanup'},
    'worker.tasks.extraction.*': {'queue': 'extraction'},
    'worker.tasks.background.*': {'queue': 'background'},
    'worker.tasks.webhook.*': {'queue': 'webhook'},
    'check_analytics_alerts': {'queue': 'analytics'}
}

# Task time limits
task_time_limit = {
    'worker.tasks.analytics_cleanup.cleanup_with_analytics': 3600,  # 1 hour
    'worker.tasks.analytics_cleanup.generate_analytics_report': 600,  # 10 minutes
    'worker.tasks.cleanup.cleanup_expired_jobs': 1800,  # 30 minutes
}

# Task soft time limits (raises exception but doesn't kill task)
task_soft_time_limit = {
    'worker.tasks.analytics_cleanup.cleanup_with_analytics': 3000,  # 50 minutes
    'worker.tasks.analytics_cleanup.generate_analytics_report': 480,  # 8 minutes
    'worker.tasks.cleanup.cleanup_expired_jobs': 1500,  # 25 minutes
}