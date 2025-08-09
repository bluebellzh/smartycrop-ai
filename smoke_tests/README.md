# SmartyCrop Smoke Tests

This directory contains comprehensive smoke tests for the SmartyCrop application. These tests are designed to validate that the system is functioning correctly after deployment or configuration changes.

## 🎯 Purpose

Smoke tests are designed to:
- **Verify System Health**: Ensure all services are running and connected
- **Validate Critical Workflows**: Test the most important user journeys
- **Check Performance Baselines**: Detect performance regressions
- **Provide Post-Deployment Confidence**: Quickly validate that deployments are successful

## 📁 Structure

```
smoke_tests/
├── test_system_health.py       # System health and dependency tests
├── test_critical_workflows.py  # End-to-end workflow tests
├── test_performance_baselines.py # Performance and load tests
├── conftest.py                 # Shared test configuration
├── pytest.ini                 # Pytest configuration
├── requirements.txt            # Python dependencies
└── README.md                   # This file

# Test runners
../run_smoke_tests.py           # Python-based comprehensive test runner
../run_smoke_tests.sh           # Shell script wrapper with service discovery
```

## 🚀 Quick Start

### Option 1: Using the Shell Script (Recommended)

```bash
# Run all smoke tests
./run_smoke_tests.sh

# Run only health checks
./run_smoke_tests.sh health

# Run with verbose output
./run_smoke_tests.sh -v

# Run against production environment
./run_smoke_tests.sh -e production -u https://api.smartcrop.ai
```

### Option 2: Using Python Runner

```bash
# Run all tests
python run_smoke_tests.py

# Run specific test types
python run_smoke_tests.py --health-only
python run_smoke_tests.py --workflows-only
python run_smoke_tests.py --performance-only

# Quick tests only (skip slow ones)
python run_smoke_tests.py --quick
```

### Option 3: Using Pytest Directly

```bash
# Install dependencies
pip install -r smoke_tests/requirements.txt

# Run all tests
pytest smoke_tests/

# Run specific test categories
pytest -m health smoke_tests/
pytest -m workflow smoke_tests/
pytest -m performance smoke_tests/
```

## 📊 Test Categories

### 🏥 System Health Tests (`test_system_health.py`)

Tests the availability and basic functionality of system components:

- **API Health**: Health endpoints, API documentation access
- **Database Connectivity**: PostgreSQL connection, table existence, basic queries
- **Redis Connectivity**: Cache/queue connectivity, basic operations
- **Storage Access**: File system or S3 storage operations
- **Frontend Accessibility**: Frontend loading and basic functionality

### 🔄 Critical Workflow Tests (`test_critical_workflows.py`)

Tests the most important user journeys that generate revenue:

- **Anonymous Icon Extraction**: Free tier functionality with watermarks
- **User Registration & Authentication**: Account creation and login flow
- **Authenticated Icon Extraction**: Premium features for authenticated users
- **Background Removal**: AI-powered background removal functionality
- **Pricing & Points System**: Payment and credits validation

### ⚡ Performance Baseline Tests (`test_performance_baselines.py`)

Tests system performance and detects regressions:

- **API Response Times**: Health checks, job submissions
- **Concurrent Load**: System behavior under concurrent requests
- **Database Performance**: Query response times
- **Resource Usage**: Memory and CPU utilization patterns

## 🛠 Configuration

### Environment Variables

Configure tests using environment variables:

```bash
# Core Configuration
export API_BASE_URL="http://localhost:8000"
export FRONTEND_URL="http://localhost:3000"
export ENVIRONMENT="development"

# Database Configuration
export DB_HOST="localhost"
export DB_PORT="5432"
export DB_NAME="iconextractor"
export DB_USER="postgres"
export DB_PASSWORD="admin123"

# Redis Configuration
export REDIS_HOST="localhost"
export REDIS_PORT="6379"
export REDIS_DB="0"

# Test Configuration
export SMOKE_TEST_TIMEOUT="30"
export SMOKE_TEST_MAX_WAIT="120"
export SKIP_SLOW_TESTS="false"
export VERBOSE_OUTPUT="false"
```

### Performance Thresholds

Customize performance expectations:

```bash
# Performance Thresholds (milliseconds)
export THRESHOLD_HEALTH="1000"      # Health check < 1s
export THRESHOLD_LOGIN="2000"       # Login < 2s
export THRESHOLD_JOB_SUBMIT="5000"  # Job submission < 5s
export THRESHOLD_EXTRACTION="30000" # Icon extraction < 30s
export THRESHOLD_BACKGROUND="45000" # Background removal < 45s
export THRESHOLD_CONCURRENT="10000" # Concurrent requests < 10s each
```

## 📈 Output Formats

### Console Output (Default)

```
SmartyCrop Smoke Test Results
============================================================
Overall Status: ✅ PASS
Duration: 45.2 seconds
Test Suites: 3/3 passed
Individual Tests: 15/15 passed

✅ System Health: PASS (5.1s)
✅ Critical Workflows: PASS (25.3s)
✅ Performance Baselines: PASS (14.8s)
============================================================
```

### JSON Output

```bash
# Generate JSON report
python run_smoke_tests.py --output-format json --output-file results.json
```

### JUnit XML Output

```bash
# Generate JUnit XML for CI/CD integration
python run_smoke_tests.py --output-format junit --output-file results.xml
```

## 🔧 Usage Examples

### Development Environment

```bash
# Quick health check after starting services
./run_smoke_tests.sh health

# Full test suite for development
./run_smoke_tests.sh -v
```

### CI/CD Pipeline

```bash
# Run in CI with JUnit output
python run_smoke_tests.py \
    --environment staging \
    --api-url https://staging-api.smartcrop.ai \
    --output-format junit \
    --output-file smoke_test_results.xml
```

### Production Deployment

```bash
# Post-deployment verification
./run_smoke_tests.sh \
    -e production \
    -u https://api.smartcrop.ai \
    -f https://app.smartcrop.ai \
    --quick
```

### Performance Monitoring

```bash
# Regular performance baseline checks
python run_smoke_tests.py \
    --performance-only \
    --output-format json \
    --output-file performance_$(date +%Y%m%d_%H%M).json
```

## 🚨 Troubleshooting

### Common Issues

**Tests fail with connection errors:**
```bash
# Check if services are running
curl -f http://localhost:8000/health
docker-compose ps

# Wait for services to be ready
./run_smoke_tests.sh  # Script includes service waiting
```

**Performance tests fail:**
```bash
# Check system load
top
htop

# Run with higher thresholds temporarily
export THRESHOLD_HEALTH="5000"
export THRESHOLD_EXTRACTION="60000"
./run_smoke_tests.sh performance
```

**Database connection failures:**
```bash
# Check database connectivity
psql -h localhost -U postgres -d iconextractor -c "SELECT version();"

# Verify environment variables
echo $DB_HOST $DB_PORT $DB_NAME $DB_USER
```

**Redis connection failures:**
```bash
# Check Redis connectivity
redis-cli ping
redis-cli info
```

### Debug Mode

Enable verbose output for debugging:

```bash
# Verbose output with all details
./run_smoke_tests.sh -v

# Python runner with debug info
python run_smoke_tests.py --verbose
```

## 🧪 Extending Tests

### Adding New Health Checks

Add methods to `SystemHealthTester` class in `test_system_health.py`:

```python
def test_new_service_health(self) -> Dict[str, Any]:
    """Test new service connectivity"""
    # Implementation here
    pass
```

### Adding New Workflows

Add methods to `CriticalWorkflowTester` class in `test_critical_workflows.py`:

```python
def test_new_user_workflow(self) -> Dict[str, Any]:
    """Test new user workflow"""
    # Implementation here
    pass
```

### Adding Performance Tests

Add methods to `PerformanceTester` class in `test_performance_baselines.py`:

```python
def test_new_performance_metric(self) -> Dict[str, Any]:
    """Test new performance metric"""
    # Implementation here
    pass
```

## 📋 Best Practices

1. **Run smoke tests after every deployment**
2. **Include smoke tests in CI/CD pipelines**
3. **Monitor performance trends over time**
4. **Customize thresholds for your environment**
5. **Use different test sets for different environments**
6. **Archive test results for analysis**
7. **Set up alerts for smoke test failures**

## 🤝 Integration

### Docker Compose

Add to your `docker-compose.yml`:

```yaml
services:
  smoke-tests:
    build:
      context: .
      dockerfile: Dockerfile.smoke-tests
    depends_on:
      - api
      - postgres
      - redis
    environment:
      - API_BASE_URL=http://api:8000
      - DB_HOST=postgres
      - REDIS_HOST=redis
    volumes:
      - ./smoke_tests:/app/smoke_tests
      - ./run_smoke_tests.py:/app/run_smoke_tests.py
```

### GitHub Actions

```yaml
name: Smoke Tests
on: [deployment]
jobs:
  smoke-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run Smoke Tests
        run: |
          python run_smoke_tests.py \
            --api-url ${{ secrets.API_URL }} \
            --environment production \
            --output-format junit \
            --output-file results.xml
      - name: Publish Results
        uses: mikepenz/action-junit-report@v3
        with:
          report_paths: results.xml
```

### Kubernetes Health Checks

```yaml
apiVersion: v1
kind: Pod
spec:
  containers:
  - name: app
    readinessProbe:
      exec:
        command:
        - python
        - run_smoke_tests.py
        - --health-only
        - --quick
      initialDelaySeconds: 30
      periodSeconds: 60
```

---

Built with ❤️ for reliable SmartyCrop deployments 🚀