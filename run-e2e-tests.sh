#!/bin/bash

# E2E Test Runner for SmartyCrop Email Validation
set -e

echo "🚀 SmartyCrop E2E Test Runner"
echo "============================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Parse command line arguments
TEST_TYPE="all"
WATCH_MODE=false
CLEANUP=true

while [[ $# -gt 0 ]]; do
    case $1 in
        --backend)
            TEST_TYPE="backend"
            shift
            ;;
        --frontend)
            TEST_TYPE="frontend"
            shift
            ;;
        --smoke)
            TEST_TYPE="smoke"
            shift
            ;;
        --watch)
            WATCH_MODE=true
            shift
            ;;
        --no-cleanup)
            CLEANUP=false
            shift
            ;;
        --help)
            echo "Usage: ./run-e2e-tests.sh [options]"
            echo ""
            echo "Options:"
            echo "  --backend      Run only backend tests"
            echo "  --frontend     Run only frontend tests"
            echo "  --smoke        Run only smoke tests"
            echo "  --watch        Run tests in watch mode"
            echo "  --no-cleanup   Don't clean up test data after running"
            echo "  --help         Show this help message"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Function to check if a service is ready
check_service() {
    local service=$1
    local port=$2
    local max_attempts=30
    local attempt=0
    
    echo -n "Waiting for $service to be ready..."
    while ! nc -z localhost $port 2>/dev/null; do
        if [ $attempt -eq $max_attempts ]; then
            echo " ❌ Failed!"
            echo "$service did not start in time"
            exit 1
        fi
        echo -n "."
        sleep 1
        ((attempt++))
    done
    echo " ✅"
}

# Start services
echo ""
echo "📦 Starting test services..."
docker-compose up -d postgres redis mailhog

# Wait for services
check_service "PostgreSQL" 5432
check_service "Redis" 6379
check_service "MailHog" 1025

# Create test database if it doesn't exist
echo ""
echo "🗄️  Setting up test database..."
docker-compose exec -T postgres createdb -U postgres smartycrop_test 2>/dev/null || true

# Run migrations
echo "🔄 Running database migrations..."
cd api
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost/smartycrop_test alembic upgrade head
cd ..

# Install dependencies if needed
if [ ! -d "api/venv" ]; then
    echo ""
    echo "📚 Installing backend dependencies..."
    cd api
    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    pip install pytest pytest-asyncio httpx pytest-cov
    cd ..
fi

if [ ! -d "smartcrop-web/node_modules" ]; then
    echo ""
    echo "📚 Installing frontend dependencies..."
    cd smartcrop-web
    npm install
    npx playwright install
    cd ..
fi

# Run tests based on type
echo ""
echo "🧪 Running tests..."

case $TEST_TYPE in
    backend)
        if [ "$WATCH_MODE" = true ]; then
            cd api && python -m pytest tests/e2e/test_email_validation_flow.py -v --tb=short --looponfail
        else
            cd api && python -m pytest tests/e2e/test_email_validation_flow.py -v --tb=short
        fi
        ;;
    frontend)
        # Start backend server for frontend tests
        echo "Starting backend server..."
        cd api
        uvicorn app.main:app --port 8000 > /tmp/backend.log 2>&1 &
        BACKEND_PID=$!
        cd ..
        
        # Wait for backend
        check_service "Backend API" 8000
        
        if [ "$WATCH_MODE" = true ]; then
            cd smartcrop-web && npx playwright test --ui
        else
            cd smartcrop-web && npx playwright test
        fi
        
        # Stop backend
        kill $BACKEND_PID 2>/dev/null || true
        ;;
    smoke)
        # Run minimal smoke tests
        cd api && python -m pytest tests/e2e/test_email_validation_flow.py::TestEmailValidationFlow::test_full_registration_and_verification_flow -v
        cd ../smartcrop-web && npx playwright test -g "Complete registration and email verification flow"
        ;;
    all)
        # Run all tests
        echo "Running backend tests..."
        cd api && python -m pytest tests/e2e/test_email_validation_flow.py -v --tb=short
        cd ..
        
        echo ""
        echo "Running frontend tests..."
        # Start backend server
        cd api
        uvicorn app.main:app --port 8000 > /tmp/backend.log 2>&1 &
        BACKEND_PID=$!
        cd ..
        
        # Wait for backend
        check_service "Backend API" 8000
        
        cd smartcrop-web && npx playwright test
        
        # Stop backend
        kill $BACKEND_PID 2>/dev/null || true
        ;;
esac

# Cleanup if requested
if [ "$CLEANUP" = true ]; then
    echo ""
    echo "🧹 Cleaning up test data..."
    docker-compose exec -T postgres psql -U postgres -d smartycrop_test -c "TRUNCATE TABLE users, email_verification_tokens, points_transactions CASCADE;" 2>/dev/null || true
    docker-compose exec -T redis redis-cli -n 15 FLUSHDB > /dev/null 2>&1 || true
fi

echo ""
echo "✅ Tests completed!"
echo ""
echo "📊 View test results:"
echo "  - Backend coverage: api/htmlcov/index.html"
echo "  - Frontend report: smartcrop-web/playwright-report/index.html"
echo "  - MailHog UI: http://localhost:8025"
echo ""
echo "💡 Tips:"
echo "  - Use --watch to run tests in watch mode"
echo "  - Use --backend or --frontend to run specific test suites"
echo "  - Use --no-cleanup to keep test data for debugging"