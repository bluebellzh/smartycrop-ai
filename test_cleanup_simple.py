#!/usr/bin/env python
"""
Simple test script for database cleanup SQL functions
Tests the SQL functions directly without Celery
"""
import psycopg2
import json
import uuid
from datetime import datetime, timedelta
import random

# Database connection
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'iconextractor',
    'user': 'postgres',
    'password': 'postgres'
}


def create_test_data(conn, num_jobs=100):
    """Create test extraction jobs"""
    cur = conn.cursor()
    
    print(f"Creating {num_jobs} test extraction jobs...")
    
    # Create test users and API keys first
    user_ids = []
    api_key_ids = []
    
    # Insert test users
    for i in range(5):
        user_id = str(uuid.uuid4())
        cur.execute("""
            INSERT INTO users (id, email, auth_provider, status, role, points_balance, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """, (user_id, f'test{i}@example.com', 'email', 'active', 'user', 10, datetime.utcnow()))
        user_ids.append(user_id)
    
    # Insert test API keys
    for i in range(3):
        api_key_id = str(uuid.uuid4())
        cur.execute("""
            INSERT INTO api_keys (id, key_hash, name, is_active, created_at)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (id) DO NOTHING
        """, (api_key_id, f'hash_{i}', f'Test Key {i}', True, datetime.utcnow()))
        api_key_ids.append(api_key_id)
    
    # Create extraction jobs distributed over time
    jobs_created = 0
    for i in range(num_jobs):
        job_id = str(uuid.uuid4())
        
        # Distribute jobs over past 30 days
        days_ago = random.randint(0, 30)
        created_at = datetime.utcnow() - timedelta(days=days_ago, hours=random.randint(0, 23))
        
        # Random status
        status = random.choice(['COMPLETED', 'COMPLETED', 'COMPLETED', 'FAILED', 'CANCELLED'])
        
        # Job data
        grid_rows = random.randint(2, 6)
        grid_cols = random.randint(2, 6)
        processing_time = random.randint(500, 3000) if status == 'COMPLETED' else None
        
        # Result data for completed jobs
        result_data = None
        if status == 'COMPLETED':
            num_icons = grid_rows * grid_cols
            result_data = json.dumps({
                'icons': [f'icon_{j}.png' for j in range(num_icons)],
                'points_used': random.randint(1, 3),
                'storage': {
                    'icons': {f'icon_{j}': f'storage/icons/{uuid.uuid4()}.png' for j in range(num_icons)},
                    'showcase': f'storage/showcase/{uuid.uuid4()}.png',
                    'metadata': f'storage/metadata/{uuid.uuid4()}.json'
                }
            })
        
        error_message = 'Test error' if status == 'FAILED' else None
        
        cur.execute("""
            INSERT INTO extraction_jobs (
                id, status, created_at, updated_at,
                user_id, api_key_id,
                grid_rows, grid_cols,
                processing_time_ms, result_data,
                error_message, is_watermarked,
                processing_step
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
        """, (
            job_id, status, created_at, created_at,
            random.choice(user_ids), random.choice(api_key_ids),
            grid_rows, grid_cols,
            processing_time, result_data,
            error_message, False,
            'SINGLE'
        ))
        
        jobs_created += 1
        
        # Add webhook deliveries for some completed jobs
        if status == 'COMPLETED' and random.random() > 0.5:
            webhook_id = str(uuid.uuid4())
            cur.execute("""
                INSERT INTO webhook_deliveries (
                    id, job_id, url, payload,
                    attempt, status_code, success,
                    created_at
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s
                )
            """, (
                webhook_id, job_id,
                'https://example.com/webhook',
                json.dumps({'job_id': job_id, 'status': 'completed'}),
                1, 200, True,
                created_at
            ))
    
    conn.commit()
    print(f"Created {jobs_created} test jobs")
    return jobs_created


def test_cleanup_functions(conn):
    """Test the cleanup SQL functions"""
    cur = conn.cursor()
    
    print("\n=== Testing Database Cleanup Functions ===\n")
    
    # 1. Check current state
    print("1. Current database state:")
    cur.execute("SELECT COUNT(*) FROM extraction_jobs")
    total_jobs = cur.fetchone()[0]
    print(f"   Total extraction jobs: {total_jobs}")
    
    cur.execute("""
        SELECT COUNT(*) FROM extraction_jobs 
        WHERE created_at < NOW() - INTERVAL '7 days'
    """)
    old_jobs = cur.fetchone()[0]
    print(f"   Jobs older than 7 days: {old_jobs}")
    
    cur.execute("SELECT COUNT(*) FROM extraction_analytics")
    analytics_rows = cur.fetchone()[0]
    print(f"   Analytics rows: {analytics_rows}")
    
    # 2. Test aggregation function
    print("\n2. Testing aggregation function...")
    cutoff = datetime.utcnow() - timedelta(days=7)
    cur.execute("""
        SELECT aggregate_extraction_jobs(%s, %s)
    """, (cutoff - timedelta(days=1), cutoff))
    rows_created = cur.fetchone()[0]
    print(f"   Analytics rows created: {rows_created}")
    conn.commit()
    
    # 3. Check analytics data
    print("\n3. Checking analytics data:")
    cur.execute("""
        SELECT 
            date,
            SUM(total_jobs) as jobs,
            SUM(successful_jobs) as success,
            SUM(failed_jobs) as failed,
            AVG(avg_processing_time_ms) as avg_time
        FROM extraction_analytics
        WHERE date >= CURRENT_DATE - INTERVAL '10 days'
        GROUP BY date
        ORDER BY date DESC
        LIMIT 5
    """)
    
    print("   Recent analytics:")
    for row in cur.fetchall():
        date, jobs, success, failed, avg_time = row
        success_rate = (success / jobs * 100) if jobs > 0 else 0
        print(f"   {date}: {jobs} jobs, {success_rate:.1f}% success, {avg_time:.0f}ms avg")
    
    # 4. Test cleanup function
    print("\n4. Testing cleanup function...")
    cur.execute("SELECT * FROM cleanup_old_extraction_jobs(7)")
    result = cur.fetchone()
    if result:
        jobs_deleted, webhooks_deleted, batch_deleted, analytics_created = result
        print(f"   Jobs deleted: {jobs_deleted}")
        print(f"   Webhooks deleted: {webhooks_deleted}")
        print(f"   Batch items deleted: {batch_deleted}")
        print(f"   Analytics rows created: {analytics_created}")
    conn.commit()
    
    # 5. Verify cleanup
    print("\n5. Verifying cleanup results:")
    cur.execute("SELECT COUNT(*) FROM extraction_jobs")
    remaining_jobs = cur.fetchone()[0]
    print(f"   Remaining extraction jobs: {remaining_jobs}")
    print(f"   Jobs deleted: {total_jobs - remaining_jobs}")
    
    cur.execute("""
        SELECT COUNT(*) FROM extraction_jobs 
        WHERE created_at < NOW() - INTERVAL '7 days'
    """)
    old_jobs_after = cur.fetchone()[0]
    print(f"   Old jobs remaining: {old_jobs_after}")
    
    # 6. Test analytics views
    print("\n6. Testing analytics views:")
    
    # Daily view
    cur.execute("""
        SELECT COUNT(*) as days, 
               SUM(total_jobs) as total_jobs,
               SUM(total_icons_extracted) as total_icons
        FROM extraction_analytics_daily
        WHERE date >= CURRENT_DATE - INTERVAL '30 days'
    """)
    daily_stats = cur.fetchone()
    print(f"   Daily view - Days: {daily_stats[0]}, Jobs: {daily_stats[1]}, Icons: {daily_stats[2]}")
    
    # Monthly view
    cur.execute("""
        SELECT COUNT(*) as months,
               SUM(total_jobs) as total_jobs
        FROM extraction_analytics_monthly
    """)
    monthly_stats = cur.fetchone()
    print(f"   Monthly view - Months: {monthly_stats[0]}, Jobs: {monthly_stats[1]}")
    
    # 7. Test edge cases
    print("\n7. Testing edge cases:")
    
    # Cleanup with no old data
    print("   Testing cleanup with 100 day retention (should delete nothing)...")
    cur.execute("SELECT * FROM cleanup_old_extraction_jobs(100)")
    result = cur.fetchone()
    print(f"   Result: {result}")
    conn.commit()
    
    # Create and immediately cleanup
    print("   Creating recent job and testing cleanup...")
    job_id = str(uuid.uuid4())
    cur.execute("""
        INSERT INTO extraction_jobs (
            id, status, created_at, updated_at, processing_step
        ) VALUES (%s, %s, %s, %s, %s)
    """, (job_id, 'COMPLETED', datetime.utcnow(), datetime.utcnow(), 'SINGLE'))
    conn.commit()
    
    cur.execute("SELECT * FROM cleanup_old_extraction_jobs(0)")
    result = cur.fetchone()
    print(f"   Cleanup with 0 day retention: {result}")
    conn.commit()
    
    print("\n✅ All tests completed!")


def main():
    """Main test runner"""
    conn = None
    try:
        # Connect to database
        print("Connecting to database...")
        conn = psycopg2.connect(**DB_CONFIG)
        
        # Create test data
        create_test_data(conn, num_jobs=200)
        
        # Run tests
        test_cleanup_functions(conn)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if conn:
            conn.rollback()
        raise
    finally:
        if conn:
            conn.close()
            print("\nDatabase connection closed.")


if __name__ == "__main__":
    main()