#!/usr/bin/env python3
"""
Test Extraction Endpoint
========================
Tests the icon extraction API endpoint with the optimized extractor
"""
import requests
import json
import time
import base64
from pathlib import Path
from PIL import Image
import io

def test_extraction_endpoint():
    """Test the extraction endpoint with different configurations"""
    print("🧪 Testing Icon Extraction Endpoint")
    print("=" * 60)
    
    # API configuration
    base_url = "http://localhost:8000"
    
    # Test with a proper test image
    test_image_path = "test-extraction-image.png"
    
    if not Path(test_image_path).exists():
        print(f"❌ Test image not found: {test_image_path}")
        print("📸 Please save the screenshot as 'test-image.png' in the current directory")
        return
    
    # Test configurations
    test_configs = [
        {
            "name": "Default extraction (3x3 grid)",
            "options": {
                "mode": "icon",
                "grid_rows": 3,
                "grid_cols": 3,
                "quality": "balanced"
            }
        },
        {
            "name": "4x4 grid extraction",
            "options": {
                "mode": "icon",
                "grid_rows": 4,
                "grid_cols": 4,
                "quality": "balanced"
            }
        },
        {
            "name": "Fast mode extraction",
            "options": {
                "mode": "icon",
                "grid_rows": 3,
                "grid_cols": 3,
                "quality": "fast"
            }
        }
    ]
    
    # Load and prepare image
    with open(test_image_path, "rb") as f:
        image_data = f.read()
    
    # Get image info
    img = Image.open(io.BytesIO(image_data))
    print(f"📁 Test Image: {test_image_path}")
    print(f"   Size: {img.width}x{img.height}")
    print(f"   Format: {img.format}")
    print()
    
    # Test each configuration
    for config in test_configs:
        print(f"\n📊 Testing: {config['name']}")
        print("-" * 40)
        
        try:
            # Prepare multipart form data
            files = {
                'file': ('test-image.png', image_data, 'image/png')
            }
            
            # Prepare form data based on options
            form_data = {
                'mode': config['options'].get('mode', 'icon'),
                'export_formats': 'png'
            }
            
            # Add grid configuration if specified
            if 'grid_rows' in config['options']:
                form_data['grid_rows'] = str(config['options']['grid_rows'])
            if 'grid_cols' in config['options']:
                form_data['grid_cols'] = str(config['options']['grid_cols'])
            
            # Make request
            start_time = time.time()
            response = requests.post(
                f"{base_url}/api/v1/extractions/",
                files=files,
                data=form_data
            )
            elapsed = time.time() - start_time
            
            # Check response
            if response.status_code in [200, 201]:
                result = response.json()
                
                # Extract job info
                job_id = result.get('job_id', 'N/A')
                status = result.get('status', 'unknown')
                created_at = result.get('created_at', '')
                
                print(f"✅ Job created!")
                print(f"   Job ID: {job_id}")
                print(f"   Status: {status}")
                print(f"   Created: {created_at}")
                print(f"   API response time: {elapsed:.2f}s")
                
                # Poll for job completion
                if job_id != 'N/A' and status == 'processing':
                    print(f"   ⏳ Waiting for job completion...")
                    
                    # Poll status
                    max_attempts = 30
                    for attempt in range(max_attempts):
                        time.sleep(2)
                        status_response = requests.get(
                            f"{base_url}/api/v1/extractions/{job_id}"
                        )
                        
                        if status_response.status_code == 200:
                            job_data = status_response.json()
                            job_status = job_data.get('status')
                            progress = job_data.get('progress', 0)
                            
                            if job_status == 'completed':
                                print(f"   ✅ Job completed!")
                                
                                # Get results
                                results = job_data.get('result', {})
                                total_icons = results.get('total_icons', 0)
                                processing_time = results.get('processing_time', 0)
                                icons = results.get('icons', [])
                                
                                print(f"   Icons extracted: {total_icons}")
                                print(f"   Processing time: {processing_time:.2f}s")
                                print(f"   Icons per second: {total_icons / processing_time if processing_time > 0 else 0:.1f}")
                                
                                if icons:
                                    print(f"   First icon: {icons[0].get('name', 'unnamed')}")
                                break
                            elif job_status == 'failed':
                                print(f"   ❌ Job failed: {job_data.get('error')}")
                                break
                            else:
                                print(f"   Progress: {progress:.0f}%", end='\r')
                    else:
                        print(f"   ⚠️  Job didn't complete within timeout")
            
            else:
                print(f"❌ Error: Status code {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                
        except Exception as e:
            print(f"❌ Exception: {e}")
    
    # Test batch endpoint if available
    print("\n\n📦 Testing Batch Endpoint (if available)")
    print("-" * 40)
    
    try:
        # Check if batch endpoint exists
        response = requests.get(f"{base_url}/api/v1/batch/status")
        if response.status_code != 404:
            print("✅ Batch endpoint is available")
            
            # Create a batch job
            batch_data = {
                "images": [
                    {
                        "id": "test-1",
                        "image_data": base64.b64encode(image_data).decode('utf-8'),
                        "filename": "test-image.png"
                    }
                ],
                "options": {
                    "mode": "icon",
                    "grid_rows": 3,
                    "grid_cols": 3,
                    "quality": "balanced"
                }
            }
            
            response = requests.post(
                f"{base_url}/api/v1/batch/process",
                json=batch_data
            )
            
            if response.status_code == 200:
                batch_result = response.json()
                print(f"✅ Batch job created: {batch_result.get('job_id')}")
            else:
                print(f"❌ Batch creation failed: {response.status_code}")
        else:
            print("ℹ️  Batch endpoint not available")
            
    except Exception as e:
        print(f"❌ Batch test exception: {e}")
    
    # Summary
    print("\n" + "=" * 60)
    print("✅ Endpoint testing complete!")
    print("\n💡 Recommendations:")
    print("   - Use 3x3 or 4x4 grids for optimal performance")
    print("   - Fast mode provides quicker results with minimal quality loss")
    print("   - Monitor processing_time vs API response time for bottlenecks")


if __name__ == "__main__":
    test_extraction_endpoint()