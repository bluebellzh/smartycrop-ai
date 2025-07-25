#!/usr/bin/env python
"""
Management script for analytics-aware cleanup operations
"""
import click
import asyncio
from datetime import datetime, timedelta
from typing import Optional
import json
from tabulate import tabulate

from app.core.database import SessionLocal
from app.core.config import get_settings
from worker.tasks.analytics_cleanup import (
    cleanup_with_analytics,
    generate_analytics_report
)


@click.group()
def cli():
    """Manage extraction job cleanup and analytics"""
    pass


@cli.command()
@click.option(
    '--retention-days', '-r',
    default=7,
    help='Number of days to retain extraction jobs'
)
@click.option(
    '--dry-run',
    is_flag=True,
    help='Show what would be deleted without actually deleting'
)
@click.option(
    '--force',
    is_flag=True,
    help='Skip confirmation prompt'
)
def cleanup(retention_days: int, dry_run: bool, force: bool):
    """Clean up old extraction jobs while preserving analytics"""
    
    settings = get_settings()
    cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
    
    click.echo(f"🧹 Cleanup Configuration:")
    click.echo(f"  - Retention days: {retention_days}")
    click.echo(f"  - Cutoff date: {cutoff_date.strftime('%Y-%m-%d %H:%M:%S UTC')}")
    click.echo(f"  - Dry run: {'Yes' if dry_run else 'No'}")
    click.echo()
    
    if not force and not dry_run:
        if not click.confirm("Do you want to proceed with the cleanup?"):
            click.echo("Cleanup cancelled.")
            return
    
    click.echo("Running cleanup task...")
    
    try:
        # Execute cleanup task
        result = cleanup_with_analytics.apply(
            kwargs={
                'retention_days': retention_days,
                'dry_run': dry_run
            }
        ).get(timeout=300)  # 5 minute timeout
        
        # Display results
        click.echo("\n📊 Cleanup Results:")
        click.echo(f"  - Cutoff date: {result['cutoff_date']}")
        
        if dry_run:
            click.echo("\n🔍 Dry Run Statistics:")
            stats = result['statistics']
            click.echo(f"  - Total jobs to delete: {stats['total_jobs']:,}")
            click.echo(f"  - Unique users affected: {stats['unique_users']:,}")
            click.echo(f"  - Total icon files: {stats['total_icon_files']:,}")
            click.echo(f"  - Total points used: {stats['total_points_used']:,}")
            
            if stats['status_breakdown']:
                click.echo("\n  Status breakdown:")
                for status, count in stats['status_breakdown'].items():
                    click.echo(f"    - {status}: {count:,}")
        else:
            click.echo(f"  - Jobs deleted: {result['jobs_deleted']:,}")
            click.echo(f"  - Webhooks deleted: {result['webhooks_deleted']:,}")
            click.echo(f"  - Batch items deleted: {result['batch_items_deleted']:,}")
            click.echo(f"  - Analytics rows created: {result['analytics_rows_created']:,}")
            click.echo(f"  - Files deleted: {result['files_deleted']:,}")
            click.echo(f"  - Files failed: {result['files_failed']:,}")
        
        click.echo("\n✅ Cleanup completed successfully!")
        
    except Exception as e:
        click.echo(f"\n❌ Error during cleanup: {str(e)}", err=True)
        raise click.Abort()


@cli.command()
@click.option(
    '--start-date', '-s',
    help='Start date (YYYY-MM-DD)',
    default=(datetime.utcnow() - timedelta(days=30)).strftime('%Y-%m-%d')
)
@click.option(
    '--end-date', '-e',
    help='End date (YYYY-MM-DD)',
    default=datetime.utcnow().strftime('%Y-%m-%d')
)
@click.option(
    '--group-by', '-g',
    type=click.Choice(['day', 'week', 'month']),
    default='day',
    help='Grouping period for analytics'
)
@click.option(
    '--format', '-f',
    type=click.Choice(['table', 'json', 'csv']),
    default='table',
    help='Output format'
)
def analytics(start_date: str, end_date: str, group_by: str, format: str):
    """Generate analytics report from aggregated data"""
    
    click.echo(f"📊 Generating Analytics Report")
    click.echo(f"  - Period: {start_date} to {end_date}")
    click.echo(f"  - Grouping: {group_by}")
    click.echo()
    
    try:
        # Execute analytics task
        result = generate_analytics_report.apply(
            kwargs={
                'start_date': start_date,
                'end_date': end_date,
                'group_by': group_by
            }
        ).get(timeout=60)
        
        if format == 'json':
            click.echo(json.dumps(result, indent=2))
        elif format == 'csv':
            # Output as CSV
            import csv
            import sys
            
            if result['data']:
                writer = csv.DictWriter(
                    sys.stdout,
                    fieldnames=result['data'][0].keys()
                )
                writer.writeheader()
                writer.writerows(result['data'])
        else:  # table format
            # Display summary
            click.echo("📈 Summary Statistics:")
            summary = result['summary']
            click.echo(f"  - Total jobs: {summary['total_jobs']:,}")
            click.echo(f"  - Success rate: {summary['overall_success_rate']:.1f}%")
            click.echo(f"  - Total icons extracted: {summary['total_icons']:,}")
            click.echo(f"  - Total points used: {summary['total_points']:,}")
            click.echo(f"  - Avg processing time: {summary['avg_processing_time']:.0f}ms")
            click.echo()
            
            # Display detailed data
            if result['data']:
                headers = {
                    'period': 'Period',
                    'total_jobs': 'Jobs',
                    'successful_jobs': 'Success',
                    'failed_jobs': 'Failed',
                    'success_rate': 'Rate %',
                    'avg_processing_time_ms': 'Avg Time (ms)',
                    'total_icons_extracted': 'Icons',
                    'total_points_used': 'Points',
                    'unique_users': 'Users',
                    'unique_api_keys': 'API Keys'
                }
                
                # Format data for display
                table_data = []
                for row in result['data']:
                    table_data.append([
                        row['period'][:10] if group_by == 'day' else row['period'][:7],
                        f"{row['total_jobs']:,}",
                        f"{row['successful_jobs']:,}",
                        f"{row['failed_jobs']:,}",
                        f"{row['success_rate']:.1f}",
                        f"{row['avg_processing_time_ms']:.0f}",
                        f"{row['total_icons_extracted']:,}",
                        f"{row['total_points_used']:,}",
                        row['unique_users'],
                        row['unique_api_keys']
                    ])
                
                click.echo("📊 Detailed Analytics:")
                click.echo(tabulate(
                    table_data,
                    headers=list(headers.values()),
                    tablefmt='grid'
                ))
        
    except Exception as e:
        click.echo(f"\n❌ Error generating analytics: {str(e)}", err=True)
        raise click.Abort()


@cli.command()
@click.option(
    '--days', '-d',
    default=7,
    help='Check jobs older than N days'
)
def check(days: int):
    """Check what would be cleaned up without running cleanup"""
    
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    click.echo(f"🔍 Checking jobs older than {days} days")
    click.echo(f"   (created before {cutoff_date.strftime('%Y-%m-%d %H:%M:%S UTC')})")
    click.echo()
    
    # Run dry-run cleanup to get statistics
    result = cleanup_with_analytics.apply(
        kwargs={
            'retention_days': days,
            'dry_run': True
        }
    ).get(timeout=60)
    
    stats = result['statistics']
    
    click.echo(f"📊 Summary:")
    click.echo(f"  - Total jobs: {stats['total_jobs']:,}")
    click.echo(f"  - Unique users: {stats['unique_users']:,}")
    click.echo(f"  - Unique API keys: {stats['unique_api_keys']:,}")
    click.echo(f"  - Total icon files: {stats['total_icon_files']:,}")
    click.echo(f"  - Total points consumed: {stats['total_points_used']:,}")
    
    if stats['status_breakdown']:
        click.echo("\n📈 Jobs by status:")
        for status, count in stats['status_breakdown'].items():
            click.echo(f"  - {status}: {count:,}")
    
    # Calculate estimated storage savings
    avg_file_size_mb = 0.5  # Estimated average file size
    estimated_storage_mb = stats['total_icon_files'] * avg_file_size_mb
    
    click.echo(f"\n💾 Estimated storage to free: {estimated_storage_mb:.1f} MB")
    click.echo(f"\n💡 Run 'python manage_cleanup.py cleanup -r {days}' to delete these jobs")


@cli.command()
def schedule():
    """Show current cleanup schedule"""
    
    from worker.celerybeat_schedule import beat_schedule
    
    click.echo("⏰ Current Cleanup Schedule:\n")
    
    for task_name, config in beat_schedule.items():
        if 'cleanup' in task_name or 'analytics' in task_name:
            click.echo(f"📌 {task_name}")
            click.echo(f"   Task: {config['task']}")
            
            # Format schedule
            schedule = config['schedule']
            if hasattr(schedule, 'human_readable'):
                click.echo(f"   Schedule: {schedule.human_readable}")
            else:
                click.echo(f"   Schedule: {schedule}")
            
            # Show kwargs if any
            if 'kwargs' in config:
                click.echo(f"   Parameters: {json.dumps(config['kwargs'])}")
            
            click.echo()


if __name__ == '__main__':
    cli()