#!/usr/bin/env python3
"""
SmartyCrop Smoke Test Runner
============================

This script runs comprehensive smoke tests for the SmartyCrop application.
It can be used for post-deployment verification, health monitoring, or 
continuous integration validation.

Usage:
    python run_smoke_tests.py                    # Run all smoke tests
    python run_smoke_tests.py --health-only      # Run only health checks
    python run_smoke_tests.py --workflows-only   # Run only workflow tests
    python run_smoke_tests.py --performance-only # Run only performance tests
    python run_smoke_tests.py --quick           # Run quick tests only
    python run_smoke_tests.py --environment prod # Run tests for production
"""

import argparse
import json
import os
import sys
import time
from typing import Dict, Any, List, Optional

# Import our smoke test modules
sys.path.append(os.path.dirname(__file__))

from smoke_tests.test_system_health import SystemHealthTester
from smoke_tests.test_critical_workflows import CriticalWorkflowTester
from smoke_tests.test_performance_baselines import PerformanceTester


class SmokeTestRunner:
    """Main smoke test runner with multiple test suites"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or self._load_config()
        self.results = {
            'overall_status': 'FAIL',
            'start_time': time.time(),
            'end_time': None,
            'duration': None,
            'test_suites': [],
            'summary': {
                'total_suites': 0,
                'passed_suites': 0,
                'failed_suites': 0,
                'total_tests': 0,
                'passed_tests': 0,
                'failed_tests': 0,
            }
        }
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from environment variables"""
        return {
            'api_base_url': os.getenv('API_BASE_URL', 'http://localhost:8000'),
            'frontend_url': os.getenv('FRONTEND_URL', 'http://localhost:3000'),
            'environment': os.getenv('ENVIRONMENT', 'development'),
            'timeout': int(os.getenv('SMOKE_TEST_TIMEOUT', '30')),
            'verbose': os.getenv('VERBOSE_OUTPUT', 'false').lower() == 'true',
            'output_format': os.getenv('OUTPUT_FORMAT', 'console'),  # console, json, junit
            'output_file': os.getenv('OUTPUT_FILE', None),
            'skip_slow_tests': os.getenv('SKIP_SLOW_TESTS', 'false').lower() == 'true',
        }
    
    def run_health_tests(self) -> Dict[str, Any]:
        """Run system health tests"""
        print("🏥 Running System Health Tests...")
        tester = SystemHealthTester(self.config)
        results = tester.run_all_health_checks()
        
        return {
            'suite_name': 'System Health',
            'suite_type': 'health',
            'status': results['overall_status'],
            'duration': time.time() - results['timestamp'],
            'tests': results['checks'],
            'summary': results['summary']
        }
    
    def run_workflow_tests(self) -> Dict[str, Any]:
        """Run critical workflow tests"""
        print("🔄 Running Critical Workflow Tests...")
        tester = CriticalWorkflowTester(self.config)
        
        try:
            results = tester.run_all_workflows()
            
            return {
                'suite_name': 'Critical Workflows',
                'suite_type': 'workflow',
                'status': results['overall_status'],
                'duration': time.time() - results['timestamp'],
                'tests': results['workflows'],
                'summary': results['summary']
            }
        finally:
            tester.cleanup()
    
    def run_performance_tests(self) -> Dict[str, Any]:
        """Run performance baseline tests"""
        print("⚡ Running Performance Tests...")
        tester = PerformanceTester(self.config)
        results = tester.run_all_performance_tests()
        
        return {
            'suite_name': 'Performance Baselines',
            'suite_type': 'performance',
            'status': results['overall_status'],
            'duration': time.time() - results['timestamp'],
            'tests': results['tests'],
            'summary': results['summary']
        }
    
    def run_all_tests(self, test_types: List[str] = None) -> Dict[str, Any]:
        """Run all specified test suites"""
        test_types = test_types or ['health', 'workflow', 'performance']
        
        print(f"🚀 Starting SmartyCrop Smoke Tests")
        print(f"Environment: {self.config['environment']}")
        print(f"API URL: {self.config['api_base_url']}")
        print(f"Test Types: {', '.join(test_types)}")
        print("=" * 60)
        
        # Run test suites
        if 'health' in test_types:
            suite_result = self.run_health_tests()
            self.results['test_suites'].append(suite_result)
        
        if 'workflow' in test_types:
            suite_result = self.run_workflow_tests()
            self.results['test_suites'].append(suite_result)
        
        if 'performance' in test_types and not self.config['skip_slow_tests']:
            suite_result = self.run_performance_tests()
            self.results['test_suites'].append(suite_result)
        
        # Calculate final results
        self.results['end_time'] = time.time()
        self.results['duration'] = self.results['end_time'] - self.results['start_time']
        
        # Calculate summary
        for suite in self.results['test_suites']:
            self.results['summary']['total_suites'] += 1
            if suite['status'] == 'PASS':
                self.results['summary']['passed_suites'] += 1
            else:
                self.results['summary']['failed_suites'] += 1
            
            # Count individual tests
            if 'summary' in suite:
                suite_summary = suite['summary']
                self.results['summary']['total_tests'] += suite_summary.get('total_checks', 
                                                                           suite_summary.get('total_workflows',
                                                                           suite_summary.get('total_tests', 0)))
                self.results['summary']['passed_tests'] += suite_summary.get('passed', 0)
                self.results['summary']['failed_tests'] += suite_summary.get('failed', 0)
        
        # Overall status: PASS if all critical suites pass
        # Health tests are always critical, others depend on configuration
        critical_suites = [s for s in self.results['test_suites'] 
                          if s['suite_type'] in ['health', 'workflow']]
        
        if all(suite['status'] == 'PASS' for suite in critical_suites):
            self.results['overall_status'] = 'PASS'
        
        return self.results
    
    def print_results(self, results: Dict[str, Any]):
        """Print test results in a formatted way"""
        print("\n" + "=" * 60)
        print("SmartyCrop Smoke Test Results")
        print("=" * 60)
        
        # Overall summary
        status_symbol = "✅" if results['overall_status'] == 'PASS' else "❌"
        print(f"Overall Status: {status_symbol} {results['overall_status']}")
        print(f"Duration: {results['duration']:.1f} seconds")
        print(f"Test Suites: {results['summary']['passed_suites']}/{results['summary']['total_suites']} passed")
        print(f"Individual Tests: {results['summary']['passed_tests']}/{results['summary']['total_tests']} passed")
        print()
        
        # Suite-by-suite results
        for suite in results['test_suites']:
            suite_symbol = "✅" if suite['status'] == 'PASS' else "❌"
            print(f"{suite_symbol} {suite['suite_name']}: {suite['status']} ({suite['duration']:.1f}s)")
            
            # Show individual test results if verbose or if suite failed
            if self.config['verbose'] or suite['status'] != 'PASS':
                for test in suite['tests']:
                    test_symbol = "  ✅" if test['status'] == 'PASS' else "  ❌"
                    test_name = test.get('service', test.get('workflow', test.get('test', 'Unknown')))
                    print(f"{test_symbol} {test_name}")
                    
                    if test.get('details', {}).get('error'):
                        print(f"     Error: {test['details']['error']}")
                print()
        
        # Environment info
        print("Environment Information:")
        print(f"  API URL: {self.config['api_base_url']}")
        print(f"  Environment: {self.config['environment']}")
        print(f"  Test Duration: {results['duration']:.1f}s")
        print("=" * 60)
    
    def save_results(self, results: Dict[str, Any]):
        """Save results to file if specified"""
        if not self.config['output_file']:
            return
        
        output_format = self.config['output_format']
        output_file = self.config['output_file']
        
        try:
            if output_format == 'json':
                with open(output_file, 'w') as f:
                    json.dump(results, indent=2, fp=f, default=str)
                print(f"Results saved to {output_file}")
            
            elif output_format == 'junit':
                # Generate JUnit XML format
                self._save_junit_xml(results, output_file)
                print(f"JUnit results saved to {output_file}")
        
        except Exception as e:
            print(f"Warning: Could not save results to {output_file}: {e}")
    
    def _save_junit_xml(self, results: Dict[str, Any], output_file: str):
        """Save results in JUnit XML format"""
        from xml.etree.ElementTree import Element, SubElement, tostring
        import xml.dom.minidom as minidom
        
        testsuites = Element('testsuites')
        testsuites.set('name', 'SmartyCrop Smoke Tests')
        testsuites.set('tests', str(results['summary']['total_tests']))
        testsuites.set('failures', str(results['summary']['failed_tests']))
        testsuites.set('time', str(results['duration']))
        
        for suite_result in results['test_suites']:
            testsuite = SubElement(testsuites, 'testsuite')
            testsuite.set('name', suite_result['suite_name'])
            testsuite.set('tests', str(len(suite_result['tests'])))
            testsuite.set('time', str(suite_result['duration']))
            
            failures = sum(1 for test in suite_result['tests'] if test['status'] != 'PASS')
            testsuite.set('failures', str(failures))
            
            for test in suite_result['tests']:
                testcase = SubElement(testsuite, 'testcase')
                test_name = test.get('service', test.get('workflow', test.get('test', 'Unknown')))
                testcase.set('name', test_name)
                testcase.set('classname', f"smoke_tests.{suite_result['suite_type']}")
                
                if test['status'] != 'PASS':
                    failure = SubElement(testcase, 'failure')
                    failure.set('message', test.get('details', {}).get('error', 'Test failed'))
        
        # Pretty print and save
        xml_str = minidom.parseString(tostring(testsuites)).toprettyxml(indent="  ")
        with open(output_file, 'w') as f:
            f.write(xml_str)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='SmartyCrop Smoke Test Runner')
    parser.add_argument('--health-only', action='store_true', help='Run only health tests')
    parser.add_argument('--workflows-only', action='store_true', help='Run only workflow tests')
    parser.add_argument('--performance-only', action='store_true', help='Run only performance tests')
    parser.add_argument('--quick', action='store_true', help='Run only quick tests (skip slow ones)')
    parser.add_argument('--api-url', help='API base URL')
    parser.add_argument('--environment', help='Test environment')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')
    parser.add_argument('--output-format', choices=['console', 'json', 'junit'], 
                       default='console', help='Output format')
    parser.add_argument('--output-file', help='Output file path')
    parser.add_argument('--timeout', type=int, help='Request timeout in seconds')
    
    args = parser.parse_args()
    
    # Override config with command line arguments
    config = {}
    if args.api_url:
        config['api_base_url'] = args.api_url
    if args.environment:
        config['environment'] = args.environment
    if args.verbose:
        config['verbose'] = True
    if args.output_format:
        config['output_format'] = args.output_format
    if args.output_file:
        config['output_file'] = args.output_file
    if args.timeout:
        config['timeout'] = args.timeout
    if args.quick:
        config['skip_slow_tests'] = True
    
    # Determine which test types to run
    test_types = []
    if args.health_only:
        test_types = ['health']
    elif args.workflows_only:
        test_types = ['workflow']
    elif args.performance_only:
        test_types = ['performance']
    else:
        test_types = ['health', 'workflow', 'performance']
    
    # Run tests
    runner = SmokeTestRunner(config)
    results = runner.run_all_tests(test_types)
    
    # Output results
    runner.print_results(results)
    runner.save_results(results)
    
    # Exit with appropriate code
    exit_code = 0 if results['overall_status'] == 'PASS' else 1
    sys.exit(exit_code)


if __name__ == "__main__":
    main()