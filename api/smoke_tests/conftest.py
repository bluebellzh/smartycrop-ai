"""
SmartyCrop Smoke Tests - Test Configuration
==========================================

This module provides shared configuration and fixtures for smoke tests.
"""

import os
import pytest
from typing import Dict, Any


@pytest.fixture(scope="session")
def smoke_test_config() -> Dict[str, Any]:
    """Global configuration for smoke tests"""
    return {
        # API Configuration
        'api_base_url': os.getenv('API_BASE_URL', 'http://localhost:8000/api/v1'),
        'frontend_url': os.getenv('FRONTEND_URL', 'http://localhost:3000'),
        
        # Database Configuration
        'db_host': os.getenv('DB_HOST', 'localhost'),
        'db_port': int(os.getenv('DB_PORT', '5432')),
        'db_name': os.getenv('DB_NAME', 'smartycrop'),
        'db_user': os.getenv('DB_USER', 'postgres'),
        'db_password': os.getenv('DB_PASSWORD', 'postgres'),
        
        # Redis Configuration
        'redis_host': os.getenv('REDIS_HOST', 'localhost'),
        'redis_port': int(os.getenv('REDIS_PORT', '6379')),
        'redis_db': int(os.getenv('REDIS_DB', '0')),
        
        # Test Configuration
        'timeout': int(os.getenv('SMOKE_TEST_TIMEOUT', '30')),
        'max_wait_time': int(os.getenv('SMOKE_TEST_MAX_WAIT', '120')),
        'poll_interval': int(os.getenv('SMOKE_TEST_POLL_INTERVAL', '2')),
        
        # Test Environment
        'environment': os.getenv('ENVIRONMENT', 'development'),
        'skip_slow_tests': os.getenv('SKIP_SLOW_TESTS', 'false').lower() == 'true',
        'verbose': os.getenv('VERBOSE_OUTPUT', 'false').lower() == 'true',
    }


@pytest.fixture(scope="session")
def performance_thresholds() -> Dict[str, int]:
    """Performance thresholds for smoke tests (in milliseconds)"""
    return {
        'api_health_check': int(os.getenv('THRESHOLD_HEALTH', '1000')),
        'user_login': int(os.getenv('THRESHOLD_LOGIN', '2000')),
        'job_submission': int(os.getenv('THRESHOLD_JOB_SUBMIT', '5000')),
        'icon_extraction': int(os.getenv('THRESHOLD_EXTRACTION', '30000')),
        'background_removal': int(os.getenv('THRESHOLD_BACKGROUND', '45000')),
        'concurrent_load': int(os.getenv('THRESHOLD_CONCURRENT', '10000')),
    }


def pytest_configure(config):
    """Configure pytest markers for smoke tests"""
    config.addinivalue_line(
        "markers", "smoke: mark test as a smoke test"
    )
    config.addinivalue_line(
        "markers", "health: mark test as a health check"
    )
    config.addinivalue_line(
        "markers", "workflow: mark test as a workflow test"
    )
    config.addinivalue_line(
        "markers", "performance: mark test as a performance test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection for smoke tests"""
    # Skip slow tests if environment variable is set
    if config.getoption("--skip-slow") or os.getenv('SKIP_SLOW_TESTS', '').lower() == 'true':
        skip_slow = pytest.mark.skip(reason="Skipping slow tests (SKIP_SLOW_TESTS=true)")
        for item in items:
            if "slow" in item.keywords:
                item.add_marker(skip_slow)


def pytest_addoption(parser):
    """Add command line options for smoke tests"""
    parser.addoption(
        "--skip-slow",
        action="store_true",
        default=False,
        help="Skip slow-running tests"
    )
    parser.addoption(
        "--api-url",
        action="store",
        default="http://localhost:8000",
        help="API base URL for testing"
    )
    parser.addoption(
        "--environment",
        action="store",
        default="development",
        help="Test environment (development, staging, production)"
    )