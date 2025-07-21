#!/usr/bin/env python3
"""
End-to-End Test for All Processing Modes
Tests ICON, PORTRAIT, and OBJECT modes in both lite and production versions
"""
import asyncio
import json
import time
import requests
import websockets
from pathlib import Path
from PIL import Image
import tempfile
from typing import Dict, Any, Optional
import uuid
import subprocess
import os
import signal
import sys

class E2ETestRunner:
    """End-to-end test runner for all processing modes"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.test_results = {}
        self.server_process = None
        self.test_images = {}
        
    def setup_test_images(self):
        """Create test images for different modes"""
        print("📸 Setting up test images...")
        
        # Create icon grid test image
        icon_grid = Image.new('RGB', (400, 400), color='white')
        # Draw a simple 2x2 grid of colored squares
        from PIL import ImageDraw
        draw = ImageDraw.Draw(icon_grid)
        
        # Draw 4 colored squares
        colors = ['red', 'blue', 'green', 'yellow']
        positions = [(0, 0), (200, 0), (0, 200), (200, 200)]
        
        for i, ((x, y), color) in enumerate(zip(positions, colors)):
            draw.rectangle([x+20, y+20, x+180, y+180], fill=color)
            draw.text((x+90, y+90), f"Icon {i+1}", fill='white')
        
        icon_path = Path(tempfile.mktemp(suffix='_icon_grid.png'))
        icon_grid.save(icon_path)
        self.test_images['icon'] = icon_path
        
        # Create portrait test image
        portrait = Image.new('RGB', (300, 400), color='lightblue')
        draw = ImageDraw.Draw(portrait)
        # Draw a simple "person" shape
        draw.ellipse([100, 80, 200, 180], fill='peachpuff')  # head
        draw.rectangle([120, 180, 180, 320], fill='blue')     # body
        draw.text((130, 350), "Portrait", fill='black')
        
        portrait_path = Path(tempfile.mktemp(suffix='_portrait.png'))
        portrait.save(portrait_path)
        self.test_images['portrait'] = portrait_path
        
        # Create object test image
        object_img = Image.new('RGB', (300, 300), color='lightgray')
        draw = ImageDraw.Draw(object_img)
        # Draw a simple object
        draw.ellipse([50, 50, 250, 250], fill='red')
        draw.rectangle([125, 125, 175, 175], fill='yellow')
        draw.text((130, 260), "Object", fill='black')
        
        object_path = Path(tempfile.mktemp(suffix='_object.png'))
        object_img.save(object_path)
        self.test_images['object'] = object_path
        
        print(f"✅ Created test images: {list(self.test_images.keys())}")
    
    def cleanup_test_images(self):
        """Clean up test images"""
        for path in self.test_images.values():
            if path.exists():
                path.unlink()
        self.test_images.clear()
    
    def start_server(self, server_type: str = "lite"):
        """Start the appropriate server"""
        print(f"🚀 Starting {server_type} server...")
        
        if server_type == "lite":
            cmd = ["./start-lite.sh"]
        elif server_type == "production":
            cmd = ["./start-production.sh"]
        else:
            raise ValueError(f"Unknown server type: {server_type}")
        
        try:
            self.server_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                preexec_fn=os.setsid
            )
            
            # Wait for server to start
            for attempt in range(60):  # 60 seconds timeout
                try:
                    response = requests.get(f"{self.base_url}/health", timeout=2)
                    if response.status_code == 200:
                        print(f"✅ {server_type} server is ready!")
                        return True
                except requests.exceptions.RequestException:
                    time.sleep(1)
                    continue
            
            print(f"❌ {server_type} server failed to start within 60 seconds")
            return False
            
        except Exception as e:
            print(f"❌ Failed to start {server_type} server: {e}")
            return False
    
    def stop_server(self):
        """Stop the server"""
        if self.server_process:
            print("🛑 Stopping server...")
            os.killpg(os.getpgid(self.server_process.pid), signal.SIGTERM)
            self.server_process.wait()
            self.server_process = None
    
    def test_health_endpoints(self):
        """Test health endpoints"""
        print("\n🏥 Testing health endpoints...")
        
        tests = [
            ("Basic health", f"{self.base_url}/health"),
            ("AI models health", f"{self.base_url}/api/v1/health/ai-models"),
        ]
        
        results = {}
        
        for test_name, url in tests:
            try:
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    results[test_name] = {
                        "status": "✅ PASS",
                        "data": data
                    }
                    print(f"  ✅ {test_name}: {data.get('status', 'OK')}")
                else:
                    results[test_name] = {
                        "status": "❌ FAIL",
                        "error": f"HTTP {response.status_code}"
                    }
                    print(f"  ❌ {test_name}: HTTP {response.status_code}")
            except Exception as e:
                results[test_name] = {
                    "status": "❌ ERROR",
                    "error": str(e)
                }
                print(f"  ❌ {test_name}: {e}")
        
        return results
    
    def test_processing_mode(self, mode: str, test_image_path: Path) -> Dict[str, Any]:
        """Test a specific processing mode"""
        print(f"\n🔧 Testing {mode.upper()} mode...")
        
        # Prepare form data
        files = {'file': open(test_image_path, 'rb')}
        data = {'mode': mode}
        
        # Add mode-specific parameters
        if mode == 'icon':
            data.update({
                'grid_rows': 2,
                'grid_cols': 2
            })
        
        try:
            # Step 1: Create job
            print(f"  📤 Creating {mode} job...")
            response = requests.post(
                f"{self.base_url}/api/v1/extractions/",
                files=files,
                data=data,
                timeout=10
            )
            
            if response.status_code != 200:
                return {
                    "status": "❌ FAIL",
                    "step": "job_creation",
                    "error": f"HTTP {response.status_code}: {response.text}"
                }
            
            job_data = response.json()
            job_id = job_data.get('jobId')
            
            if not job_id:
                return {
                    "status": "❌ FAIL",
                    "step": "job_creation",
                    "error": "No jobId returned"
                }
            
            print(f"  ✅ Job created: {job_id}")
            
            # Step 2: Monitor job progress
            print(f"  ⏳ Monitoring job progress...")
            max_wait = 60  # 60 seconds timeout
            start_time = time.time()
            
            while time.time() - start_time < max_wait:
                status_response = requests.get(
                    f"{self.base_url}/api/v1/extractions/{job_id}",
                    timeout=5
                )
                
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    job_status = status_data.get('status')
                    progress = status_data.get('progress', 0)
                    
                    print(f"    Status: {job_status}, Progress: {progress}%")
                    
                    if job_status == 'completed':
                        print(f"  ✅ Job completed successfully!")
                        break
                    elif job_status == 'failed':
                        return {
                            "status": "❌ FAIL",
                            "step": "processing",
                            "error": status_data.get('error', 'Unknown error')
                        }
                
                time.sleep(2)
            else:
                return {
                    "status": "❌ TIMEOUT",
                    "step": "processing",
                    "error": f"Job didn't complete within {max_wait} seconds"
                }
            
            # Step 3: Get results
            print(f"  📥 Fetching results...")
            results_response = requests.get(
                f"{self.base_url}/api/v1/extractions/{job_id}/results",
                timeout=10
            )
            
            if results_response.status_code == 200:
                results_data = results_response.json()
                print(f"  ✅ Results retrieved successfully")
                
                # Validate results based on mode
                validation_result = self.validate_results(mode, results_data)
                
                # Step 4: Test download
                print(f"  📦 Testing download...")
                download_response = requests.get(
                    f"{self.base_url}/api/v1/extractions/{job_id}/download",
                    timeout=10
                )
                
                if download_response.status_code == 200:
                    download_size = len(download_response.content)
                    print(f"  ✅ Download successful ({download_size} bytes)")
                    
                    return {
                        "status": "✅ PASS",
                        "job_id": job_id,
                        "results": results_data,
                        "download_size": download_size,
                        "validation": validation_result
                    }
                else:
                    return {
                        "status": "❌ FAIL",
                        "step": "download",
                        "error": f"Download failed: HTTP {download_response.status_code}"
                    }
            else:
                return {
                    "status": "❌ FAIL",
                    "step": "results",
                    "error": f"Results failed: HTTP {results_response.status_code}"
                }
        
        except Exception as e:
            return {
                "status": "❌ ERROR",
                "step": "unknown",
                "error": str(e)
            }
        
        finally:
            files['file'].close()
    
    def validate_results(self, mode: str, results_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate results based on processing mode"""
        validation = {"status": "✅ VALID", "checks": []}
        
        if mode == 'icon':
            # Check for icon-specific results
            if 'gridInfo' in results_data:
                grid_info = results_data['gridInfo']
                if grid_info.get('rows') == 2 and grid_info.get('cols') == 2:
                    validation["checks"].append("✅ Grid info correct (2x2)")
                else:
                    validation["checks"].append("❌ Grid info incorrect")
                    validation["status"] = "❌ INVALID"
            
            if 'icons' in results_data:
                icons = results_data['icons']
                if len(icons) == 4:  # 2x2 grid should have 4 icons
                    validation["checks"].append("✅ Correct number of icons (4)")
                else:
                    validation["checks"].append(f"❌ Wrong number of icons ({len(icons)})")
                    validation["status"] = "❌ INVALID"
            
        elif mode in ['portrait', 'object']:
            # Check for background removal results
            if 'result' in results_data:
                validation["checks"].append("✅ Result present")
            else:
                validation["checks"].append("❌ No result found")
                validation["status"] = "❌ INVALID"
        
        return validation
    
    async def test_websocket(self, job_id: str):
        """Test WebSocket functionality"""
        print(f"  🔌 Testing WebSocket for job {job_id}...")
        
        try:
            ws_url = f"ws://localhost:8000/api/v1/ws/extractions/{job_id}"
            
            async with websockets.connect(ws_url) as websocket:
                # Wait for initial message
                message = await asyncio.wait_for(websocket.recv(), timeout=5)
                data = json.loads(message)
                
                print(f"    📨 Received WebSocket message: {data}")
                return {"status": "✅ PASS", "message": data}
                
        except Exception as e:
            return {"status": "❌ FAIL", "error": str(e)}
    
    def test_background_application(self, job_id: str):
        """Test background application functionality"""
        print(f"  🎨 Testing background application for job {job_id}...")
        
        try:
            # Apply a color background
            response = requests.post(
                f"{self.base_url}/api/v1/extractions/apply-background",
                data={
                    'job_id': job_id,
                    'background_type': 'color',
                    'background_value': '#FF0000'
                },
                timeout=10
            )
            
            if response.status_code == 200:
                bg_data = response.json()
                new_job_id = bg_data.get('jobId')
                print(f"    ✅ Background applied, new job: {new_job_id}")
                return {"status": "✅ PASS", "new_job_id": new_job_id}
            else:
                return {
                    "status": "❌ FAIL",
                    "error": f"HTTP {response.status_code}"
                }
                
        except Exception as e:
            return {"status": "❌ ERROR", "error": str(e)}
    
    def run_comprehensive_test(self, server_type: str = "lite"):
        """Run comprehensive test suite"""
        print(f"🧪 Running Comprehensive E2E Test Suite ({server_type})")
        print("=" * 60)
        
        # Setup
        self.setup_test_images()
        
        # Start server
        if not self.start_server(server_type):
            return {"status": "❌ FAIL", "error": "Server failed to start"}
        
        try:
            # Test health endpoints
            health_results = self.test_health_endpoints()
            
            # Test all processing modes
            mode_results = {}
            
            for mode in ['icon', 'portrait', 'object']:
                if mode not in self.test_images:
                    continue
                
                test_image = self.test_images[mode]
                mode_results[mode] = self.test_processing_mode(mode, test_image)
                
                # Test background application for portrait/object modes
                if mode in ['portrait', 'object'] and mode_results[mode].get('status') == '✅ PASS':
                    job_id = mode_results[mode].get('job_id')
                    if job_id:
                        bg_result = self.test_background_application(job_id)
                        mode_results[mode]['background_application'] = bg_result
            
            # Compile final results
            final_results = {
                "server_type": server_type,
                "health_checks": health_results,
                "processing_modes": mode_results,
                "overall_status": self.determine_overall_status(health_results, mode_results)
            }
            
            # Print summary
            self.print_test_summary(final_results)
            
            return final_results
            
        finally:
            self.stop_server()
            self.cleanup_test_images()
    
    def determine_overall_status(self, health_results: Dict, mode_results: Dict) -> str:
        """Determine overall test status"""
        # Check health
        health_passed = all(
            result.get('status', '').startswith('✅') 
            for result in health_results.values()
        )
        
        # Check modes
        modes_passed = all(
            result.get('status', '').startswith('✅') 
            for result in mode_results.values()
        )
        
        if health_passed and modes_passed:
            return "✅ ALL TESTS PASSED"
        elif modes_passed:
            return "⚠️  TESTS PASSED (some health checks failed)"
        else:
            return "❌ TESTS FAILED"
    
    def print_test_summary(self, results: Dict):
        """Print comprehensive test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        print(f"🖥️  Server Type: {results['server_type']}")
        print(f"🏁 Overall Status: {results['overall_status']}")
        
        print("\n🏥 Health Checks:")
        for check, result in results['health_checks'].items():
            print(f"  {result['status']} {check}")
        
        print("\n🔧 Processing Modes:")
        for mode, result in results['processing_modes'].items():
            print(f"  {result['status']} {mode.upper()} mode")
            
            if 'validation' in result:
                for check in result['validation']['checks']:
                    print(f"    {check}")
            
            if 'background_application' in result:
                bg_result = result['background_application']
                print(f"    {bg_result['status']} Background application")
        
        print("\n" + "=" * 60)


def main():
    """Main test function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='E2E Test for All Processing Modes')
    parser.add_argument('--server', choices=['lite', 'production'], default='lite',
                        help='Server type to test')
    parser.add_argument('--url', default='http://localhost:8000',
                        help='Base URL for the server')
    
    args = parser.parse_args()
    
    # Run tests
    runner = E2ETestRunner(args.url)
    results = runner.run_comprehensive_test(args.server)
    
    # Exit with appropriate code
    if results['overall_status'].startswith('✅'):
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()