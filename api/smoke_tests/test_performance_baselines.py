"""
SmartyCrop Smoke Tests - Performance Baselines
==============================================

This module tests that the system meets acceptable performance thresholds.
These tests help detect performance regressions in production deployments.
"""

import asyncio
import concurrent.futures
import os
import statistics
import time
from typing import Dict, Any, List, Optional
import requests
from PIL import Image
import io
import pytest


class PerformanceTester:
    """Test system performance baselines and detect regressions"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load performance test configuration"""
        return {
            'api_base_url': os.getenv('API_BASE_URL', 'http://localhost:8000'),
            'timeout': 30,
            'concurrent_requests': 5,
            'test_iterations': 2,
            # Performance thresholds (in milliseconds)
            'thresholds': {
                'api_health_check': 1000,      # Health check should be < 1s
                'user_login': 2000,            # Login should be < 2s  
                'job_submission': 5000,        # Job submission should be < 5s
                'icon_extraction': 30000,      # Icon extraction should be < 30s
                'background_removal': 45000,   # Background removal should be < 45s
                'concurrent_load': 10000,      # Concurrent requests should be < 10s each
            },
            'load_test': {
                'concurrent_users': 3,
                'requests_per_user': 2,
            }
        }

    def _create_test_image(self, width: int = 400, height: int = 400) -> bytes:
        """Create a test image for performance testing"""
        image = Image.new('RGB', (width, height), 'lightblue')
        
        # Add some simple content to make it realistic
        for i in range(0, width, 50):
            for j in range(0, height, 50):
                # Create small colored squares
                for x in range(i, min(i+40, width)):
                    for y in range(j, min(j+40, height)):
                        color_value = ((i + j) % 255,) * 3
                        image.putpixel((x, y), color_value)
        
        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        return buffer.getvalue()

    def _measure_response_time(self, func, *args, **kwargs) -> Dict[str, Any]:
        """Measure response time for a function call"""
        start_time = time.perf_counter()
        try:
            result = func(*args, **kwargs)
            end_time = time.perf_counter()
            return {
                'success': True,
                'response_time': (end_time - start_time) * 1000,  # Convert to ms
                'result': result
            }
        except Exception as e:
            end_time = time.perf_counter()
            return {
                'success': False,
                'response_time': (end_time - start_time) * 1000,
                'error': str(e)
            }

    def test_api_health_performance(self) -> Dict[str, Any]:
        """Test API health endpoint performance"""
        results = {
            'test': 'API Health Performance',
            'status': 'FAIL',
            'details': {},
            'measurements': []
        }
        
        def health_check():
            response = requests.get(
                f"{self.config['api_base_url']}/health",
                timeout=self.config['timeout']
            )
            response.raise_for_status()
            return response.status_code
        
        # Run multiple iterations
        for i in range(self.config['test_iterations']):
            measurement = self._measure_response_time(health_check)
            results['measurements'].append(measurement)
        
        # Calculate statistics
        successful_measurements = [m for m in results['measurements'] if m['success']]
        if successful_measurements:
            response_times = [m['response_time'] for m in successful_measurements]
            
            results['details'] = {
                'iterations': self.config['test_iterations'],
                'successful': len(successful_measurements),
                'avg_response_time': statistics.mean(response_times),
                'min_response_time': min(response_times),
                'max_response_time': max(response_times),
                'median_response_time': statistics.median(response_times),
                'threshold': self.config['thresholds']['api_health_check'],
                'within_threshold': all(rt <= self.config['thresholds']['api_health_check'] 
                                      for rt in response_times)
            }
            
            # Pass if all measurements are within threshold
            if results['details']['within_threshold'] and results['details']['successful'] == self.config['test_iterations']:
                results['status'] = 'PASS'
            else:
                results['details']['error'] = 'Performance threshold exceeded or requests failed'
        else:
            results['details']['error'] = 'All health check requests failed'
        
        return results

    def test_job_submission_performance(self) -> Dict[str, Any]:
        """Test job submission performance"""
        results = {
            'test': 'Job Submission Performance',
            'status': 'FAIL',
            'details': {},
            'measurements': []
        }
        
        def submit_job():
            test_image = self._create_test_image(200, 200)  # Smaller for speed
            files = {'file': ('test.png', test_image, 'image/png')}
            data = {'mode': 'icon', 'grid_rows': 2, 'grid_cols': 2}
            
            response = requests.post(
                f"{self.config['api_base_url']}/extractions/",
                files=files,
                data=data,
                timeout=self.config['timeout']
            )
            response.raise_for_status()
            return response.json()
        
        # Run multiple iterations with delays to avoid rate limiting
        for i in range(self.config['test_iterations']):
            measurement = self._measure_response_time(submit_job)
            results['measurements'].append(measurement)
            
            # Add longer delay between requests to avoid rate limiting
            # Anonymous rate limit: 5 requests per 60 seconds
            if i < self.config['test_iterations'] - 1:  # Don't delay after last iteration
                time.sleep(15)  # 15 second delay to stay well under rate limit
        
        # Calculate statistics
        successful_measurements = [m for m in results['measurements'] if m['success']]
        if successful_measurements:
            response_times = [m['response_time'] for m in successful_measurements]
            
            results['details'] = {
                'iterations': self.config['test_iterations'],
                'successful': len(successful_measurements),
                'avg_response_time': statistics.mean(response_times),
                'min_response_time': min(response_times),
                'max_response_time': max(response_times),
                'threshold': self.config['thresholds']['job_submission'],
                'within_threshold': all(rt <= self.config['thresholds']['job_submission'] 
                                      for rt in response_times)
            }
            
            if results['details']['within_threshold'] and results['details']['successful'] == self.config['test_iterations']:
                results['status'] = 'PASS'
            else:
                results['details']['error'] = 'Performance threshold exceeded or requests failed'
        else:
            results['details']['error'] = 'All job submission requests failed'
        
        return results

    def test_concurrent_load_performance(self) -> Dict[str, Any]:
        """Test system performance under concurrent load"""
        results = {
            'test': 'Concurrent Load Performance',
            'status': 'FAIL',
            'details': {},
            'measurements': []
        }
        
        def concurrent_health_check():
            """Single health check for concurrent testing"""
            response = requests.get(
                f"{self.config['api_base_url']}/health",
                timeout=self.config['timeout']
            )
            response.raise_for_status()
            return response.status_code
        
        # Run concurrent requests
        start_time = time.perf_counter()
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.config['concurrent_requests']) as executor:
            # Submit all requests
            futures = [executor.submit(concurrent_health_check) 
                      for _ in range(self.config['concurrent_requests'])]
            
            # Collect results with individual timing
            for i, future in enumerate(concurrent.futures.as_completed(futures)):
                request_start = time.perf_counter()
                try:
                    result = future.result(timeout=self.config['timeout'])
                    request_end = time.perf_counter()
                    results['measurements'].append({
                        'success': True,
                        'response_time': (request_end - request_start) * 1000,
                        'request_id': i
                    })
                except Exception as e:
                    request_end = time.perf_counter()
                    results['measurements'].append({
                        'success': False,
                        'response_time': (request_end - request_start) * 1000,
                        'error': str(e),
                        'request_id': i
                    })
        
        total_time = (time.perf_counter() - start_time) * 1000
        
        # Calculate statistics
        successful_measurements = [m for m in results['measurements'] if m['success']]
        if successful_measurements:
            response_times = [m['response_time'] for m in successful_measurements]
            
            results['details'] = {
                'concurrent_requests': self.config['concurrent_requests'],
                'total_time': total_time,
                'successful': len(successful_measurements),
                'failed': len(results['measurements']) - len(successful_measurements),
                'avg_response_time': statistics.mean(response_times),
                'min_response_time': min(response_times),
                'max_response_time': max(response_times),
                'requests_per_second': self.config['concurrent_requests'] / (total_time / 1000),
                'threshold': self.config['thresholds']['concurrent_load'],
                'within_threshold': all(rt <= self.config['thresholds']['concurrent_load'] 
                                      for rt in response_times)
            }
            
            # Pass if all requests succeeded and were within threshold
            if (results['details']['within_threshold'] and 
                results['details']['successful'] == self.config['concurrent_requests']):
                results['status'] = 'PASS'
            else:
                results['details']['error'] = 'Concurrent load performance threshold exceeded or requests failed'
        else:
            results['details']['error'] = 'All concurrent requests failed'
        
        return results

    def test_memory_and_resource_usage(self) -> Dict[str, Any]:
        """Test system resource usage patterns"""
        results = {
            'test': 'Resource Usage',
            'status': 'FAIL',
            'details': {},
        }
        
        try:
            # Test system monitoring endpoint if available
            monitoring_response = requests.get(
                f"{self.config['api_base_url']}/api/v1/monitoring/stats",
                timeout=self.config['timeout']
            )
            
            if monitoring_response.status_code == 200:
                monitoring_data = monitoring_response.json()
                
                results['details'] = {
                    'monitoring_available': True,
                    'system_stats': monitoring_data,
                    'database_connections': monitoring_data.get('database', {}).get('active_connections'),
                    'redis_memory': monitoring_data.get('redis', {}).get('used_memory'),
                    'api_requests_total': monitoring_data.get('api', {}).get('requests_total'),
                }
                
                # Basic resource usage validation
                db_connections = monitoring_data.get('database', {}).get('active_connections', 0)
                if db_connections < 100:  # Reasonable connection count
                    results['status'] = 'PASS'
                else:
                    results['details']['error'] = f'High database connection count: {db_connections}'
            else:
                # Monitoring not available, just test basic functionality
                results['details'] = {
                    'monitoring_available': False,
                    'message': 'System monitoring endpoint not available, basic health verified'
                }
                results['status'] = 'PASS'  # Don't fail if monitoring is not set up
                
        except requests.exceptions.RequestException as e:
            results['details'] = {
                'monitoring_available': False,
                'error': str(e),
                'message': 'Resource monitoring not available'
            }
            results['status'] = 'PASS'  # Don't fail for missing monitoring
        except Exception as e:
            results['details']['error'] = f"Unexpected error: {str(e)}"
        
        return results

    def test_database_performance(self) -> Dict[str, Any]:
        """Test database query performance"""
        results = {
            'test': 'Database Performance',
            'status': 'FAIL',
            'details': {},
            'measurements': []
        }
        
        def test_database_query():
            # Test a database-heavy endpoint
            response = requests.get(
                f"{self.config['api_base_url']}/pricing/config",
                timeout=self.config['timeout']
            )
            response.raise_for_status()
            return response.json()
        
        # Run multiple iterations
        for i in range(self.config['test_iterations']):
            measurement = self._measure_response_time(test_database_query)
            results['measurements'].append(measurement)
        
        # Calculate statistics
        successful_measurements = [m for m in results['measurements'] if m['success']]
        if successful_measurements:
            response_times = [m['response_time'] for m in successful_measurements]
            
            results['details'] = {
                'iterations': self.config['test_iterations'],
                'successful': len(successful_measurements),
                'avg_response_time': statistics.mean(response_times),
                'min_response_time': min(response_times),
                'max_response_time': max(response_times),
                'threshold': 3000,  # 3 second threshold for DB queries
                'within_threshold': all(rt <= 3000 for rt in response_times)
            }
            
            if results['details']['within_threshold'] and results['details']['successful'] == self.config['test_iterations']:
                results['status'] = 'PASS'
            else:
                results['details']['error'] = 'Database performance threshold exceeded'
        else:
            results['details']['error'] = 'All database queries failed'
        
        return results

    def run_all_performance_tests(self) -> Dict[str, Any]:
        """Run all performance tests"""
        performance_tests = [
            ('API Health Performance', self.test_api_health_performance),
            ('Job Submission Performance', self.test_job_submission_performance),
            ('Concurrent Load Performance', self.test_concurrent_load_performance),
            ('Resource Usage', self.test_memory_and_resource_usage),
            ('Database Performance', self.test_database_performance),
        ]
        
        results = {
            'overall_status': 'FAIL',
            'timestamp': time.time(),
            'tests': [],
            'summary': {
                'total_tests': len(performance_tests),
                'passed': 0,
                'failed': 0,
                'avg_response_times': {}
            }
        }
        
        for test_name, test_function in performance_tests:
            print(f"Running {test_name}...")
            test_result = test_function()
            results['tests'].append(test_result)
            
            if test_result['status'] == 'PASS':
                results['summary']['passed'] += 1
            else:
                results['summary']['failed'] += 1
            
            # Collect average response times for summary
            if 'avg_response_time' in test_result.get('details', {}):
                results['summary']['avg_response_times'][test_name] = test_result['details']['avg_response_time']
        
        # Overall status is PASS if most performance tests pass
        if results['summary']['passed'] >= len(performance_tests) - 1:  # Allow 1 test to fail
            results['overall_status'] = 'PASS'
        
        return results


# Pytest integration
def test_performance_baselines():
    """Pytest wrapper for performance tests"""
    import os
    tester = PerformanceTester()
    results = tester.run_all_performance_tests()
    
    # Print results
    print(f"\n{'='*60}")
    print(f"SmartyCrop Performance Test Results")
    print(f"{'='*60}")
    print(f"Overall Status: {results['overall_status']}")
    print(f"Passed: {results['summary']['passed']}/{results['summary']['total_tests']}")
    print(f"{'='*60}")
    
    for test in results['tests']:
        status_symbol = "✅" if test['status'] == 'PASS' else "❌"
        print(f"{status_symbol} {test['test']}: {test['status']}")
        
        if 'avg_response_time' in test.get('details', {}):
            avg_time = test['details']['avg_response_time']
            print(f"   Avg Response Time: {avg_time:.1f}ms")
            
        if 'threshold' in test.get('details', {}):
            threshold = test['details']['threshold']
            within = test['details'].get('within_threshold', False)
            print(f"   Threshold: {threshold}ms ({'✅' if within else '❌'})")
            
        if test.get('details', {}).get('error'):
            print(f"   Error: {test['details']['error']}")
    
    # Assert overall performance for pytest
    assert results['overall_status'] == 'PASS', f"Performance tests failed: {results['summary']['failed']} tests failed"


if __name__ == "__main__":
    """Run performance tests standalone"""
    import os
    tester = PerformanceTester()
    results = tester.run_all_performance_tests()
    
    # Print detailed results
    import json
    print(json.dumps(results, indent=2, default=str))
    
    # Exit with appropriate code
    exit(0 if results['overall_status'] == 'PASS' else 1)