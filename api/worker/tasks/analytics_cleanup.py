"""
Analytics-aware cleanup task that preserves data for reporting while removing old logs
"""
import structlog
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from celery import Task
from sqlalchemy import text
from sqlalchemy.orm import Session

from worker.celery_app import app
from app.core.sync_database import get_sync_db, sync_engine
from app.models.database import ExtractionJob
from app.services.storage import StorageService, get_storage_service
from app.core.config import get_settings

logger = structlog.get_logger()


class AnalyticsCleanupTask(Task):
    """Task with analytics preservation during cleanup"""
    
    _db_engine = None
    _storage_service = None
    
    @property
    def db_engine(self):
        """Get synchronous database engine"""
        if self._db_engine is None:
            self._db_engine = sync_engine
        return self._db_engine
    
    @property
    def storage_service(self):
        """Get storage service instance"""
        if self._storage_service is None:
            self._storage_service = get_storage_service()
        return self._storage_service


@app.task(
    bind=True,
    base=AnalyticsCleanupTask,
    name="worker.tasks.analytics_cleanup.cleanup_with_analytics"
)
def cleanup_with_analytics(
    self,
    retention_days: Optional[int] = None,
    dry_run: bool = False
) -> Dict[str, Any]:
    """
    Clean up old extraction jobs while preserving analytics data.
    
    Args:
        retention_days: Number of days to retain jobs (default from settings)
        dry_run: If True, only report what would be deleted without actually deleting
        
    Returns:
        Dictionary with cleanup statistics
    """
    settings = get_settings()
    retention_days = retention_days or settings.job_retention_days or 7
    
    logger.info(
        "Starting analytics-aware cleanup",
        retention_days=retention_days,
        dry_run=dry_run
    )
    
    cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
    
    try:
        with next(get_sync_db()) as session:
            # First, get statistics about what will be cleaned
            stats = _get_cleanup_statistics(session, cutoff_date)
            
            if dry_run:
                logger.info("Dry run completed", statistics=stats)
                return {
                    "dry_run": True,
                    "statistics": stats,
                    "cutoff_date": cutoff_date.isoformat()
                }
            
            # Aggregate analytics data before deletion
            analytics_result = _aggregate_analytics_data(session, cutoff_date)
            
            # Get list of files to delete before removing database records
            files_to_delete = _get_files_to_delete(session, cutoff_date)
            
            # Execute the cleanup function
            cleanup_result = _execute_cleanup(session, retention_days)
            
            # Clean up storage files asynchronously
            files_deleted = _cleanup_storage_files(files_to_delete)
            
            result = {
                "dry_run": False,
                "cutoff_date": cutoff_date.isoformat(),
                "jobs_deleted": cleanup_result.get("jobs_deleted", 0),
                "webhooks_deleted": cleanup_result.get("webhooks_deleted", 0),
                "batch_items_deleted": cleanup_result.get("batch_items_deleted", 0),
                "analytics_rows_created": cleanup_result.get("analytics_rows_created", 0),
                "files_deleted": files_deleted,
                "files_failed": len(files_to_delete) - files_deleted,
                "statistics": stats
            }
            
            logger.info("Cleanup completed successfully", result=result)
            return result
            
    except Exception as e:
        logger.error("Error during analytics cleanup", error=str(e))
        raise


def _get_cleanup_statistics(session: Session, cutoff_date: datetime) -> Dict[str, Any]:
    """Get statistics about what will be cleaned up"""
    
    # Count jobs by status
    status_counts = session.execute(
        text("""
        SELECT status, COUNT(*) as count
        FROM extraction_jobs
        WHERE created_at < :cutoff_date
        GROUP BY status
        """),
        {"cutoff_date": cutoff_date}
    ).fetchall()
    
    # Calculate storage size that will be freed
    storage_stats = session.execute(
        text("""
        SELECT 
            COUNT(*) as total_jobs,
            COUNT(DISTINCT user_id) as unique_users,
            COUNT(DISTINCT api_key_id) as unique_api_keys,
            SUM(
                CASE 
                    WHEN result_data::text LIKE '%storage%' 
                    THEN jsonb_array_length(
                        COALESCE(result_data::jsonb->'storage'->'icons', '[]'::jsonb)
                    )
                    ELSE 0 
                END
            ) as total_icon_files,
            SUM(
                CASE 
                    WHEN result_data::text LIKE '%points_used%'
                    THEN (result_data::jsonb->>'points_used')::INTEGER
                    ELSE 1
                END
            ) as total_points_used
        FROM extraction_jobs
        WHERE created_at < :cutoff_date
        """),
        {"cutoff_date": cutoff_date}
    ).fetchone()
    
    return {
        "status_breakdown": {row[0]: row[1] for row in status_counts},
        "total_jobs": storage_stats[0] or 0,
        "unique_users": storage_stats[1] or 0,
        "unique_api_keys": storage_stats[2] or 0,
        "total_icon_files": storage_stats[3] or 0,
        "total_points_used": storage_stats[4] or 0
    }


def _aggregate_analytics_data(session: Session, cutoff_date: datetime) -> Dict[str, int]:
    """Aggregate analytics data before deletion"""
    
    # Call the PostgreSQL function to aggregate data
    result = session.execute(
        text("""
        SELECT aggregate_extraction_jobs(:start_date, :end_date)
        """),
        {
            "start_date": cutoff_date - timedelta(days=1),
            "end_date": cutoff_date
        }
    ).scalar()
    
    session.commit()
    
    return {"analytics_rows_created": result or 0}


def _get_files_to_delete(session: Session, cutoff_date: datetime) -> list:
    """Get list of storage keys for files to delete"""
    
    files_to_delete = []
    
    # Query jobs that will be deleted
    jobs = session.query(ExtractionJob).filter(
        ExtractionJob.created_at < cutoff_date
    ).all()
    
    for job in jobs:
        try:
            # Extract file keys from result_data
            if job.result_data and job.result_data.get("storage"):
                storage_data = job.result_data["storage"]
                
                # Icon files
                if storage_data.get("icons"):
                    files_to_delete.extend(storage_data["icons"].values())
                
                # Showcase file
                if storage_data.get("showcase"):
                    files_to_delete.append(storage_data["showcase"])
                
                # Metadata file
                if storage_data.get("metadata"):
                    files_to_delete.append(storage_data["metadata"])
            
            # Background removal intermediate results
            if job.intermediate_result and job.intermediate_result.get("storage_key"):
                files_to_delete.append(job.intermediate_result["storage_key"])
            
            # Final background application results
            if hasattr(job, 'result') and job.result and job.result.get("storage_key"):
                files_to_delete.append(job.result["storage_key"])
                
        except Exception as e:
            logger.warning(
                "Error extracting file keys from job",
                job_id=str(job.id),
                error=str(e)
            )
    
    return files_to_delete


def _execute_cleanup(session: Session, retention_days: int) -> Dict[str, int]:
    """Execute the database cleanup"""
    
    result = session.execute(
        text("SELECT * FROM cleanup_old_extraction_jobs(:retention_days)"),
        {"retention_days": retention_days}
    ).fetchone()
    
    session.commit()
    
    return {
        "jobs_deleted": result[0] if result else 0,
        "webhooks_deleted": result[1] if result else 0,
        "batch_items_deleted": result[2] if result else 0,
        "analytics_rows_created": result[3] if result else 0
    }


def _cleanup_storage_files(file_keys: list) -> int:
    """Clean up files from storage"""
    
    storage_service = get_storage_service()
    deleted_count = 0
    
    for key in file_keys:
        try:
            _delete_file_sync(storage_service, key)
            deleted_count += 1
        except Exception as e:
            logger.warning(
                "Failed to delete file",
                key=key,
                error=str(e)
            )
    
    return deleted_count


def _delete_file_sync(storage_service: StorageService, key: str):
    """Delete file from storage synchronously"""
    import asyncio
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(storage_service.delete_file(key))
    finally:
        loop.close()


@app.task(
    bind=True,
    base=AnalyticsCleanupTask,
    name="worker.tasks.analytics_cleanup.generate_analytics_report"
)
def generate_analytics_report(
    self,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    group_by: str = "day"  # day, week, month
) -> Dict[str, Any]:
    """
    Generate analytics report from aggregated data.
    
    Args:
        start_date: ISO format date string (default: 30 days ago)
        end_date: ISO format date string (default: today)
        group_by: Grouping period (day, week, month)
        
    Returns:
        Analytics report dictionary
    """
    if not start_date:
        start_date = (datetime.utcnow() - timedelta(days=30)).date().isoformat()
    if not end_date:
        end_date = datetime.utcnow().date().isoformat()
    
    try:
        with next(get_sync_db()) as session:
            # Get aggregated analytics
            if group_by == "month":
                query = text("""
                SELECT 
                    DATE_TRUNC('month', date) as period,
                    SUM(total_jobs) as total_jobs,
                    SUM(successful_jobs) as successful_jobs,
                    SUM(failed_jobs) as failed_jobs,
                    AVG(avg_processing_time_ms) as avg_processing_time,
                    SUM(total_icons_extracted) as total_icons,
                    SUM(total_points_used) as total_points,
                    COUNT(DISTINCT user_id) as unique_users,
                    COUNT(DISTINCT api_key_id) as unique_api_keys
                FROM extraction_analytics
                WHERE date >= :start_date AND date <= :end_date
                GROUP BY DATE_TRUNC('month', date)
                ORDER BY period
                """)
            elif group_by == "week":
                query = text("""
                SELECT 
                    DATE_TRUNC('week', date) as period,
                    SUM(total_jobs) as total_jobs,
                    SUM(successful_jobs) as successful_jobs,
                    SUM(failed_jobs) as failed_jobs,
                    AVG(avg_processing_time_ms) as avg_processing_time,
                    SUM(total_icons_extracted) as total_icons,
                    SUM(total_points_used) as total_points,
                    COUNT(DISTINCT user_id) as unique_users,
                    COUNT(DISTINCT api_key_id) as unique_api_keys
                FROM extraction_analytics
                WHERE date >= :start_date AND date <= :end_date
                GROUP BY DATE_TRUNC('week', date)
                ORDER BY period
                """)
            else:  # day
                query = text("""
                SELECT 
                    date as period,
                    SUM(total_jobs) as total_jobs,
                    SUM(successful_jobs) as successful_jobs,
                    SUM(failed_jobs) as failed_jobs,
                    AVG(avg_processing_time_ms) as avg_processing_time,
                    SUM(total_icons_extracted) as total_icons,
                    SUM(total_points_used) as total_points,
                    COUNT(DISTINCT user_id) as unique_users,
                    COUNT(DISTINCT api_key_id) as unique_api_keys
                FROM extraction_analytics
                WHERE date >= :start_date AND date <= :end_date
                GROUP BY date
                ORDER BY period
                """)
            
            results = session.execute(
                query,
                {"start_date": start_date, "end_date": end_date}
            ).fetchall()
            
            # Format results
            analytics_data = []
            for row in results:
                analytics_data.append({
                    "period": row[0].isoformat() if row[0] else None,
                    "total_jobs": row[1] or 0,
                    "successful_jobs": row[2] or 0,
                    "failed_jobs": row[3] or 0,
                    "success_rate": (
                        (row[2] / row[1] * 100) if row[1] > 0 else 0
                    ),
                    "avg_processing_time_ms": float(row[4]) if row[4] else 0,
                    "total_icons_extracted": row[5] or 0,
                    "total_points_used": row[6] or 0,
                    "unique_users": row[7] or 0,
                    "unique_api_keys": row[8] or 0
                })
            
            # Calculate summary statistics
            summary = {
                "total_jobs": sum(d["total_jobs"] for d in analytics_data),
                "total_successful": sum(d["successful_jobs"] for d in analytics_data),
                "total_failed": sum(d["failed_jobs"] for d in analytics_data),
                "overall_success_rate": (
                    sum(d["successful_jobs"] for d in analytics_data) / 
                    sum(d["total_jobs"] for d in analytics_data) * 100
                    if sum(d["total_jobs"] for d in analytics_data) > 0 else 0
                ),
                "total_icons": sum(d["total_icons_extracted"] for d in analytics_data),
                "total_points": sum(d["total_points_used"] for d in analytics_data),
                "avg_processing_time": (
                    sum(d["avg_processing_time_ms"] for d in analytics_data) / 
                    len(analytics_data)
                    if analytics_data else 0
                )
            }
            
            return {
                "start_date": start_date,
                "end_date": end_date,
                "group_by": group_by,
                "data": analytics_data,
                "summary": summary
            }
            
    except Exception as e:
        logger.error("Error generating analytics report", error=str(e))
        raise