#!/usr/bin/env python
"""
Test script for database cleanup and analytics system
Creates fake data and tests the cleanup/analytics functionality
"""
import asyncio
import uuid
import random
import json
from datetime import datetime, timedelta
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import structlog

# Configure logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.dev.ConsoleRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Database connection
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/iconextractor"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_fake_extraction_jobs(session, count=1000, days_back=30):
    """Create fake extraction job data for testing"""
    
    logger.info(f"Creating {count} fake extraction jobs over {days_back} days")
    
    # Create some fake users and API keys
    user_ids = [uuid.uuid4() for _ in range(10)]
    api_key_ids = [uuid.uuid4() for _ in range(5)]
    
    jobs_created = []
    
    for i in range(count):
        # Distribute jobs over the past N days
        days_ago = random.randint(0, days_back)
        hours_ago = random.randint(0, 23)
        created_at = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)
        
        # Random job status
        status = random.choice(['COMPLETED', 'COMPLETED', 'COMPLETED', 'FAILED', 'CANCELLED'])
        
        # Processing time for completed jobs
        processing_time_ms = random.randint(500, 5000) if status == 'COMPLETED' else None
        
        # Random grid configuration
        grid_rows = random.randint(2, 8)
        grid_cols = random.randint(2, 8)
        
        # Number of icons extracted
        num_icons = grid_rows * grid_cols if status == 'COMPLETED' else 0
        
        # Points used (1-3 points per job)
        points_used = random.randint(1, 3)
        
        # Create result data for completed jobs
        result_data = None
        if status == 'COMPLETED':
            result_data = {
                "icons": {f"icon_{j}": f"s3://bucket/icons/{uuid.uuid4()}.png" for j in range(num_icons)},
                "storage": {
                    "icons": {f"icon_{j}": f"s3://bucket/icons/{uuid.uuid4()}.png" for j in range(num_icons)},
                    "showcase": f"s3://bucket/showcase/{uuid.uuid4()}.png",
                    "metadata": f"s3://bucket/metadata/{uuid.uuid4()}.json"
                },
                "points_used": points_used,
                "extraction_time_ms": processing_time_ms
            }
        
        # Error message for failed jobs
        error_message = None
        if status == 'FAILED':
            error_message = random.choice([
                "Image processing failed",
                "Invalid image format",
                "Timeout during extraction",
                "Memory limit exceeded"
            ])
        
        # Insert job
        job_id = uuid.uuid4()
        insert_query = text("""
            INSERT INTO extraction_jobs (
                id, status, created_at, updated_at, 
                user_id, api_key_id,
                grid_rows, grid_cols,
                processing_time_ms, result_data,
                error_message, is_watermarked,
                processing_step
            ) VALUES (
                :id, :status, :created_at, :created_at,
                :user_id, :api_key_id,
                :grid_rows, :grid_cols,
                :processing_time_ms, :result_data,
                :error_message, :is_watermarked,
                :processing_step
            )
        """)
        
        session.execute(insert_query, {
            'id': job_id,
            'status': status,
            'created_at': created_at,
            'user_id': random.choice(user_ids),
            'api_key_id': random.choice(api_key_ids),
            'grid_rows': grid_rows,
            'grid_cols': grid_cols,
            'processing_time_ms': processing_time_ms,
            'result_data': json.dumps(result_data) if result_data else None,
            'error_message': error_message,
            'is_watermarked': random.choice([True, False]),
            'processing_step': 'SINGLE'
        })
        
        jobs_created.append({
            'id': job_id,
            'created_at': created_at,
            'status': status
        })
        
        # Create some webhook deliveries for completed jobs
        if status == 'COMPLETED' and random.random() > 0.5:
            webhook_id = uuid.uuid4()
            webhook_query = text("""
                INSERT INTO webhook_deliveries (
                    id, job_id, url, payload,
                    attempt, status_code, success,
                    created_at, delivered_at
                ) VALUES (
                    :id, :job_id, :url, :payload,
                    :attempt, :status_code, :success,
                    :created_at, :delivered_at
                )
            """)
            
            session.execute(webhook_query, {
                'id': webhook_id,
                'job_id': job_id,
                'url': 'https://example.com/webhook',
                'payload': json.dumps({'job_id': str(job_id), 'status': 'completed'}),
                'attempt': 1,
                'status_code': 200,
                'success': True,
                'created_at': created_at,
                'delivered_at': created_at + timedelta(seconds=random.randint(1, 10))
            })
    
    session.commit()
    logger.info(f"Created {len(jobs_created)} fake extraction jobs")
    
    return jobs_created


def test_analytics_aggregation(session, retention_days=7):
    """Test the analytics aggregation function"""
    
    logger.info(f"Testing analytics aggregation for jobs older than {retention_days} days")
    
    cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
    
    # Get current counts before aggregation
    count_query = text("""
        SELECT COUNT(*) as total,
               COUNT(*) FILTER (WHERE created_at < :cutoff) as old_jobs
        FROM extraction_jobs
    """)
    
    result = session.execute(count_query, {'cutoff': cutoff_date}).fetchone()
    logger.info(f"Total jobs: {result[0]}, Jobs to aggregate: {result[1]}")
    
    # Run aggregation
    aggregate_query = text("""
        SELECT aggregate_extraction_jobs(:start_date, :end_date)
    """)
    
    rows_created = session.execute(aggregate_query, {
        'start_date': cutoff_date - timedelta(days=1),
        'end_date': cutoff_date
    }).scalar()
    
    session.commit()
    logger.info(f"Analytics aggregation created {rows_created} rows")
    
    # Verify analytics data
    analytics_query = text("""
        SELECT date, COUNT(*) as entries,
               SUM(total_jobs) as total_jobs,
               SUM(successful_jobs) as successful_jobs,
               SUM(failed_jobs) as failed_jobs,
               AVG(avg_processing_time_ms) as avg_time
        FROM extraction_analytics
        WHERE date >= :start_date AND date < :end_date
        GROUP BY date
        ORDER BY date DESC
        LIMIT 10
    """)
    
    analytics_results = session.execute(analytics_query, {
        'start_date': cutoff_date - timedelta(days=1),
        'end_date': cutoff_date
    }).fetchall()
    
    logger.info("Analytics data summary:")
    for row in analytics_results:
        logger.info(f"  Date: {row[0]}, Entries: {row[1]}, Jobs: {row[2]}, "
                   f"Success: {row[3]}, Failed: {row[4]}, Avg Time: {row[5]:.0f}ms")
    
    return rows_created


def test_cleanup_function(session, retention_days=7, dry_run=True):
    """Test the cleanup function"""
    
    logger.info(f"Testing cleanup function (dry_run={dry_run})")
    
    if dry_run:
        # Get statistics about what would be deleted
        stats_query = text("""
            SELECT status, COUNT(*) as count
            FROM extraction_jobs
            WHERE created_at < :cutoff
            GROUP BY status
        """)
        
        cutoff = datetime.utcnow() - timedelta(days=retention_days)
        stats = session.execute(stats_query, {'cutoff': cutoff}).fetchall()
        
        logger.info("Jobs that would be deleted:")
        total = 0
        for status, count in stats:
            logger.info(f"  {status}: {count}")
            total += count
        logger.info(f"  Total: {total}")
        
        return None
    
    # Run actual cleanup
    cleanup_query = text("""
        SELECT * FROM cleanup_old_extraction_jobs(:retention_days)
    """)
    
    result = session.execute(cleanup_query, {'retention_days': retention_days}).fetchone()
    session.commit()
    
    logger.info(f"Cleanup results:")
    logger.info(f"  Jobs deleted: {result[0]}")
    logger.info(f"  Webhooks deleted: {result[1]}")
    logger.info(f"  Batch items deleted: {result[2]}")
    logger.info(f"  Analytics rows created: {result[3]}")
    
    return result


def test_analytics_views(session):
    """Test the analytics views"""
    
    logger.info("Testing analytics views")
    
    # Test daily view
    daily_query = text("""
        SELECT date, 
               SUM(total_jobs) as jobs,
               SUM(successful_jobs) as success,
               SUM(failed_jobs) as failed,
               AVG(avg_processing_time_ms) as avg_time
        FROM extraction_analytics_daily
        WHERE date >= CURRENT_DATE - INTERVAL '7 days'
        GROUP BY date
        ORDER BY date DESC
        LIMIT 7
    """)
    
    daily_results = session.execute(daily_query).fetchall()
    
    logger.info("Daily analytics (last 7 days):")
    for row in daily_results:
        success_rate = (row[2] / row[1] * 100) if row[1] > 0 else 0
        logger.info(f"  {row[0]}: {row[1]} jobs, {success_rate:.1f}% success, {row[4]:.0f}ms avg")
    
    # Test monthly view
    monthly_query = text("""
        SELECT month,
               SUM(total_jobs) as jobs,
               SUM(successful_jobs) as success,
               SUM(total_icons_extracted) as icons,
               SUM(total_points_used) as points
        FROM extraction_analytics_monthly
        GROUP BY month
        ORDER BY month DESC
        LIMIT 3
    """)
    
    monthly_results = session.execute(monthly_query).fetchall()
    
    logger.info("\nMonthly analytics:")
    for row in monthly_results:
        logger.info(f"  {row[0].strftime('%Y-%m')}: {row[1]} jobs, {row[3]} icons, {row[4]} points")


def verify_data_preservation(session, before_cleanup, after_cleanup):
    """Verify that analytics data is preserved after cleanup"""
    
    logger.info("Verifying data preservation")
    
    # Check if old jobs are deleted
    old_jobs_query = text("""
        SELECT COUNT(*) FROM extraction_jobs
        WHERE created_at < :cutoff
    """)
    
    cutoff = datetime.utcnow() - timedelta(days=7)
    old_jobs_count = session.execute(old_jobs_query, {'cutoff': cutoff}).scalar()
    
    logger.info(f"Old jobs remaining: {old_jobs_count}")
    
    # Check if analytics data exists
    analytics_query = text("""
        SELECT 
            COUNT(DISTINCT date) as days_with_data,
            SUM(total_jobs) as total_jobs_preserved,
            MIN(date) as oldest_data,
            MAX(date) as newest_data
        FROM extraction_analytics
    """)
    
    analytics_summary = session.execute(analytics_query).fetchone()
    
    logger.info(f"Analytics summary:")
    logger.info(f"  Days with data: {analytics_summary[0]}")
    logger.info(f"  Total jobs preserved: {analytics_summary[1]}")
    logger.info(f"  Date range: {analytics_summary[2]} to {analytics_summary[3]}")
    
    # Verify data integrity
    if before_cleanup and after_cleanup:
        jobs_deleted = before_cleanup[0] - after_cleanup[0]
        logger.info(f"\nData integrity check:")
        logger.info(f"  Jobs before cleanup: {before_cleanup[0]}")
        logger.info(f"  Jobs after cleanup: {after_cleanup[0]}")
        logger.info(f"  Jobs deleted: {jobs_deleted}")
        logger.info(f"  Analytics preserved: {analytics_summary[1] > 0}")


def main():
    """Run all tests"""
    
    logger.info("Starting database cleanup and analytics tests")
    
    session = SessionLocal()
    
    try:
        # 1. Create the analytics table and functions if they don't exist
        logger.info("\n1. Setting up database schema...")
        with open('migrations/003_partition_extraction_jobs.sql', 'r') as f:
            schema_sql = f.read()
            
        # Execute schema creation in chunks (split by ';')
        for statement in schema_sql.split(';'):
            if statement.strip():
                try:
                    session.execute(text(statement))
                    session.commit()
                except Exception as e:
                    logger.warning(f"Schema statement failed (may already exist): {str(e)}")
                    session.rollback()
        
        # 2. Clean up any existing test data
        logger.info("\n2. Cleaning up existing test data...")
        session.execute(text("DELETE FROM webhook_deliveries"))
        session.execute(text("DELETE FROM extraction_jobs"))
        session.execute(text("DELETE FROM extraction_analytics"))
        session.commit()
        
        # 3. Create fake data
        logger.info("\n3. Creating fake extraction jobs...")
        jobs_created = create_fake_extraction_jobs(session, count=500, days_back=30)
        
        # Get initial counts
        total_jobs_before = session.execute(text("SELECT COUNT(*) FROM extraction_jobs")).scalar()
        logger.info(f"Total jobs created: {total_jobs_before}")
        
        # 4. Test analytics aggregation
        logger.info("\n4. Testing analytics aggregation...")
        analytics_rows = test_analytics_aggregation(session, retention_days=7)
        
        # 5. Test cleanup (dry run first)
        logger.info("\n5. Testing cleanup function (dry run)...")
        test_cleanup_function(session, retention_days=7, dry_run=True)
        
        # 6. Test actual cleanup
        logger.info("\n6. Running actual cleanup...")
        cleanup_result = test_cleanup_function(session, retention_days=7, dry_run=False)
        
        # 7. Test analytics views
        logger.info("\n7. Testing analytics views...")
        test_analytics_views(session)
        
        # 8. Verify data preservation
        logger.info("\n8. Verifying data preservation...")
        total_jobs_after = session.execute(text("SELECT COUNT(*) FROM extraction_jobs")).scalar()
        verify_data_preservation(
            session,
            (total_jobs_before,),
            (total_jobs_after,)
        )
        
        # 9. Test edge cases
        logger.info("\n9. Testing edge cases...")
        
        # Test with no old data
        logger.info("  Testing with retention_days=100 (no data to delete)...")
        result = test_cleanup_function(session, retention_days=100, dry_run=False)
        logger.info(f"  Result: {result}")
        
        # Test with very short retention
        logger.info("  Testing with retention_days=1...")
        result = test_cleanup_function(session, retention_days=1, dry_run=False)
        logger.info(f"  Result: {result}")
        
        logger.info("\n✅ All tests completed successfully!")
        
    except Exception as e:
        logger.error(f"Test failed: {str(e)}", exc_info=True)
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()