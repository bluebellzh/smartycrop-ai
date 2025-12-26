#!/bin/bash
# Comprehensive test runner for Icon Extractor

set -e

echo "🧪 Running Icon Extractor Test Suite"
echo "===================================="

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to run tests and report results
run_test() {
    local name=$1
    local cmd=$2
    
    echo -e "\n${YELLOW}Running $name...${NC}"
    if eval $cmd; then
        echo -e "${GREEN}✅ $name passed${NC}"
        return 0
    else
        echo -e "${RED}❌ $name failed${NC}"
        return 1
    fi
}

# Track failures
FAILED=0

# 1. Python Unit Tests
if run_test "Python Icon Extraction Tests" "python -m pytest tests/test_icon_extraction.py -v"; then
    :
else
    FAILED=$((FAILED + 1))
fi

# 2. API Integration Tests (requires API to be running)
echo -e "\n${YELLOW}Checking if API is running...${NC}"
if curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${GREEN}API is running${NC}"
    if run_test "API Integration Tests" "python -m pytest tests/integration/test_lite_api.py -v"; then
        :
    else
        FAILED=$((FAILED + 1))
    fi
else
    echo -e "${RED}API is not running. Skipping integration tests.${NC}"
    echo "Start the API with: python lite_api_fixed.py"
fi

# 3. Frontend Tests
echo -e "\n${YELLOW}Running Frontend Tests...${NC}"
cd frontend

# Install dependencies if needed
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi

if run_test "Frontend Component Tests" "npm test -- --run"; then
    :
else
    FAILED=$((FAILED + 1))
fi

# 4. Frontend Build Test
if run_test "Frontend Build" "npm run build"; then
    :
else
    FAILED=$((FAILED + 1))
fi

cd ..

# 5. Extraction Flow Test (if API is running)
if curl -s http://localhost:8000/health > /dev/null; then
    if run_test "End-to-End Extraction Test" "python test_extraction_flow.py"; then
        :
    else
        FAILED=$((FAILED + 1))
    fi
fi

# 6. Linting and Code Quality
echo -e "\n${YELLOW}Running Code Quality Checks...${NC}"

# Python linting
if command -v ruff &> /dev/null; then
    if run_test "Python Linting (ruff)" "ruff check *.py api/ tests/"; then
        :
    else
        FAILED=$((FAILED + 1))
    fi
else
    echo -e "${YELLOW}Ruff not installed, skipping Python linting${NC}"
fi

# Frontend linting
cd frontend
if run_test "Frontend Linting" "npm run lint"; then
    :
else
    FAILED=$((FAILED + 1))
fi
cd ..

# Summary
echo -e "\n${YELLOW}================================${NC}"
echo -e "${YELLOW}Test Summary${NC}"
echo -e "${YELLOW}================================${NC}"

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✅ All tests passed!${NC}"
    exit 0
else
    echo -e "${RED}❌ $FAILED test suite(s) failed${NC}"
    exit 1
fi