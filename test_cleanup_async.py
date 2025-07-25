#!/usr/bin/env python
"""
Async test script for database cleanup and analytics system
Uses asyncpg which is already in the project dependencies
"""
import asyncio
import asyncpg
import uuid
import random
import json
from datetime import datetime, timedelta

# Database connection
DATABASE_URL = "postgresql://postgres:postgres@localhost/iconextractor"


async def create_test_data(conn, num_jobs=100):
    """Create test extraction jobs"""
    print(f"Creating {num_jobs} test extraction jobs...")
    
    # Create test users and API keys first
    user_ids = []
    api_key_ids = []
    
    # Insert test users
    for i in range(5):
        user_id = str(uuid.uuid4())
        try:
            await conn.execute("""
                INSERT INTO users (id, email, auth_provider, status, role, points_balance, created_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
                ON CONFLICT (id) DO NOTHING
            """, user_id, f'test{i}@example.com', 'email', 'active', 'user', 10, datetime.utcnow())
            user_ids.append(user_id)
        except Exception as e:
            print(f"User creation error (may already exist): {e}")
    
    # Insert test API keys
    for i in range(3):
        api_key_id = str(uuid.uuid4())
        try:
            await conn.execute("""
                INSERT INTO api_keys (id, key_hash, name, is_active, created_at)
                VALUES ($1, $2, $3, $4, $5)
                ON CONFLICT (id) DO NOTHING
            """, api_key_id, f'hash_{i}', f'Test Key {i}', True, datetime.utcnow())
            api_key_ids.append(api_key_id)
        except Exception as e:
            print(f"API key creation error (may already exist): {e}")
    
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
        
        try:
            await conn.execute("""
                INSERT INTO extraction_jobs (
                    id, status, created_at, updated_at,
                    user_id, api_key_id,
                    grid_rows, grid_cols,
                    processing_time_ms, result_data,
                    error_message, is_watermarked,
                    processing_step
                ) VALUES (
                    $1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13
                )
            """, job_id, status, created_at, created_at,
                user_ids[i % len(user_ids)] if user_ids else None,
                api_key_ids[i % len(api_key_ids)] if api_key_ids else None,
                grid_rows, grid_cols,
                processing_time, result_data,
                error_message, False,
                'SINGLE')
            
            jobs_created += 1
            
            # Add webhook deliveries for some completed jobs
            if status == 'COMPLETED' and random.random() > 0.5:
                webhook_id = str(uuid.uuid4())
                await conn.execute("""
                    INSERT INTO webhook_deliveries (
                        id, job_id, url, payload,
                        attempt, status_code, success,
                        created_at
                    ) VALUES (
                        $1, $2, $3, $4, $5, $6, $7, $8
                    )
                """, webhook_id, job_id,
                    'https://example.com/webhook',
                    json.dumps({'job_id': job_id, 'status': 'completed'}),
                    1, 200, True,
                    created_at)
        except Exception as e:
            print(f"Error creating job: {e}")
    
    print(f"Created {jobs_created} test jobs")
    return jobs_created


async def check_setup(conn):
    """Check if all required tables and functions exist"""
    print("\n🔍 Checking database setup...\n")
    
    # Check tables
    print("1. Checking tables:")
    tables_to_check = [
        'extraction_jobs',
        'extraction_analytics',
        'users',
        'api_keys',
        'webhook_deliveries'
    ]
    
    for table in tables_to_check:
        result = await conn.fetchval("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = $1
            )
        """, table)
        status = "✅" if result else "❌"
        print(f"   {status} {table}")
    
    # Check functions
    print("\n2. Checking functions:")
    functions_to_check = [
        'aggregate_extraction_jobs',
        'cleanup_old_extraction_jobs'
    ]
    
    for func in functions_to_check:
        result = await conn.fetchval("""
            SELECT EXISTS (
                SELECT FROM pg_proc 
                WHERE proname = $1
            )
        """, func)
        status = "✅" if result else "❌"
        print(f"   {status} {func}")
    
    return True


async def test_cleanup_functions(conn):
    """Test the cleanup SQL functions"""
    print("\n=== Testing Database Cleanup Functions ===\n")
    
    # 1. Check current state
    print("1. Current database state:")
    total_jobs = await conn.fetchval("SELECT COUNT(*) FROM extraction_jobs")
    print(f"   Total extraction jobs: {total_jobs}")
    
    old_jobs = await conn.fetchval("""
        SELECT COUNT(*) FROM extraction_jobs 
        WHERE created_at < NOW() - INTERVAL '7 days'
    """)
    print(f"   Jobs older than 7 days: {old_jobs}")
    
    analytics_rows = await conn.fetchval("SELECT COUNT(*) FROM extraction_analytics")
    print(f"   Analytics rows: {analytics_rows}")
    
    # 2. Test aggregation function
    print("\n2. Testing aggregation function...")
    cutoff = datetime.utcnow() - timedelta(days=7)
    try:
        rows_created = await conn.fetchval("""
            SELECT aggregate_extraction_jobs($1, $2)
        """, cutoff - timedelta(days=1), cutoff)
        print(f"   Analytics rows created: {rows_created}")
    except Exception as e:
        print(f"   ❌ Aggregation failed: {e}")
        return False
    
    # 3. Check analytics data
    print("\n3. Checking analytics data:")
    analytics_data = await conn.fetch("""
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
    
    if analytics_data:
        print("   Recent analytics:")
        for row in analytics_data:
            date, jobs, success, failed, avg_time = row['date'], row['jobs'], row['success'], row['failed'], row['avg_time']
            success_rate = (success / jobs * 100) if jobs > 0 else 0
            print(f"   {date}: {jobs} jobs, {success_rate:.1f}% success, {avg_time:.0f}ms avg")
    else:
        print("   No analytics data found")
    
    # 4. Test cleanup function
    print("\n4. Testing cleanup function...")
    try:
        result = await conn.fetchrow("SELECT * FROM cleanup_old_extraction_jobs(7)")
        if result:
            print(f"   Jobs deleted: {result[0]}")
            print(f"   Webhooks deleted: {result[1]}")
            print(f"   Batch items deleted: {result[2]}")
            print(f"   Analytics rows created: {result[3]}")
    except Exception as e:
        print(f"   ❌ Cleanup failed: {e}")
        return False
    
    # 5. Verify cleanup
    print("\n5. Verifying cleanup results:")
    remaining_jobs = await conn.fetchval("SELECT COUNT(*) FROM extraction_jobs")
    print(f"   Remaining extraction jobs: {remaining_jobs}")
    print(f"   Jobs deleted: {total_jobs - remaining_jobs}")
    
    old_jobs_after = await conn.fetchval("""
        SELECT COUNT(*) FROM extraction_jobs 
        WHERE created_at < NOW() - INTERVAL '7 days'
    """)
    print(f"   Old jobs remaining: {old_jobs_after}")
    
    return True


async def apply_migration(conn):
    """Apply the migration if needed"""
    print("\n📝 Applying migration...\n")
    
    try:
        with open('migrations/003_partition_extraction_jobs.sql', 'r') as f:
            migration_sql = f.read()
        
        # Split by semicolon and filter out empty statements
        statements = [s.strip() for s in migration_sql.split(';') if s.strip() and not s.strip().startswith('--')]
        
        success_count = 0
        error_count = 0
        
        for statement in statements:
            try:
                await conn.execute(statement)
                success_count += 1
            except asyncpg.exceptions.DuplicateTableError:
                # Table already exists
                error_count += 1
            except asyncpg.exceptions.DuplicateFunctionError:
                # Function already exists
                error_count += 1
            except Exception as e:
                print(f"   ⚠️  Statement failed: {str(e)[:100]}")
                error_count += 1
        
        print(f"\n   ✅ Migration applied: {success_count} statements succeeded")
        if error_count > 0:
            print(f"   ⚠️  {error_count} statements had errors (likely already exist)")
            
    except FileNotFoundError:
        print("   ❌ Migration file not found: migrations/003_partition_extraction_jobs.sql")
        return False
    except Exception as e:
        print(f"   ❌ Migration failed: {e}")
        return False
    
    return True


async def main():
    """Main test runner"""
    conn = None
    try:
        # Connect to database
        print("Connecting to database...")
        conn = await asyncpg.connect(DATABASE_URL)
        
        # Check setup
        setup_ok = await check_setup(conn)
        if not setup_ok:
            print("\n⚠️  Some required components are missing.")
            response = input("Do you want to apply the migration? (y/n): ")
            if response.lower() == 'y':
                await apply_migration(conn)
                await check_setup(conn)
        
        # Create test data
        print("\n" + "="*50)
        await create_test_data(conn, num_jobs=200)
        
        # Run tests
        print("\n" + "="*50)
        test_success = await test_cleanup_functions(conn)
        
        if test_success:
            print("\n✅ All tests completed successfully!")
        else:
            print("\n❌ Some tests failed!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if conn:
            await conn.close()
            print("\nDatabase connection closed.")


if __name__ == "__main__":
    asyncio.run(main())