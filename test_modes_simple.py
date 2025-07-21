#!/usr/bin/env python3
"""
Simple test script for all processing modes
Assumes server is already running
"""
import requests
import json
import time
from pathlib import Path
from PIL import Image, ImageDraw
import tempfile
import argparse

def create_test_images():
    """Create test images for all modes"""
    print("📸 Creating test images...")
    
    test_images = {}
    
    # 1. Icon grid (2x2)
    icon_grid = Image.new('RGB', (400, 400), color='white')
    draw = ImageDraw.Draw(icon_grid)
    
    colors = ['red', 'blue', 'green', 'yellow']
    positions = [(50, 50), (250, 50), (50, 250), (250, 250)]
    
    for i, ((x, y), color) in enumerate(zip(positions, colors)):
        draw.rectangle([x, y, x+100, y+100], fill=color)
        draw.text((x+35, y+45), f"Icon\n{i+1}", fill='white')
    
    icon_path = Path("test_icon_grid.png")
    icon_grid.save(icon_path)
    test_images['icon'] = icon_path
    
    # 2. Portrait
    portrait = Image.new('RGB', (300, 400), color='lightblue')
    draw = ImageDraw.Draw(portrait)
    draw.ellipse([100, 80, 200, 180], fill='peachpuff')  # head
    draw.rectangle([120, 180, 180, 320], fill='blue')     # body
    draw.text((120, 350), "Portrait Test", fill='black')
    
    portrait_path = Path("test_portrait.png")
    portrait.save(portrait_path)
    test_images['portrait'] = portrait_path
    
    # 3. Object
    object_img = Image.new('RGB', (300, 300), color='lightgray')
    draw = ImageDraw.Draw(object_img)
    draw.ellipse([50, 50, 250, 250], fill='red')
    draw.rectangle([125, 125, 175, 175], fill='yellow')
    draw.text((110, 260), "Object Test", fill='black')
    
    object_path = Path("test_object.png")
    object_img.save(object_path)
    test_images['object'] = object_path
    
    print(f"✅ Created test images: {list(test_images.keys())}")
    return test_images

def test_processing_mode(base_url, mode, image_path):
    """Test a specific processing mode"""
    print(f"\n🔧 Testing {mode.upper()} mode...")
    
    # Prepare request
    files = {'file': open(image_path, 'rb')}
    data = {'mode': mode}
    
    if mode == 'icon':
        data.update({'grid_rows': 2, 'grid_cols': 2})
    
    try:
        # Create job
        print(f"  📤 Creating job...")
        response = requests.post(f"{base_url}/api/v1/extractions/", files=files, data=data)
        
        if response.status_code != 200:
            print(f"  ❌ Job creation failed: {response.status_code}")
            print(f"     Response: {response.text}")
            return None
        
        job_data = response.json()
        job_id = job_data.get('jobId')
        print(f"  ✅ Job created: {job_id}")
        
        # Monitor progress
        print(f"  ⏳ Waiting for completion...")
        max_attempts = 30
        
        for attempt in range(max_attempts):
            status_response = requests.get(f"{base_url}/api/v1/extractions/{job_id}")
            
            if status_response.status_code == 200:
                status_data = status_response.json()
                job_status = status_data.get('status')
                progress = status_data.get('progress', 0)
                
                print(f"    Attempt {attempt + 1}: {job_status} ({progress}%)")
                
                if job_status == 'completed':
                    print(f"  ✅ Job completed!")
                    
                    # Get results
                    results_response = requests.get(f"{base_url}/api/v1/extractions/{job_id}/results")
                    if results_response.status_code == 200:
                        results = results_response.json()
                        print(f"  ✅ Results retrieved")
                        
                        # Test download
                        download_response = requests.get(f"{base_url}/api/v1/extractions/{job_id}/download")
                        if download_response.status_code == 200:
                            download_size = len(download_response.content)
                            print(f"  ✅ Download successful ({download_size} bytes)")
                            
                            return {
                                'status': 'success',
                                'job_id': job_id,
                                'results': results,
                                'download_size': download_size
                            }
                        else:
                            print(f"  ❌ Download failed: {download_response.status_code}")
                    else:
                        print(f"  ❌ Results failed: {results_response.status_code}")
                    
                    break
                    
                elif job_status == 'failed':
                    error = status_data.get('error', 'Unknown error')
                    print(f"  ❌ Job failed: {error}")
                    return None
            
            time.sleep(2)
        
        else:
            print(f"  ❌ Job did not complete within {max_attempts * 2} seconds")
            return None
    
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return None
    
    finally:
        files['file'].close()

def test_background_application(base_url, job_id):
    """Test background application"""
    print(f"  🎨 Testing background application...")
    
    try:
        response = requests.post(f"{base_url}/api/v1/extractions/apply-background", data={
            'job_id': job_id,
            'background_type': 'color',
            'background_value': '#FF0000'
        })
        
        if response.status_code == 200:
            bg_data = response.json()
            new_job_id = bg_data.get('jobId')
            print(f"    ✅ Background applied, new job: {new_job_id}")
            return new_job_id
        else:
            print(f"    ❌ Background application failed: {response.status_code}")
            return None
    
    except Exception as e:
        print(f"    ❌ Background application error: {e}")
        return None

def validate_results(mode, results):
    """Validate results based on mode"""
    print(f"  🔍 Validating {mode} results...")
    
    if mode == 'icon':
        if 'gridInfo' in results and 'icons' in results:
            grid_info = results['gridInfo']
            icons = results['icons']
            
            if grid_info.get('rows') == 2 and grid_info.get('cols') == 2:
                print(f"    ✅ Grid info correct (2x2)")
            else:
                print(f"    ❌ Grid info incorrect: {grid_info}")
            
            if len(icons) == 4:
                print(f"    ✅ Correct number of icons (4)")
            else:
                print(f"    ❌ Wrong number of icons: {len(icons)}")
            
            # Check individual icons
            for i, icon in enumerate(icons):
                if 'position' in icon and 'downloadUrls' in icon:
                    print(f"    ✅ Icon {i+1} has position and download URL")
                else:
                    print(f"    ❌ Icon {i+1} missing data")
    
    elif mode in ['portrait', 'object']:
        if 'result' in results:
            print(f"    ✅ Result present")
        else:
            print(f"    ❌ No result found")
        
        if 'metadata' in results:
            print(f"    ✅ Metadata present")
        else:
            print(f"    ❌ No metadata found")

def test_health_endpoints(base_url):
    """Test health endpoints"""
    print("🏥 Testing health endpoints...")
    
    endpoints = [
        ("Basic health", f"{base_url}/health"),
        ("AI models health", f"{base_url}/api/v1/health/ai-models"),
    ]
    
    for name, url in endpoints:
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                status = data.get('status', 'unknown')
                print(f"  ✅ {name}: {status}")
            else:
                print(f"  ❌ {name}: HTTP {response.status_code}")
        except Exception as e:
            print(f"  ❌ {name}: {e}")

def main():
    parser = argparse.ArgumentParser(description='Simple test for all processing modes')
    parser.add_argument('--url', default='http://localhost:8000', help='Base URL')
    parser.add_argument('--mode', choices=['icon', 'portrait', 'object', 'all'], 
                        default='all', help='Mode to test')
    
    args = parser.parse_args()
    
    print("🧪 Testing Icon Extractor Processing Modes")
    print("=" * 50)
    
    # Test health first
    test_health_endpoints(args.url)
    
    # Create test images
    test_images = create_test_images()
    
    try:
        # Test modes
        if args.mode == 'all':
            modes_to_test = ['icon', 'portrait', 'object']
        else:
            modes_to_test = [args.mode]
        
        results = {}
        
        for mode in modes_to_test:
            if mode not in test_images:
                continue
            
            result = test_processing_mode(args.url, mode, test_images[mode])
            results[mode] = result
            
            if result:
                validate_results(mode, result['results'])
                
                # Test background application for portrait/object
                if mode in ['portrait', 'object']:
                    bg_job_id = test_background_application(args.url, result['job_id'])
                    if bg_job_id:
                        results[mode]['background_job_id'] = bg_job_id
        
        # Print summary
        print("\n" + "=" * 50)
        print("📊 TEST SUMMARY")
        print("=" * 50)
        
        for mode, result in results.items():
            if result:
                print(f"✅ {mode.upper()} mode: SUCCESS")
                print(f"   Job ID: {result['job_id']}")
                print(f"   Download size: {result['download_size']} bytes")
                if 'background_job_id' in result:
                    print(f"   Background job: {result['background_job_id']}")
            else:
                print(f"❌ {mode.upper()} mode: FAILED")
        
        # Overall result
        success_count = sum(1 for r in results.values() if r)
        total_count = len(results)
        
        if success_count == total_count:
            print(f"\n🎉 ALL TESTS PASSED ({success_count}/{total_count})")
        else:
            print(f"\n❌ SOME TESTS FAILED ({success_count}/{total_count})")
    
    finally:
        # Cleanup
        for path in test_images.values():
            if path.exists():
                path.unlink()

if __name__ == "__main__":
    main()