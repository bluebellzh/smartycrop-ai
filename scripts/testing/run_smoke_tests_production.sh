#!/bin/bash
set -e

# SmartyCrop Production Smoke Tests Runner
# =========================================
# This script runs comprehensive smoke tests against production SmartyCrop environment

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🧪 SmartyCrop Production Smoke Tests Runner${NC}"
echo -e "${BLUE}=============================================${NC}"

# Function to print colored output
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Function to check required environment variables
check_production_env() {
    local missing_vars=()
    
    # Required production environment variables
    [ -z "$API_BASE_URL" ] && missing_vars+=("API_BASE_URL")
    [ -z "$DB_PASSWORD" ] && missing_vars+=("DB_PASSWORD")
    [ -z "$DB_NAME" ] && missing_vars+=("DB_NAME")
    [ -z "$DB_HOST" ] && missing_vars+=("DB_HOST")
    [ -z "$DB_USER" ] && missing_vars+=("DB_USER")
    [ -z "$REDIS_HOST" ] && missing_vars+=("REDIS_HOST")
    
    if [ ${#missing_vars[@]} -ne 0 ]; then
        print_error "Missing required environment variables: ${missing_vars[*]}"
        print_info "Required variables for production smoke tests:"
        print_info "  API_BASE_URL     - Production API URL (e.g., https://www.smartycrop.com/api/v1)"
        print_info "  DB_PASSWORD      - Production database password"
        print_info "  DB_NAME          - Production database name"
        print_info "  DB_HOST          - Production database host"
        print_info "  DB_USER          - Production database user"
        print_info "  REDIS_HOST       - Production Redis host"
        print_info "  REDIS_PASSWORD   - Production Redis password (optional)"
        print_info "  FRONTEND_URL     - Production frontend URL (optional)"
        return 1
    fi
    
    return 0
}

# Function to run production smoke tests
run_production_tests() {
    print_info "Running production smoke tests..."
    
    # Check if required dependencies are installed
    print_info "Checking dependencies..."
    
    MISSING_DEPS=()
    
    # Check Python packages
    python -c "import pytest" 2>/dev/null || MISSING_DEPS+=("pytest")
    python -c "import requests" 2>/dev/null || MISSING_DEPS+=("requests")
    python -c "import psycopg2" 2>/dev/null || MISSING_DEPS+=("psycopg2-binary")
    python -c "import redis" 2>/dev/null || MISSING_DEPS+=("redis")
    python -c "import PIL" 2>/dev/null || MISSING_DEPS+=("pillow")
    python -c "import sqlalchemy" 2>/dev/null || MISSING_DEPS+=("sqlalchemy")
    
    # Install missing dependencies
    if [ ${#MISSING_DEPS[@]} -ne 0 ]; then
        print_warning "Installing missing dependencies: ${MISSING_DEPS[*]}"
        pip install "${MISSING_DEPS[@]}"
        print_success "Dependencies installed successfully"
    else
        print_success "All dependencies are already installed"
    fi
    
    # Verify API connectivity
    print_info "Verifying production API connectivity..."
    if ! curl -s --max-time 10 "$API_BASE_URL/../health" >/dev/null 2>&1; then
        print_error "Cannot connect to production API at $API_BASE_URL"
        print_info "Please verify the API_BASE_URL is correct and accessible"
        return 1
    fi
    print_success "Production API is accessible"
    
    # Set additional environment variables with defaults
    export REDIS_PORT=${REDIS_PORT:-6379}
    export REDIS_DB=${REDIS_DB:-0}
    export FRONTEND_URL=${FRONTEND_URL:-"${API_BASE_URL/\/api\/v1/}"}
    
    print_info "Production environment configuration:"
    print_info "  API: $API_BASE_URL"
    print_info "  Database: $DB_HOST:${DB_PORT:-5432}/$DB_NAME"
    print_info "  Redis: $REDIS_HOST:$REDIS_PORT/$REDIS_DB"
    print_info "  Frontend: $FRONTEND_URL"
    
    # Run tests with production-safe settings
    print_info "🧪 Running System Health Tests (Production Mode)..."
    python -m pytest smoke_tests/test_system_health.py -v --tb=short
    
    print_info "👤 Running Critical Workflow Tests (Production Mode)..."
    python -m pytest smoke_tests/test_critical_workflows.py -v --tb=short
    
    print_info "⚡ Running Performance Baseline Tests (Production Mode)..."
    python -m pytest smoke_tests/test_performance_baselines.py -v --tb=short
    
    print_info "📊 Running All Production Smoke Tests Summary..."
    python -m pytest smoke_tests/ -v --tb=short
}

# Function to run specific test suite in production
run_specific_production_tests() {
    local suite=$1
    
    print_info "Running $suite tests in production mode..."
    
    case $suite in
        "health")
            python -m pytest smoke_tests/test_system_health.py -v --tb=short
            ;;
        "workflows")
            python -m pytest smoke_tests/test_critical_workflows.py -v --tb=short
            ;;
        "performance")
            python -m pytest smoke_tests/test_performance_baselines.py -v --tb=short
            ;;
        "all")
            run_production_tests
            ;;
    esac
}

# Function to display usage
show_usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Production Smoke Tests for SmartyCrop"
    echo "====================================="
    echo ""
    echo "Required Environment Variables:"
    echo "  API_BASE_URL     Production API URL (e.g., https://www.smartycrop.com/api/v1)"
    echo "  DB_PASSWORD      Production database password"
    echo "  DB_NAME          Production database name"
    echo "  DB_HOST          Production database host"
    echo "  DB_USER          Production database user"
    echo "  REDIS_HOST       Production Redis host"
    echo ""
    echo "Optional Environment Variables:"
    echo "  DB_PORT          Database port (default: 5432)"
    echo "  REDIS_PORT       Redis port (default: 6379)"
    echo "  REDIS_DB         Redis database (default: 0)"
    echo "  REDIS_PASSWORD   Redis password (if required)"
    echo "  FRONTEND_URL     Frontend URL (auto-detected from API_BASE_URL)"
    echo ""
    echo "Options:"
    echo "  --health         Run only system health tests"
    echo "  --workflows      Run only critical workflow tests"
    echo "  --performance    Run only performance tests"
    echo "  --help           Show this help message"
    echo ""
    echo "Examples:"
    echo "  # Set environment variables and run all tests"
    echo "  export API_BASE_URL=https://www.smartycrop.com/api/v1"
    echo "  export DB_PASSWORD=your_prod_password"
    echo "  export DB_NAME=smartycrop_prod"
    echo "  export DB_HOST=your.prod.db.host"
    echo "  export DB_USER=smartycrop_user"
    echo "  export REDIS_HOST=your.prod.redis.host"
    echo "  $0"
    echo ""
    echo "  # Run only health tests"
    echo "  $0 --health"
    echo ""
    echo "  # Using environment file"
    echo "  source .env.production && $0"
}

# Parse command line arguments
TEST_SUITE="all"

while [[ $# -gt 0 ]]; do
    case $1 in
        --health)
            TEST_SUITE="health"
            shift
            ;;
        --workflows)
            TEST_SUITE="workflows"
            shift
            ;;
        --performance)
            TEST_SUITE="performance"
            shift
            ;;
        --help)
            show_usage
            exit 0
            ;;
        *)
            print_error "Unknown option: $1"
            show_usage
            exit 1
            ;;
    esac
done

# Main execution logic
main() {
    # Check if this looks like a production environment
    if [[ "$API_BASE_URL" == *"localhost"* ]] || [[ "$API_BASE_URL" == *"127.0.0.1"* ]]; then
        print_warning "Warning: API_BASE_URL contains localhost - are you sure this is production?"
        print_info "For local testing, use ./run_smoke_tests.sh instead"
        read -p "Continue with production tests anyway? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            print_info "Aborted by user"
            exit 1
        fi
    fi
    
    # Verify environment variables
    if ! check_production_env; then
        exit 1
    fi
    
    print_info "Starting production smoke tests..."
    run_specific_production_tests "$TEST_SUITE"
}

# Trap to ensure we show results summary
cleanup() {
    echo ""
    print_info "Production smoke tests completed!"
    print_info "Check the output above for detailed results"
    print_info ""
    print_warning "Remember to review any failures carefully in production environment"
}

trap cleanup EXIT

# Run main function
main

print_success "🎉 Production smoke tests execution finished!"
print_info "For more details, check the test output above"
print_info ""
print_info "Quick reference:"
print_info "✅ PASS = Test successful"
print_info "❌ FAIL = Test failed (needs immediate attention in production)"
print_info "⚠️  Expected errors (rate limiting, payment validation) are marked as PASS"