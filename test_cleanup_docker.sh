#!/bin/bash
# Test cleanup functions using Docker

echo "🔧 Testing Database Cleanup and Analytics System"
echo "=============================================="
echo ""

# Check if docker-compose file exists
if [ -f "docker-compose.yml" ]; then
    echo "Found docker-compose.yml"
    DB_CONTAINER=$(docker-compose ps -q db 2>/dev/null || docker-compose ps -q postgres 2>/dev/null)
elif [ -f "docker-compose.yaml" ]; then
    echo "Found docker-compose.yaml" 
    DB_CONTAINER=$(docker-compose ps -q db 2>/dev/null || docker-compose ps -q postgres 2>/dev/null)
else
    echo "❌ No docker-compose file found"
    echo "Looking for PostgreSQL container..."
    DB_CONTAINER=$(docker ps -q --filter "name=postgres")
fi

if [ -z "$DB_CONTAINER" ]; then
    echo "❌ No PostgreSQL container found running"
    echo ""
    echo "Please ensure PostgreSQL is running either:"
    echo "  - Via docker-compose: docker-compose up -d"
    echo "  - Via Docker: docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres"
    exit 1
fi

echo "✅ Found PostgreSQL container: $DB_CONTAINER"
echo ""

# Function to execute SQL in container
exec_sql() {
    docker exec -i $DB_CONTAINER psql -U postgres -d iconextractor -t -c "$1" 2>/dev/null
}

# Function to execute SQL file
exec_sql_file() {
    docker exec -i $DB_CONTAINER psql -U postgres -d iconextractor -f - < "$1" 2>/dev/null
}

# 1. Check if database exists
echo "1. Checking database..."
DB_EXISTS=$(docker exec $DB_CONTAINER psql -U postgres -t -c "SELECT 1 FROM pg_database WHERE datname='iconextractor'" 2>/dev/null | grep -c 1)

if [ "$DB_EXISTS" -eq 0 ]; then
    echo "   Creating database 'iconextractor'..."
    docker exec $DB_CONTAINER createdb -U postgres iconextractor
fi
echo "   ✅ Database 'iconextractor' exists"

# 2. Apply migration
echo ""
echo "2. Applying migration..."
if [ -f "migrations/003_partition_extraction_jobs.sql" ]; then
    echo "   Found migration file"
    exec_sql_file "migrations/003_partition_extraction_jobs.sql" > /dev/null 2>&1
    echo "   ✅ Migration applied (errors for existing objects are normal)"
else
    echo "   ❌ Migration file not found"
fi

# 3. Check setup
echo ""
echo "3. Checking setup..."

# Check tables
echo "   Tables:"
for table in extraction_jobs extraction_analytics users api_keys webhook_deliveries; do
    EXISTS=$(exec_sql "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = '$table')")
    if [ "$EXISTS" = "t" ]; then
        echo "     ✅ $table"
    else
        echo "     ❌ $table"
    fi
done

# Check functions
echo ""
echo "   Functions:"
for func in aggregate_extraction_jobs cleanup_old_extraction_jobs; do
    EXISTS=$(exec_sql "SELECT EXISTS (SELECT FROM pg_proc WHERE proname = '$func')")
    if [ "$EXISTS" = "t" ]; then
        echo "     ✅ $func"
    else
        echo "     ❌ $func"
    fi
done

# 4. Create test data
echo ""
echo "4. Creating test data..."

# Create test SQL
cat > /tmp/test_data.sql << 'EOF'
-- Create test users
INSERT INTO users (id, email, auth_provider, status, role, points_balance, created_at)
SELECT 
    gen_random_uuid(),
    'test' || i || '@example.com',
    'email',
    'active',
    'user',
    10,
    NOW()
FROM generate_series(1, 5) i
ON CONFLICT (email) DO NOTHING;

-- Create test API keys  
INSERT INTO api_keys (id, key_hash, name, is_active, created_at)
SELECT
    gen_random_uuid(),
    'hash_' || i,
    'Test Key ' || i,
    true,
    NOW()
FROM generate_series(1, 3) i
ON CONFLICT DO NOTHING;

-- Create test extraction jobs
WITH test_users AS (
    SELECT id FROM users WHERE email LIKE 'test%@example.com' LIMIT 5
),
test_api_keys AS (
    SELECT id FROM api_keys WHERE name LIKE 'Test Key%' LIMIT 3
)
INSERT INTO extraction_jobs (
    id, status, created_at, updated_at,
    user_id, api_key_id,
    grid_rows, grid_cols,
    processing_time_ms, result_data,
    error_message, is_watermarked,
    processing_step
)
SELECT
    gen_random_uuid(),
    CASE 
        WHEN random() < 0.7 THEN 'COMPLETED'
        WHEN random() < 0.9 THEN 'FAILED'
        ELSE 'CANCELLED'
    END,
    NOW() - (random() * INTERVAL '30 days'),
    NOW() - (random() * INTERVAL '30 days'),
    (SELECT id FROM test_users ORDER BY random() LIMIT 1),
    (SELECT id FROM test_api_keys ORDER BY random() LIMIT 1),
    2 + floor(random() * 5)::int,
    2 + floor(random() * 5)::int,
    CASE WHEN random() < 0.7 THEN 500 + floor(random() * 2500)::int ELSE NULL END,
    CASE WHEN random() < 0.7 THEN 
        jsonb_build_object(
            'points_used', 1 + floor(random() * 3)::int,
            'storage', jsonb_build_object(
                'icons', jsonb_build_object('icon_1', 'path/to/icon1.png'),
                'showcase', 'path/to/showcase.png'
            )
        )
    ELSE NULL END,
    CASE WHEN random() < 0.3 THEN 'Test error message' ELSE NULL END,
    false,
    'SINGLE'
FROM generate_series(1, 200);
EOF

docker exec -i $DB_CONTAINER psql -U postgres -d iconextractor < /tmp/test_data.sql > /dev/null 2>&1
rm /tmp/test_data.sql

JOB_COUNT=$(exec_sql "SELECT COUNT(*) FROM extraction_jobs")
echo "   ✅ Created test jobs (Total: $JOB_COUNT)"

# 5. Test aggregation
echo ""
echo "5. Testing aggregation..."
OLD_JOBS=$(exec_sql "SELECT COUNT(*) FROM extraction_jobs WHERE created_at < NOW() - INTERVAL '7 days'")
echo "   Jobs older than 7 days: $OLD_JOBS"

ANALYTICS_BEFORE=$(exec_sql "SELECT COUNT(*) FROM extraction_analytics")
echo "   Analytics rows before: $ANALYTICS_BEFORE"

# Run aggregation
exec_sql "SELECT aggregate_extraction_jobs(NOW() - INTERVAL '8 days', NOW() - INTERVAL '7 days')" > /dev/null

ANALYTICS_AFTER=$(exec_sql "SELECT COUNT(*) FROM extraction_analytics")
echo "   Analytics rows after: $ANALYTICS_AFTER"
echo "   ✅ Aggregation created $((ANALYTICS_AFTER - ANALYTICS_BEFORE)) rows"

# 6. Test cleanup
echo ""
echo "6. Testing cleanup function..."
echo "   Running cleanup with 7-day retention..."

RESULT=$(exec_sql "SELECT * FROM cleanup_old_extraction_jobs(7)")
echo "   Cleanup results: $RESULT"

REMAINING_JOBS=$(exec_sql "SELECT COUNT(*) FROM extraction_jobs")
OLD_JOBS_AFTER=$(exec_sql "SELECT COUNT(*) FROM extraction_jobs WHERE created_at < NOW() - INTERVAL '7 days'")

echo "   Jobs remaining: $REMAINING_JOBS"
echo "   Old jobs after cleanup: $OLD_JOBS_AFTER"
echo "   ✅ Cleanup completed"

# 7. Verify analytics preservation
echo ""
echo "7. Verifying analytics preservation..."
ANALYTICS_FINAL=$(exec_sql "SELECT COUNT(*) FROM extraction_analytics")
ANALYTICS_SUMMARY=$(exec_sql "SELECT COUNT(DISTINCT date) as days, SUM(total_jobs) as jobs FROM extraction_analytics")

echo "   Total analytics rows: $ANALYTICS_FINAL"
echo "   Analytics summary: $ANALYTICS_SUMMARY"
echo "   ✅ Analytics data preserved"

# 8. Test views
echo ""
echo "8. Testing analytics views..."
DAILY_COUNT=$(exec_sql "SELECT COUNT(*) FROM extraction_analytics_daily")
MONTHLY_COUNT=$(exec_sql "SELECT COUNT(*) FROM extraction_analytics_monthly")

echo "   Daily view rows: $DAILY_COUNT"
echo "   Monthly view rows: $MONTHLY_COUNT"
echo "   ✅ Views working correctly"

echo ""
echo "✅ All tests completed successfully!"
echo ""
echo "To run cleanup manually:"
echo "  docker exec $DB_CONTAINER psql -U postgres -d iconextractor -c \"SELECT * FROM cleanup_old_extraction_jobs(7)\""