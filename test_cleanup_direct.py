#!/usr/bin/env python
"""
Direct test of cleanup functions using subprocess to call psql
Works without Python dependencies
"""
import subprocess
import json
import uuid
from datetime import datetime, timedelta
import random
import os

# Database connection parameters
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_PORT = os.environ.get('DB_PORT', '5432')
DB_NAME = os.environ.get('DB_NAME', 'iconextractor')
DB_USER = os.environ.get('DB_USER', 'postgres')
DB_PASS = os.environ.get('DB_PASS', 'postgres')

# Set PGPASSWORD environment variable
os.environ['PGPASSWORD'] = DB_PASS


def execute_sql(sql, return_output=True):
    """Execute SQL using psql command"""
    cmd = [
        'psql',
        '-h', DB_HOST,
        '-p', DB_PORT,
        '-U', DB_USER,
        '-d', DB_NAME,
        '-t',  # Tuples only
        '-c', sql
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        if return_output:
            return result.stdout.strip()
        return True
    except subprocess.CalledProcessError as e:
        print(f"SQL Error: {e.stderr}")
        return None if return_output else False


def execute_sql_file(filename):
    """Execute SQL file using psql command"""
    cmd = [
        'psql',
        '-h', DB_HOST,
        '-p', DB_PORT,
        '-U', DB_USER,
        '-d', DB_NAME,
        '-f', filename
    ]
    
    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"SQL File Error: {e.stderr}")
        return False


def test_connection():
    """Test database connection"""
    print("Testing database connection...")
    result = execute_sql("SELECT version()")
    if result:
        print(f"✅ Connected to PostgreSQL")
        print(f"   Version: {result[:50]}...")
        return True
    else:
        print("❌ Failed to connect to database")
        print(f"   Host: {DB_HOST}:{DB_PORT}")
        print(f"   Database: {DB_NAME}")
        print(f"   User: {DB_USER}")
        return False


def check_setup():
    """Check if required tables and functions exist"""
    print("\n🔍 Checking database setup...")
    
    # Check tables
    print("\n1. Tables:")
    tables = ['extraction_jobs', 'extraction_analytics', 'users', 'api_keys', 'webhook_deliveries']
    all_good = True
    
    for table in tables:
        result = execute_sql(f"SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = '{table}')")
        exists = result and result.strip() == 't'
        status = "✅" if exists else "❌"
        print(f"   {status} {table}")
        if not exists:
            all_good = False
    
    # Check functions
    print("\n2. Functions:")
    functions = ['aggregate_extraction_jobs', 'cleanup_old_extraction_jobs']
    
    for func in functions:
        result = execute_sql(f"SELECT EXISTS (SELECT FROM pg_proc WHERE proname = '{func}')")
        exists = result and result.strip() == 't'
        status = "✅" if exists else "❌"
        print(f"   {status} {func}")
        if not exists:
            all_good = False
    
    return all_good


def apply_migration():
    """Apply the migration"""
    print("\n📝 Applying migration...")
    
    if not os.path.exists('migrations/003_partition_extraction_jobs.sql'):
        print("   ❌ Migration file not found")
        return False
    
    # Read and execute migration file statement by statement
    with open('migrations/003_partition_extraction_jobs.sql', 'r') as f:
        sql_content = f.read()
    
    # Split by semicolon but be careful with functions
    statements = []
    current_statement = []
    in_function = False
    
    for line in sql_content.split('\n'):
        if 'CREATE OR REPLACE FUNCTION' in line or 'CREATE FUNCTION' in line:
            in_function = True
        
        current_statement.append(line)
        
        if line.strip().endswith(';'):
            if not in_function or ('$$' in line and 'LANGUAGE' in line):
                statements.append('\n'.join(current_statement))
                current_statement = []
                in_function = False
    
    success = 0
    errors = 0
    
    for i, statement in enumerate(statements):
        if statement.strip() and not statement.strip().startswith('--'):
            result = execute_sql(statement, return_output=False)
            if result:
                success += 1
            else:
                errors += 1
    
    print(f"   ✅ Applied {success} statements successfully")
    if errors > 0:
        print(f"   ⚠️  {errors} statements had errors (likely already exist)")
    
    return True


def create_test_data():
    """Create test data"""
    print("\n📊 Creating test data...")
    
    # Create test users
    for i in range(5):
        user_id = str(uuid.uuid4())
        email = f'test{i}@example.com'
        sql = f"""
        INSERT INTO users (id, email, auth_provider, status, role, points_balance, created_at)
        VALUES ('{user_id}', '{email}', 'email', 'active', 'user', 10, NOW())
        ON CONFLICT (email) DO NOTHING
        """
        execute_sql(sql, return_output=False)
    
    # Create test API keys
    for i in range(3):
        key_id = str(uuid.uuid4())
        sql = f"""
        INSERT INTO api_keys (id, key_hash, name, is_active, created_at)
        VALUES ('{key_id}', 'hash_{i}', 'Test Key {i}', true, NOW())
        ON CONFLICT DO NOTHING
        """
        execute_sql(sql, return_output=False)
    
    # Get user and API key IDs
    user_ids_result = execute_sql("SELECT id FROM users WHERE email LIKE 'test%@example.com' LIMIT 5")
    api_keys_result = execute_sql("SELECT id FROM api_keys WHERE name LIKE 'Test Key%' LIMIT 3")
    
    if not user_ids_result or not api_keys_result:
        print("   ⚠️  Could not retrieve test users/keys")
        return
    
    user_ids = [uid.strip() for uid in user_ids_result.split('\n') if uid.strip()]
    api_key_ids = [kid.strip() for kid in api_keys_result.split('\n') if kid.strip()]
    
    # Create test jobs
    jobs_created = 0
    for i in range(200):
        job_id = str(uuid.uuid4())
        days_ago = random.randint(0, 30)
        created_at = (datetime.utcnow() - timedelta(days=days_ago)).isoformat()
        status = random.choice(['COMPLETED', 'COMPLETED', 'COMPLETED', 'FAILED', 'CANCELLED'])
        user_id = random.choice(user_ids) if user_ids else 'NULL'
        api_key_id = random.choice(api_key_ids) if api_key_ids else 'NULL'
        grid_rows = random.randint(2, 6)
        grid_cols = random.randint(2, 6)
        processing_time = random.randint(500, 3000) if status == 'COMPLETED' else 'NULL'
        
        # Build result data for completed jobs
        if status == 'COMPLETED':
            result_data = {
                'points_used': random.randint(1, 3),
                'storage': {
                    'icons': {f'icon_{j}': f'path/icon_{j}.png' for j in range(grid_rows * grid_cols)},
                    'showcase': 'path/showcase.png',
                    'metadata': 'path/metadata.json'
                }
            }
            result_data_sql = f"'{json.dumps(result_data)}'"
        else:
            result_data_sql = 'NULL'
        
        error_message = "'Test error'" if status == 'FAILED' else 'NULL'
        
        sql = f"""
        INSERT INTO extraction_jobs (
            id, status, created_at, updated_at,
            user_id, api_key_id,
            grid_rows, grid_cols,
            processing_time_ms, result_data,
            error_message, is_watermarked,
            processing_step
        ) VALUES (
            '{job_id}', '{status}', '{created_at}', '{created_at}',
            {f"'{user_id}'" if user_id != 'NULL' else 'NULL'},
            {f"'{api_key_id}'" if api_key_id != 'NULL' else 'NULL'},
            {grid_rows}, {grid_cols},
            {processing_time}, {result_data_sql},
            {error_message}, false, 'SINGLE'
        )
        """
        
        if execute_sql(sql, return_output=False):
            jobs_created += 1
    
    print(f"   ✅ Created {jobs_created} test jobs")


def test_cleanup_functions():
    """Test the cleanup functions"""
    print("\n🧪 Testing cleanup functions...")
    
    # Get initial counts
    total_jobs = execute_sql("SELECT COUNT(*) FROM extraction_jobs")
    old_jobs = execute_sql("SELECT COUNT(*) FROM extraction_jobs WHERE created_at < NOW() - INTERVAL '7 days'")
    analytics_before = execute_sql("SELECT COUNT(*) FROM extraction_analytics")
    
    print(f"\n1. Initial state:")
    print(f"   Total jobs: {total_jobs}")
    print(f"   Jobs > 7 days old: {old_jobs}")
    print(f"   Analytics rows: {analytics_before}")
    
    # Test aggregation
    print(f"\n2. Testing aggregation...")
    result = execute_sql("SELECT aggregate_extraction_jobs(NOW() - INTERVAL '8 days', NOW() - INTERVAL '7 days')")
    print(f"   Rows aggregated: {result}")
    
    analytics_after_agg = execute_sql("SELECT COUNT(*) FROM extraction_analytics")
    print(f"   Analytics rows after aggregation: {analytics_after_agg}")
    
    # Test cleanup
    print(f"\n3. Testing cleanup...")
    cleanup_result = execute_sql("SELECT * FROM cleanup_old_extraction_jobs(7)")
    if cleanup_result:
        parts = cleanup_result.strip().replace('(', '').replace(')', '').split(',')
        if len(parts) >= 4:
            print(f"   Jobs deleted: {parts[0]}")
            print(f"   Webhooks deleted: {parts[1]}")
            print(f"   Batch items deleted: {parts[2]}")
            print(f"   Analytics created: {parts[3]}")
    
    # Final state
    remaining_jobs = execute_sql("SELECT COUNT(*) FROM extraction_jobs")
    old_jobs_after = execute_sql("SELECT COUNT(*) FROM extraction_jobs WHERE created_at < NOW() - INTERVAL '7 days'")
    analytics_final = execute_sql("SELECT COUNT(*) FROM extraction_analytics")
    
    print(f"\n4. Final state:")
    print(f"   Total jobs remaining: {remaining_jobs}")
    print(f"   Old jobs remaining: {old_jobs_after}")
    print(f"   Analytics rows: {analytics_final}")
    
    # Test views
    print(f"\n5. Testing views...")
    daily_count = execute_sql("SELECT COUNT(*) FROM extraction_analytics_daily WHERE date >= CURRENT_DATE - INTERVAL '7 days'")
    monthly_count = execute_sql("SELECT COUNT(*) FROM extraction_analytics_monthly")
    
    print(f"   Daily view rows (last 7 days): {daily_count}")
    print(f"   Monthly view rows: {monthly_count}")
    
    print(f"\n✅ All tests completed!")


def main():
    """Main test runner"""
    print("=" * 60)
    print("Database Cleanup and Analytics Test")
    print("=" * 60)
    
    # Test connection
    if not test_connection():
        print("\n❌ Cannot connect to database. Please check:")
        print("   1. PostgreSQL is running")
        print("   2. Database 'iconextractor' exists")
        print("   3. Credentials are correct")
        print("\nYou can override connection settings with environment variables:")
        print("   DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASS")
        return
    
    # Check setup
    setup_ok = check_setup()
    
    if not setup_ok:
        response = input("\nSome components are missing. Apply migration? (y/n): ")
        if response.lower() == 'y':
            apply_migration()
            setup_ok = check_setup()
    
    if not setup_ok:
        print("\n❌ Setup is incomplete. Cannot proceed with tests.")
        return
    
    # Create test data
    create_test_data()
    
    # Run tests
    test_cleanup_functions()
    
    print("\n" + "=" * 60)
    print("Testing complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()