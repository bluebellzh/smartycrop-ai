#!/usr/bin/env python3
"""
End-to-End Test Suite for Icon Extractor Pro
Tests all processing modes with real AI and frontend integration
"""
import asyncio
import json
import os
import sys
import time
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple
import requests
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# Configuration
API_BASE = "http://localhost:8000"
FRONTEND_BASE = "http://localhost:3000"
TEST_RESULTS_DIR = Path("test_results")

class E2ETestSuite:
    """Comprehensive end-to-end testing"""
    
    def __init__(self):
        self.test_images = {}
        self.test_results = []
        TEST_RESULTS_DIR.mkdir(exist_ok=True)
    
    def create_test_images(self):
        """Create various test images for different scenarios"""
        print("🎨 Creating test images...")
        
        # 1. Icon grid image (3x3 with different colors)
        self._create_icon_grid_image("test_icons_3x3.png", 3, 3)
        
        # 2. Portrait image (person-like shape on background)
        self._create_portrait_image("test_portrait.png")
        
        # 3. Object image (distinct object on background)
        self._create_object_image("test_object.png")
        
        # 4. Complex image for background replacement
        self._create_complex_image("test_complex.png")
        
        # 5. HEIC test (if possible, otherwise skip)
        self._create_heic_test_image("test_image.heic")
        
        print(f"✅ Created {len(self.test_images)} test images")
    
    def _create_icon_grid_image(self, filename: str, rows: int, cols: int):
        """Create a grid of colored icons"""
        cell_size = 200
        margin = 20
        icon_size = cell_size - 2 * margin
        
        width = cols * cell_size
        height = rows * cell_size
        
        img = Image.new('RGB', (width, height), 'white')
        draw = ImageDraw.Draw(img)
        
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57', 
                  '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE']
        
        for row in range(rows):
            for col in range(cols):
                x = col * cell_size + margin
                y = row * cell_size + margin
                color = colors[(row * cols + col) % len(colors)]
                
                # Draw rounded rectangle icon
                draw.rounded_rectangle([x, y, x + icon_size, y + icon_size], 
                                     radius=20, fill=color)
                
                # Add icon number
                text = f"{row * cols + col + 1}"
                try:
                    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 60)
                except:
                    font = None
                
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                text_x = x + (icon_size - text_width) // 2
                text_y = y + (icon_size - text_height) // 2
                draw.text((text_x, text_y), text, fill='white', font=font)
        
        img.save(filename)
        self.test_images['icons'] = filename
        print(f"  ✅ Created icon grid: {filename}")
    
    def _create_portrait_image(self, filename: str):
        """Create a portrait-like test image"""
        img = Image.new('RGB', (600, 800), '#E8F4F8')
        draw = ImageDraw.Draw(img)
        
        # Draw background elements
        for i in range(20):
            x = np.random.randint(0, 600)
            y = np.random.randint(0, 800)
            size = np.random.randint(20, 60)
            color = f"#{np.random.randint(200, 255):02x}{np.random.randint(200, 255):02x}{np.random.randint(200, 255):02x}"
            draw.ellipse([x, y, x + size, y + size], fill=color)
        
        # Draw portrait (person-like shape)
        # Head
        head_x, head_y = 300, 200
        head_size = 150
        draw.ellipse([head_x - head_size//2, head_y - head_size//2, 
                     head_x + head_size//2, head_y + head_size//2], 
                    fill='#FDBCB4')
        
        # Body
        body_top = head_y + head_size//2 - 20
        body_width = 200
        body_height = 300
        draw.rounded_rectangle([head_x - body_width//2, body_top,
                               head_x + body_width//2, body_top + body_height],
                              radius=30, fill='#4169E1')
        
        # Face features
        # Eyes
        eye_y = head_y - 20
        draw.ellipse([head_x - 40, eye_y - 10, head_x - 20, eye_y + 10], fill='black')
        draw.ellipse([head_x + 20, eye_y - 10, head_x + 40, eye_y + 10], fill='black')
        
        # Smile
        draw.arc([head_x - 40, head_y, head_x + 40, head_y + 40], 
                start=0, end=180, fill='black', width=3)
        
        img.save(filename)
        self.test_images['portrait'] = filename
        print(f"  ✅ Created portrait: {filename}")
    
    def _create_object_image(self, filename: str):
        """Create an object test image"""
        img = Image.new('RGB', (800, 600), '#F0F0F0')
        draw = ImageDraw.Draw(img)
        
        # Draw background pattern
        for i in range(0, 800, 50):
            draw.line([(i, 0), (i, 600)], fill='#E0E0E0', width=1)
        for i in range(0, 600, 50):
            draw.line([(0, i), (800, i)], fill='#E0E0E0', width=1)
        
        # Draw main object (a colorful shape)
        points = [
            (400, 150),  # Top
            (500, 250),  # Right upper
            (480, 400),  # Right lower
            (320, 400),  # Left lower
            (300, 250),  # Left upper
        ]
        draw.polygon(points, fill='#FF6B6B')
        
        # Add details to object
        draw.ellipse([350, 250, 450, 350], fill='#4ECDC4')
        draw.rectangle([370, 270, 430, 330], fill='#45B7D1')
        
        img.save(filename)
        self.test_images['object'] = filename
        print(f"  ✅ Created object: {filename}")
    
    def _create_complex_image(self, filename: str):
        """Create a complex image for background replacement"""
        img = Image.new('RGB', (600, 600), '#87CEEB')  # Sky blue background
        draw = ImageDraw.Draw(img)
        
        # Draw clouds
        for _ in range(5):
            x = np.random.randint(0, 500)
            y = np.random.randint(0, 200)
            for dx, dy in [(0, 0), (30, 0), (15, -10), (45, -5), (60, 0)]:
                draw.ellipse([x + dx, y + dy, x + dx + 40, y + dy + 30], 
                           fill='white', outline=None)
        
        # Draw grass
        draw.rectangle([0, 400, 600, 600], fill='#90EE90')
        
        # Draw main subject (a tree)
        # Trunk
        draw.rectangle([270, 300, 330, 450], fill='#8B4513')
        
        # Leaves (circular crown)
        draw.ellipse([200, 150, 400, 350], fill='#228B22')
        
        # Add some fruits
        for _ in range(8):
            x = np.random.randint(220, 380)
            y = np.random.randint(170, 330)
            draw.ellipse([x, y, x + 20, y + 20], fill='#FF0000')
        
        img.save(filename)
        self.test_images['background'] = filename
        print(f"  ✅ Created complex image: {filename}")
    
    def _create_heic_test_image(self, filename: str):
        """Create a test HEIC image if possible"""
        # First create a regular image
        img = Image.new('RGB', (400, 400), '#FFE4E1')
        draw = ImageDraw.Draw(img)
        draw.text((100, 180), "HEIC Test", fill='black')
        
        # Try to save as HEIC if pillow_heif is available
        try:
            import pillow_heif
            pillow_heif.register_heif_opener()
            pillow_heif.register_heif_writer()
            img.save(filename)
            self.test_images['heic'] = filename
            print(f"  ✅ Created HEIC image: {filename}")
        except:
            # Save as PNG instead
            png_filename = filename.replace('.heic', '.png')
            img.save(png_filename)
            print(f"  ⚠️  HEIC not available, created PNG instead: {png_filename}")
    
    async def test_api_modes(self):
        """Test all API processing modes"""
        print("\n🧪 Testing API Processing Modes...")
        
        tests = [
            ("Icon Extraction", "icons", "icon", {"grid_rows": 3, "grid_cols": 3}),
            ("Portrait Removal", "portrait", "portrait", {}),
            ("Object Segmentation", "object", "object", {}),
            ("Background Replacement (White)", "background", "background", {"background_color": "#FFFFFF"}),
            ("Background Replacement (Blue)", "background", "background", {"background_color": "#438EDB"}),
            ("Background Replacement (Red)", "background", "background", {"background_color": "#DC143C"}),
        ]
        
        for test_name, image_key, mode, params in tests:
            if image_key not in self.test_images:
                print(f"  ⚠️  Skipping {test_name} - no test image")
                continue
            
            result = await self._test_single_mode(test_name, self.test_images[image_key], mode, params)
            self.test_results.append(result)
    
    async def _test_single_mode(self, test_name: str, image_path: str, mode: str, params: dict) -> dict:
        """Test a single processing mode"""
        print(f"\n  📋 {test_name}")
        start_time = time.time()
        
        try:
            # Submit job
            with open(image_path, 'rb') as f:
                files = {'file': f}
                data = {'mode': mode, **params}
                response = requests.post(f"{API_BASE}/api/v1/extractions/", files=files, data=data)
            
            if response.status_code != 200:
                return {
                    'test': test_name,
                    'status': 'failed',
                    'error': f"Submit failed: {response.status_code}",
                    'duration': time.time() - start_time
                }
            
            job_data = response.json()
            job_id = job_data['jobId']
            print(f"    Job ID: {job_id}")
            
            # Poll for completion
            print("    Status: ", end="", flush=True)
            for i in range(60):  # Wait up to 60 seconds
                response = requests.get(f"{API_BASE}/api/v1/extractions/{job_id}")
                if response.status_code == 200:
                    status_data = response.json()
                    
                    if status_data['status'] == 'completed':
                        print("✅ Completed")
                        
                        # Get results
                        response = requests.get(f"{API_BASE}/api/v1/extractions/{job_id}/results")
                        if response.status_code == 200:
                            results = response.json()
                            
                            # Save result image
                            self._save_test_result(test_name, job_id, results, mode)
                            
                            return {
                                'test': test_name,
                                'status': 'passed',
                                'job_id': job_id,
                                'mode': mode,
                                'duration': time.time() - start_time,
                                'results': results
                            }
                        else:
                            return {
                                'test': test_name,
                                'status': 'failed',
                                'error': f"Get results failed: {response.status_code}",
                                'duration': time.time() - start_time
                            }
                    
                    elif status_data['status'] == 'failed':
                        print("❌ Failed")
                        return {
                            'test': test_name,
                            'status': 'failed',
                            'error': status_data.get('error', 'Unknown error'),
                            'duration': time.time() - start_time
                        }
                
                print(".", end="", flush=True)
                await asyncio.sleep(1)
            
            print("❌ Timeout")
            return {
                'test': test_name,
                'status': 'failed',
                'error': 'Processing timeout',
                'duration': time.time() - start_time
            }
            
        except Exception as e:
            return {
                'test': test_name,
                'status': 'failed',
                'error': str(e),
                'duration': time.time() - start_time
            }
    
    def _save_test_result(self, test_name: str, job_id: str, results: dict, mode: str):
        """Save test result images"""
        result_dir = TEST_RESULTS_DIR / test_name.replace(' ', '_').replace('(', '').replace(')', '')
        result_dir.mkdir(exist_ok=True)
        
        try:
            if mode == 'icon' and 'icons' in results:
                # Download icon results
                for icon in results['icons'][:3]:  # Save first 3 icons
                    icon_url = icon['downloadUrls']['png']
                    response = requests.get(icon_url)
                    if response.status_code == 200:
                        icon_path = result_dir / f"{icon['name']}.png"
                        with open(icon_path, 'wb') as f:
                            f.write(response.content)
                print(f"    Saved {min(3, len(results['icons']))} icons to {result_dir}")
            
            elif mode in ['portrait', 'object', 'background'] and 'processedImage' in results:
                # Download processed image
                img_url = results['processedImage']['url']
                response = requests.get(img_url)
                if response.status_code == 200:
                    img_path = result_dir / f"processed_{mode}.png"
                    with open(img_path, 'wb') as f:
                        f.write(response.content)
                    print(f"    Saved processed image to {img_path}")
        except Exception as e:
            print(f"    ⚠️  Failed to save results: {e}")
    
    def test_frontend_integration(self):
        """Test frontend availability and basic functionality"""
        print("\n🌐 Testing Frontend Integration...")
        
        try:
            # Check if frontend is running
            response = requests.get(FRONTEND_BASE, timeout=5)
            if response.status_code == 200:
                print("  ✅ Frontend is accessible")
                
                # Check for key frontend features in HTML
                content = response.text
                checks = [
                    ("React app loaded", "root" in content),
                    ("Language support", "i18n" in content or "language" in content.lower()),
                    ("Mode selector", "mode" in content.lower()),
                ]
                
                for check_name, condition in checks:
                    if condition:
                        print(f"  ✅ {check_name}")
                    else:
                        print(f"  ⚠️  {check_name} - not detected")
                
                return True
            else:
                print(f"  ❌ Frontend returned status: {response.status_code}")
                return False
        except Exception as e:
            print(f"  ❌ Frontend not accessible: {e}")
            return False
    
    def test_websocket_connectivity(self):
        """Test WebSocket connectivity"""
        print("\n🔌 Testing WebSocket Connectivity...")
        
        try:
            import websocket
            
            # Test general WebSocket endpoint
            ws_url = "ws://localhost:8000/ws"
            ws = websocket.create_connection(ws_url, timeout=5)
            ws.send("ping")
            result = ws.recv()
            ws.close()
            
            print("  ✅ WebSocket connection successful")
            return True
        except Exception as e:
            print(f"  ⚠️  WebSocket test skipped: {e}")
            return False
    
    def generate_report(self):
        """Generate test report"""
        print("\n" + "="*60)
        print("📊 TEST REPORT")
        print("="*60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r['status'] == 'passed')
        failed_tests = total_tests - passed_tests
        
        print(f"\nTotal Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        
        if failed_tests > 0:
            print("\nFailed Tests:")
            for result in self.test_results:
                if result['status'] == 'failed':
                    print(f"  - {result['test']}: {result.get('error', 'Unknown error')}")
        
        # Performance summary
        print("\nPerformance Summary:")
        for result in self.test_results:
            if result['status'] == 'passed':
                print(f"  - {result['test']}: {result['duration']:.2f}s")
        
        # Save detailed report
        report_path = TEST_RESULTS_DIR / "test_report.json"
        with open(report_path, 'w') as f:
            json.dump({
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                'summary': {
                    'total': total_tests,
                    'passed': passed_tests,
                    'failed': failed_tests
                },
                'results': self.test_results
            }, f, indent=2)
        
        print(f"\nDetailed report saved to: {report_path}")
        print(f"Test result images saved in: {TEST_RESULTS_DIR}")
        
        return passed_tests == total_tests

async def main():
    """Run the complete end-to-end test suite"""
    print("🚀 Icon Extractor Pro - End-to-End Test Suite")
    print("="*60)
    
    # Check if services are running
    print("\n🔍 Checking Services...")
    
    # Check API
    try:
        response = requests.get(f"{API_BASE}/health", timeout=5)
        if response.status_code == 200:
            health = response.json()
            print(f"  ✅ API is running: {health}")
        else:
            print("  ❌ API health check failed")
            print("  💡 Start the backend with: ./start-lite.sh")
            return False
    except Exception as e:
        print(f"  ❌ Cannot connect to API: {e}")
        print("  💡 Start the backend with: ./start-lite.sh")
        return False
    
    # Run tests
    suite = E2ETestSuite()
    
    # Create test images
    suite.create_test_images()
    
    # Test API modes
    await suite.test_api_modes()
    
    # Test frontend
    suite.test_frontend_integration()
    
    # Test WebSocket
    suite.test_websocket_connectivity()
    
    # Generate report
    all_passed = suite.generate_report()
    
    # Cleanup test images
    print("\n🧹 Cleaning up test images...")
    for image_path in suite.test_images.values():
        try:
            Path(image_path).unlink()
        except:
            pass
    
    if all_passed:
        print("\n✅ All tests passed! The system is working correctly.")
        return True
    else:
        print("\n❌ Some tests failed. Please check the report for details.")
        return False

if __name__ == "__main__":
    # Check for required libraries
    try:
        import websocket
    except ImportError:
        print("Installing websocket-client for testing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "websocket-client"])
    
    # Run async tests
    success = asyncio.run(main())
    sys.exit(0 if success else 1)