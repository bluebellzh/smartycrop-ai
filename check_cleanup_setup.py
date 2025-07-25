#!/usr/bin/env python
"""
Check if cleanup and analytics tables/functions are properly set up
"""
import psycopg2
from psycopg2.extras import RealDictCursor

DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'iconextractor',
    'user': 'postgres',
    'password': 'postgres'
}


def check_setup(conn):
    """Check if all required tables and functions exist"""
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    print("🔍 Checking database setup for cleanup and analytics...\n")
    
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
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = %s
            )
        """, (table,))
        exists = cur.fetchone()['exists']
        status = "✅" if exists else "❌"
        print(f"   {status} {table}")
    
    # Check views
    print("\n2. Checking views:")
    views_to_check = [
        'extraction_analytics_daily',
        'extraction_analytics_monthly'
    ]
    
    for view in views_to_check:
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.views 
                WHERE table_schema = 'public' 
                AND table_name = %s
            )
        """, (view,))
        exists = cur.fetchone()['exists']
        status = "✅" if exists else "❌"
        print(f"   {status} {view}")
    
    # Check functions
    print("\n3. Checking functions:")
    functions_to_check = [
        'aggregate_extraction_jobs',
        'cleanup_old_extraction_jobs',
        'create_monthly_partition',
        'update_extraction_analytics_timestamp'
    ]
    
    for func in functions_to_check:
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM pg_proc 
                WHERE proname = %s
            )
        """, (func,))
        exists = cur.fetchone()['exists']
        status = "✅" if exists else "❌"
        print(f"   {status} {func}")
    
    # Check indexes
    print("\n4. Checking indexes on extraction_analytics:")
    cur.execute("""
        SELECT indexname 
        FROM pg_indexes 
        WHERE tablename = 'extraction_analytics'
        AND schemaname = 'public'
    """)
    indexes = cur.fetchall()
    if indexes:
        for idx in indexes:
            print(f"   ✅ {idx['indexname']}")
    else:
        print("   ❌ No indexes found")
    
    # Check if extraction_analytics table has data
    print("\n5. Checking extraction_analytics data:")
    cur.execute("SELECT COUNT(*) as count FROM extraction_analytics")
    count = cur.fetchone()['count']
    print(f"   Rows in extraction_analytics: {count}")
    
    if count > 0:
        cur.execute("""
            SELECT MIN(date) as oldest, MAX(date) as newest 
            FROM extraction_analytics
        """)
        dates = cur.fetchone()
        print(f"   Date range: {dates['oldest']} to {dates['newest']}")
    
    # Check current extraction_jobs status
    print("\n6. Current extraction_jobs status:")
    cur.execute("""
        SELECT 
            COUNT(*) as total,
            COUNT(*) FILTER (WHERE created_at < NOW() - INTERVAL '7 days') as old_jobs,
            COUNT(*) FILTER (WHERE created_at < NOW() - INTERVAL '30 days') as very_old_jobs
        FROM extraction_jobs
    """)
    stats = cur.fetchone()
    print(f"   Total jobs: {stats['total']}")
    print(f"   Jobs > 7 days old: {stats['old_jobs']}")
    print(f"   Jobs > 30 days old: {stats['very_old_jobs']}")
    
    # Test function execution
    print("\n7. Testing function execution:")
    try:
        # Test aggregation with a safe date range
        cur.execute("""
            SELECT aggregate_extraction_jobs(
                NOW() - INTERVAL '8 days',
                NOW() - INTERVAL '7 days'
            )
        """)
        result = cur.fetchone()
        print(f"   ✅ aggregate_extraction_jobs works (returned: {result})")
    except Exception as e:
        print(f"   ❌ aggregate_extraction_jobs failed: {e}")
    
    print("\n✅ Setup check complete!")


def apply_migration(conn):
    """Apply the migration if needed"""
    cur = conn.cursor()
    
    print("\n📝 Applying migration...\n")
    
    try:
        with open('migrations/003_partition_extraction_jobs.sql', 'r') as f:
            migration_sql = f.read()
        
        # Split by GO or double newline for better statement separation
        statements = migration_sql.split(';\n')
        
        success_count = 0
        error_count = 0
        
        for statement in statements:
            statement = statement.strip()
            if not statement or statement.startswith('--'):
                continue
                
            try:
                cur.execute(statement)
                conn.commit()
                success_count += 1
            except psycopg2.errors.DuplicateTable:
                conn.rollback()
                # Table already exists, that's fine
            except psycopg2.errors.DuplicateFunction:
                conn.rollback()
                # Function already exists, that's fine
            except Exception as e:
                conn.rollback()
                print(f"   ⚠️  Statement failed: {str(e)[:100]}")
                error_count += 1
        
        print(f"\n   ✅ Migration applied: {success_count} statements succeeded")
        if error_count > 0:
            print(f"   ⚠️  {error_count} statements had errors (likely already exist)")
            
    except FileNotFoundError:
        print("   ❌ Migration file not found: migrations/003_partition_extraction_jobs.sql")
    except Exception as e:
        print(f"   ❌ Migration failed: {e}")
        conn.rollback()


def main():
    """Main function"""
    conn = None
    try:
        print("Connecting to database...")
        conn = psycopg2.connect(**DB_CONFIG)
        
        # Check current setup
        check_setup(conn)
        
        # Ask if user wants to apply migration
        response = input("\nDo you want to apply the migration? (y/n): ")
        if response.lower() == 'y':
            apply_migration(conn)
            print("\nRechecking setup...")
            check_setup(conn)
            
    except psycopg2.OperationalError as e:
        print(f"\n❌ Could not connect to database: {e}")
        print("\nMake sure the database is running and credentials are correct:")
        print(f"   Host: {DB_CONFIG['host']}")
        print(f"   Port: {DB_CONFIG['port']}")
        print(f"   Database: {DB_CONFIG['database']}")
        print(f"   User: {DB_CONFIG['user']}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()
            print("\nDatabase connection closed.")


if __name__ == "__main__":
    main()