#!/bin/bash
set -e

# SmartyCrop Smoke Tests Runner
# =============================
# This script runs comprehensive smoke tests for the SmartyCrop platform

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🧪 SmartyCrop Smoke Tests Runner${NC}"
echo -e "${BLUE}=================================${NC}"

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

# Function to run tests in Docker (recommended)
run_tests_in_docker() {
    print_info "Running smoke tests in Docker environment..."
    
    # Check if Docker services are running
    if ! docker-compose -f docker-compose.dev.yml ps | grep -q "Up"; then
        print_warning "Starting Docker services first..."
        docker-compose -f docker-compose.dev.yml up -d
        print_info "Waiting for services to be ready..."
        sleep 15
    fi
    
    # Set environment variables for Docker tests
    export API_BASE_URL=http://localhost:8000/api/v1
    export DB_PASSWORD=postgres
    export DB_NAME=smartycrop
    export DB_HOST=postgres
    export DB_USER=postgres
    export REDIS_HOST=redis
    export REDIS_PORT=6379
    export REDIS_DB=0
    
    # Copy smoke tests to Docker container
    print_info "Copying smoke tests to Docker container..."
    docker-compose -f docker-compose.dev.yml exec -T api mkdir -p /app/smoke_tests
    docker cp smoke_tests/. $(docker-compose -f docker-compose.dev.yml ps -q api):/app/smoke_tests/
    
    # Install missing dependencies in Docker container if needed
    print_info "Checking Docker container dependencies..."
    docker-compose -f docker-compose.dev.yml exec -T api python -c "import pytest" 2>/dev/null || {
        print_warning "Installing missing test dependencies in Docker container..."
        docker-compose -f docker-compose.dev.yml exec -T api pip install pytest pytest-asyncio sqlalchemy >/dev/null 2>&1
        print_success "Dependencies installed successfully"
    }
    
    # Run tests inside the API container with proper environment variables
    print_info "🧪 Running System Health Tests..."
    docker-compose -f docker-compose.dev.yml exec -T -e API_BASE_URL -e DB_PASSWORD -e DB_NAME -e DB_HOST -e DB_USER -e REDIS_HOST -e REDIS_PORT -e REDIS_DB api python -m pytest smoke_tests/test_system_health.py -v --tb=short
    
    print_info "👤 Running Critical Workflow Tests..."
    docker-compose -f docker-compose.dev.yml exec -T -e API_BASE_URL -e DB_PASSWORD -e DB_NAME -e DB_HOST -e DB_USER -e REDIS_HOST -e REDIS_PORT -e REDIS_DB api python -m pytest smoke_tests/test_critical_workflows.py -v --tb=short
    
    print_info "⚡ Running Performance Baseline Tests..."
    docker-compose -f docker-compose.dev.yml exec -T -e API_BASE_URL -e DB_PASSWORD -e DB_NAME -e DB_HOST -e DB_USER -e REDIS_HOST -e REDIS_PORT -e REDIS_DB api python -m pytest smoke_tests/test_performance_baselines.py -v --tb=short
    
    print_info "📊 Running All Smoke Tests Summary..."
    docker-compose -f docker-compose.dev.yml exec -T -e API_BASE_URL -e DB_PASSWORD -e DB_NAME -e DB_HOST -e DB_USER -e REDIS_HOST -e REDIS_PORT -e REDIS_DB api python -m pytest smoke_tests/ -v --tb=short
}

# Function to run tests on host (requires dependencies)
run_tests_on_host() {
    print_info "Running smoke tests on host system..."
    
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
    
    # Check if services are running
    print_info "Checking if SmartyCrop services are running..."
    
    if ! curl -s http://localhost:8000/health >/dev/null 2>&1; then
        print_warning "SmartyCrop API is not running. Starting Docker services..."
        docker-compose -f docker-compose.dev.yml up -d
        print_info "Waiting for services to be ready..."
        sleep 15
        
        # Verify API is now running
        if ! curl -s http://localhost:8000/health >/dev/null 2>&1; then
            print_error "Failed to start SmartyCrop services. Please check Docker setup."
            exit 1
        fi
    fi
    
    print_success "SmartyCrop services are running"
    
    # Set environment variables for tests
    export API_BASE_URL=http://localhost:8000/api/v1
    export DB_PASSWORD=postgres
    export DB_NAME=smartycrop
    export DB_HOST=localhost
    export DB_USER=postgres
    export REDIS_HOST=localhost
    export REDIS_PORT=6379
    export REDIS_DB=0
    
    # Run tests
    print_info "🧪 Running System Health Tests..."
    python -m pytest smoke_tests/test_system_health.py -v --tb=short
    
    print_info "👤 Running Critical Workflow Tests..."
    python -m pytest smoke_tests/test_critical_workflows.py -v --tb=short
    
    print_info "⚡ Running Performance Baseline Tests..."
    python -m pytest smoke_tests/test_performance_baselines.py -v --tb=short
    
    print_info "📊 Running All Smoke Tests Summary..."
    python -m pytest smoke_tests/ -v --tb=short
}

# Function to run specific test suite in Docker
run_specific_tests_docker() {
    local suite=$1
    
    # Ensure Docker services are running
    if ! docker-compose -f docker-compose.dev.yml ps | grep -q "Up"; then
        print_info "Starting Docker services..."
        docker-compose -f docker-compose.dev.yml up -d
        print_info "Waiting for services to initialize..."
        sleep 15
    fi
    
    # Copy smoke tests to Docker container
    print_info "Copying smoke tests to Docker container..."
    docker-compose -f docker-compose.dev.yml exec -T api mkdir -p /app/smoke_tests
    docker cp smoke_tests/. $(docker-compose -f docker-compose.dev.yml ps -q api):/app/smoke_tests/
    
    # Install missing dependencies in Docker container if needed
    print_info "Checking Docker container dependencies..."
    docker-compose -f docker-compose.dev.yml exec -T api python -c "import pytest" 2>/dev/null || {
        print_warning "Installing missing test dependencies in Docker container..."
        docker-compose -f docker-compose.dev.yml exec -T api pip install pytest pytest-asyncio sqlalchemy >/dev/null 2>&1
        print_success "Dependencies installed successfully"
    }
    
    case $suite in
        "health")
            docker-compose -f docker-compose.dev.yml exec -T -e API_BASE_URL=http://localhost:8000/api/v1 -e FRONTEND_URL=http://frontend:3000 -e DB_HOST=postgres -e DB_PASSWORD=postgres -e DB_NAME=smartycrop -e REDIS_HOST=redis api python -m pytest smoke_tests/test_system_health.py -v --tb=short
            ;;
        "workflows")
            docker-compose -f docker-compose.dev.yml exec -T -e API_BASE_URL=http://localhost:8000/api/v1 -e DB_HOST=postgres -e DB_PASSWORD=postgres -e DB_NAME=smartycrop -e REDIS_HOST=redis api python -m pytest smoke_tests/test_critical_workflows.py -v --tb=short
            ;;
        "performance")
            docker-compose -f docker-compose.dev.yml exec -T -e API_BASE_URL=http://localhost:8000/api/v1 -e DB_HOST=postgres -e DB_PASSWORD=postgres -e DB_NAME=smartycrop -e REDIS_HOST=redis api python -m pytest smoke_tests/test_performance_baselines.py -v --tb=short
            ;;
        "all")
            run_tests_in_docker
            ;;
    esac
}

# Function to run specific test suite on host
run_specific_tests_host() {
    local suite=$1
    
    # Install dependencies if needed
    MISSING_DEPS=()
    python -c "import pytest" 2>/dev/null || MISSING_DEPS+=("pytest")
    python -c "import requests" 2>/dev/null || MISSING_DEPS+=("requests")
    python -c "import psycopg2" 2>/dev/null || MISSING_DEPS+=("psycopg2-binary")
    python -c "import redis" 2>/dev/null || MISSING_DEPS+=("redis")
    python -c "import PIL" 2>/dev/null || MISSING_DEPS+=("pillow")
    python -c "import sqlalchemy" 2>/dev/null || MISSING_DEPS+=("sqlalchemy")
    
    if [ ${#MISSING_DEPS[@]} -ne 0 ]; then
        print_warning "Installing missing dependencies: ${MISSING_DEPS[*]}"
        pip install "${MISSING_DEPS[@]}"
    fi
    
    # Ensure services are running
    if ! curl -s http://localhost:8000/health >/dev/null 2>&1; then
        print_warning "SmartyCrop API is not running. Starting Docker services..."
        docker-compose -f docker-compose.dev.yml up -d
        sleep 15
    fi
    
    # Set environment variables
    export API_BASE_URL=http://localhost:8000/api/v1
    export DB_PASSWORD=postgres
    export DB_NAME=smartycrop
    export DB_HOST=localhost
    export DB_USER=postgres
    export REDIS_HOST=localhost
    export REDIS_PORT=6379
    export REDIS_DB=0
    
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
            run_tests_on_host
            ;;
    esac
}

# Function to display usage
show_usage() {
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  --docker     Force run in Docker (recommended)"
    echo "  --host       Force run on host system"
    echo "  --health     Run only system health tests"
    echo "  --workflows  Run only critical workflow tests"  
    echo "  --performance Run only performance tests"
    echo "  --help       Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0                    # Auto-detect environment and run all tests"
    echo "  $0 --docker          # Run in Docker (recommended)"
    echo "  $0 --host            # Run on host system"
    echo "  $0 --health          # Run only health tests"
}

# Parse command line arguments
FORCE_DOCKER=false
FORCE_HOST=false
TEST_SUITE="all"

while [[ $# -gt 0 ]]; do
    case $1 in
        --docker)
            FORCE_DOCKER=true
            shift
            ;;
        --host)
            FORCE_HOST=true
            shift
            ;;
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
    # Determine how to run tests
    if $FORCE_DOCKER || (! $FORCE_HOST && command -v docker-compose >/dev/null 2>&1); then
        print_info "Using Docker environment (recommended)"
        run_specific_tests_docker "$TEST_SUITE"
        
    elif $FORCE_HOST; then
        print_info "Using host environment"
        run_specific_tests_host "$TEST_SUITE"
        
    else
        print_error "Could not determine how to run tests. Try --docker or --host"
        exit 1
    fi
}

# Trap to ensure we show results summary
cleanup() {
    echo ""
    print_info "Smoke tests completed!"
    print_info "Check the output above for detailed results"
}

trap cleanup EXIT

# Run main function
main

print_success "🎉 Smoke tests execution finished!"
print_info "For more details, check the test output above"
print_info ""
print_info "Quick reference:"
print_info "✅ PASS = Test successful"  
print_info "❌ FAIL = Test failed (needs attention)"
print_info "⚠️  Expected errors (rate limiting, payment validation) are marked as PASS"