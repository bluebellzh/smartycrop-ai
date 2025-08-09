"""
SmartyCrop Smoke Tests - System Health & Dependencies
====================================================

This module tests the health and connectivity of all system components.
These are the first tests that should run to verify the system is ready.
"""

import asyncio
import os
import time
from typing import Dict, Any, Optional
import requests
import redis
import psycopg2
from sqlalchemy import create_engine, text
import pytest


class SystemHealthTester:
    """Test system health and service dependencies"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or self._load_config()
        self.results = {}
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from environment or defaults"""
        return {
            'api_base_url': os.getenv('API_BASE_URL', 'http://localhost:8000'),
            'frontend_url': os.getenv('FRONTEND_URL', 'http://localhost:3000'),
            'db_host': os.getenv('DB_HOST', 'localhost'),
            'db_port': int(os.getenv('DB_PORT', '5432')),
            'db_name': os.getenv('DB_NAME', 'iconextractor'),
            'db_user': os.getenv('DB_USER', 'postgres'),
            'db_password': os.getenv('DB_PASSWORD', 'admin123'),
            'redis_host': os.getenv('REDIS_HOST', 'localhost'),
            'redis_port': int(os.getenv('REDIS_PORT', '6379')),
            'redis_db': int(os.getenv('REDIS_DB', '0')),
            'timeout': 10,  # seconds
        }

    def test_api_health(self) -> Dict[str, Any]:
        """Test API health endpoints"""
        results = {
            'service': 'API Health',
            'status': 'FAIL',
            'details': {},
            'response_time': None
        }
        
        try:
            start_time = time.time()
            
            # Test basic health endpoint
            health_response = requests.get(
                f"{self.config['api_base_url']}/health",
                timeout=self.config['timeout']
            )
            health_response.raise_for_status()
            
            response_time = time.time() - start_time
            results['response_time'] = response_time
            
            # Test readiness endpoint
            ready_response = requests.get(
                f"{self.config['api_base_url']}/ready",
                timeout=self.config['timeout']
            )
            
            # Test API docs (should be available in development)
            docs_response = requests.get(
                f"{self.config['api_base_url']}/api/docs",
                timeout=self.config['timeout']
            )
            
            results['details'] = {
                'health_status': health_response.status_code,
                'ready_status': ready_response.status_code,
                'docs_available': docs_response.status_code == 200,
                'health_data': health_response.json() if health_response.content else None,
                'response_time_ms': round(response_time * 1000, 2)
            }
            
            # API is healthy if health endpoint returns 200
            if health_response.status_code == 200:
                results['status'] = 'PASS'
                
        except requests.exceptions.RequestException as e:
            results['details']['error'] = str(e)
        except Exception as e:
            results['details']['error'] = f"Unexpected error: {str(e)}"
            
        return results

    def test_database_connectivity(self) -> Dict[str, Any]:
        """Test PostgreSQL database connectivity and basic operations"""
        results = {
            'service': 'PostgreSQL Database',
            'status': 'FAIL',
            'details': {},
            'response_time': None
        }
        
        try:
            start_time = time.time()
            
            # Test connection
            conn = psycopg2.connect(
                host=self.config['db_host'],
                port=self.config['db_port'],
                database=self.config['db_name'],
                user=self.config['db_user'],
                password=self.config['db_password'],
                connect_timeout=self.config['timeout']
            )
            
            cursor = conn.cursor()
            
            # Test basic query
            cursor.execute('SELECT version();')
            version = cursor.fetchone()
            
            # Test key tables exist
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN ('users', 'extraction_jobs', 'api_keys')
            """)
            tables = cursor.fetchall()
            
            # Test user count (basic data validation)
            cursor.execute('SELECT COUNT(*) FROM users;')
            user_count = cursor.fetchone()[0]
            
            response_time = time.time() - start_time
            results['response_time'] = response_time
            
            results['details'] = {
                'version': version[0] if version else None,
                'tables_found': [table[0] for table in tables],
                'user_count': user_count,
                'response_time_ms': round(response_time * 1000, 2)
            }
            
            cursor.close()
            conn.close()
            
            # Database is healthy if we can connect and find key tables
            if len(tables) >= 3:  # users, extraction_jobs, api_keys
                results['status'] = 'PASS'
            else:
                results['details']['error'] = 'Missing expected tables'
                
        except psycopg2.Error as e:
            results['details']['error'] = f"Database error: {str(e)}"
        except Exception as e:
            results['details']['error'] = f"Unexpected error: {str(e)}"
            
        return results

    def test_redis_connectivity(self) -> Dict[str, Any]:
        """Test Redis connectivity and basic operations"""
        results = {
            'service': 'Redis Cache/Queue',
            'status': 'FAIL',
            'details': {},
            'response_time': None
        }
        
        try:
            start_time = time.time()
            
            # Test connection
            r = redis.Redis(
                host=self.config['redis_host'],
                port=self.config['redis_port'],
                db=self.config['redis_db'],
                socket_connect_timeout=self.config['timeout'],
                decode_responses=True
            )
            
            # Test ping
            ping_result = r.ping()
            
            # Test basic operations
            test_key = 'smoke_test:' + str(int(time.time()))
            r.set(test_key, 'test_value', ex=60)  # Expire in 60 seconds
            retrieved_value = r.get(test_key)
            r.delete(test_key)
            
            # Get Redis info
            info = r.info()
            
            response_time = time.time() - start_time
            results['response_time'] = response_time
            
            results['details'] = {
                'ping_successful': ping_result,
                'set_get_successful': retrieved_value == 'test_value',
                'redis_version': info.get('redis_version'),
                'connected_clients': info.get('connected_clients'),
                'used_memory_human': info.get('used_memory_human'),
                'response_time_ms': round(response_time * 1000, 2)
            }
            
            # Redis is healthy if ping and basic operations work
            if ping_result and retrieved_value == 'test_value':
                results['status'] = 'PASS'
            else:
                results['details']['error'] = 'Redis operations failed'
                
        except redis.RedisError as e:
            results['details']['error'] = f"Redis error: {str(e)}"
        except Exception as e:
            results['details']['error'] = f"Unexpected error: {str(e)}"
            
        return results

    def test_storage_access(self) -> Dict[str, Any]:
        """Test storage system accessibility"""
        results = {
            'service': 'Storage System',
            'status': 'FAIL',
            'details': {},
            'response_time': None
        }
        
        try:
            start_time = time.time()
            
            # Test local storage directory
            storage_path = '/tmp/iconextractor/storage'
            os.makedirs(storage_path, exist_ok=True)
            
            # Test file operations
            test_file = os.path.join(storage_path, 'smoke_test.txt')
            test_content = f'Smoke test: {time.time()}'
            
            with open(test_file, 'w') as f:
                f.write(test_content)
                
            with open(test_file, 'r') as f:
                retrieved_content = f.read()
                
            os.remove(test_file)
            
            response_time = time.time() - start_time
            results['response_time'] = response_time
            
            results['details'] = {
                'storage_path': storage_path,
                'write_successful': True,
                'read_successful': retrieved_content == test_content,
                'cleanup_successful': not os.path.exists(test_file),
                'response_time_ms': round(response_time * 1000, 2)
            }
            
            # Storage is healthy if all file operations work
            if retrieved_content == test_content:
                results['status'] = 'PASS'
            else:
                results['details']['error'] = 'File operations failed'
                
        except OSError as e:
            results['details']['error'] = f"Storage error: {str(e)}"
        except Exception as e:
            results['details']['error'] = f"Unexpected error: {str(e)}"
            
        return results

    def test_frontend_accessibility(self) -> Dict[str, Any]:
        """Test frontend accessibility"""
        results = {
            'service': 'Frontend',
            'status': 'FAIL',
            'details': {},
            'response_time': None
        }
        
        try:
            start_time = time.time()
            
            response = requests.get(
                self.config['frontend_url'],
                timeout=self.config['timeout']
            )
            
            response_time = time.time() - start_time
            results['response_time'] = response_time
            
            results['details'] = {
                'status_code': response.status_code,
                'content_type': response.headers.get('content-type', ''),
                'content_length': len(response.content),
                'response_time_ms': round(response_time * 1000, 2)
            }
            
            # Frontend is accessible if we get a valid response
            if response.status_code == 200:
                results['status'] = 'PASS'
            else:
                results['details']['error'] = f'HTTP {response.status_code}'
                
        except requests.exceptions.RequestException as e:
            results['details']['error'] = str(e)
        except Exception as e:
            results['details']['error'] = f"Unexpected error: {str(e)}"
            
        return results

    def run_all_health_checks(self) -> Dict[str, Any]:
        """Run all health checks and return comprehensive results"""
        health_checks = [
            ('API Health', self.test_api_health),
            ('Database', self.test_database_connectivity),
            ('Redis', self.test_redis_connectivity),
            ('Storage', self.test_storage_access),
            ('Frontend', self.test_frontend_accessibility),
        ]
        
        results = {
            'overall_status': 'FAIL',
            'timestamp': time.time(),
            'checks': [],
            'summary': {
                'total_checks': len(health_checks),
                'passed': 0,
                'failed': 0,
                'total_response_time': 0
            }
        }
        
        for check_name, check_function in health_checks:
            print(f"Running {check_name} check...")
            check_result = check_function()
            results['checks'].append(check_result)
            
            if check_result['status'] == 'PASS':
                results['summary']['passed'] += 1
            else:
                results['summary']['failed'] += 1
                
            if check_result['response_time']:
                results['summary']['total_response_time'] += check_result['response_time']
        
        # Overall status is PASS only if all checks pass
        if results['summary']['failed'] == 0:
            results['overall_status'] = 'PASS'
        
        return results


# Pytest integration
def test_system_health():
    """Pytest wrapper for system health checks"""
    tester = SystemHealthTester()
    results = tester.run_all_health_checks()
    
    # Print results
    print(f"\n{'='*60}")
    print(f"SmartyCrop System Health Check Results")
    print(f"{'='*60}")
    print(f"Overall Status: {results['overall_status']}")
    print(f"Passed: {results['summary']['passed']}/{results['summary']['total_checks']}")
    print(f"Total Response Time: {results['summary']['total_response_time']:.2f}s")
    print(f"{'='*60}")
    
    for check in results['checks']:
        status_symbol = "✅" if check['status'] == 'PASS' else "❌"
        print(f"{status_symbol} {check['service']}: {check['status']}")
        if check['response_time']:
            print(f"   Response Time: {check['response_time']*1000:.0f}ms")
        if check['details'] and 'error' in check['details']:
            print(f"   Error: {check['details']['error']}")
    
    # Assert overall health for pytest
    assert results['overall_status'] == 'PASS', f"System health check failed: {results['summary']['failed']} checks failed"


if __name__ == "__main__":
    """Run health checks standalone"""
    tester = SystemHealthTester()
    results = tester.run_all_health_checks()
    
    # Print detailed results
    import json
    print(json.dumps(results, indent=2, default=str))
    
    # Exit with appropriate code
    exit(0 if results['overall_status'] == 'PASS' else 1)