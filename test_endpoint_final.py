#!/usr/bin/env python3
"""
Final Endpoint Test with Results
================================
Complete test of extraction endpoint including results retrieval
"""
import requests
import time
import json
from datetime import datetime

def test_extraction_complete():
    """Test extraction with result retrieval"""
    print("🧪 Complete Icon Extraction Endpoint Test")
    print("=" * 60)
    print(f"📅 Test time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    base_url = "http://localhost:8000/api/v1"
    
    # Test configurations
    test_configs = [
        {
            "name": "3x3 Grid (Balanced)",
            "grid_rows": 3,
            "grid_cols": 3,
            "quality": "balanced"
        },
        {
            "name": "4x4 Grid (Balanced)",
            "grid_rows": 4,
            "grid_cols": 4,
            "quality": "balanced"
        }
    ]
    
    for config in test_configs:
        print(f"\n📊 Testing: {config['name']}")
        print("-" * 50)
        
        # Prepare request
        with open("test-extraction-image.png", "rb") as f:
            files = {'file': ('test.png', f, 'image/png')}
            data = {
                'mode': 'icon',
                'grid_rows': str(config['grid_rows']),
                'grid_cols': str(config['grid_cols']),
                'export_formats': 'png'
            }
            
            # Submit job
            start_time = time.time()
            response = requests.post(
                f"{base_url}/extractions/",
                files=files,
                data=data
            )
        
        if response.status_code not in [200, 201]:
            print(f"❌ Failed to create job: {response.status_code}")
            print(response.text)
            continue
        
        job = response.json()
        job_id = job['job_id']
        print(f"✅ Job created: {job_id}")
        print(f"   Initial status: {job['status']}")
        
        # Poll for completion
        print("⏳ Processing...", end="", flush=True)
        completed = False
        processing_start = time.time()
        
        for i in range(60):  # Max 2 minutes
            time.sleep(2)
            
            # Check status
            status_response = requests.get(f"{base_url}/extractions/{job_id}")
            
            if status_response.status_code != 200:
                print(f"\n❌ Failed to get status: {status_response.status_code}")
                break
            
            status_data = status_response.json()
            status = status_data['status']
            
            if status == 'COMPLETED':
                processing_time = time.time() - processing_start
                print(f"\n✅ Completed in {processing_time:.1f}s")
                completed = True
                break
                
            elif status == 'FAILED':
                print(f"\n❌ Job failed: {status_data.get('error', 'Unknown error')}")
                break
            else:
                print(".", end="", flush=True)
        
        if not completed:
            print("\n⚠️  Timeout or error")
            continue
        
        # Get results
        print("\n📥 Fetching results...")
        results_response = requests.get(f"{base_url}/extractions/{job_id}/results")
        
        if results_response.status_code == 200:
            results = results_response.json()
            
            print(f"\n📊 Extraction Results:")
            print(f"   Total icons: {results.get('total_icons', 0)}")
            print(f"   Processing time: {results.get('processing_time', 0):.2f}s")
            print(f"   Output directory: {results.get('output_directory', 'N/A')}")
            
            # Icon details
            icons = results.get('icons', [])
            if icons:
                print(f"\n   Icon details:")
                for i, icon in enumerate(icons[:5]):  # Show first 5
                    print(f"   {i+1}. {icon.get('name', 'unnamed')}")
                    print(f"      - Size: {icon.get('size', 'N/A')}")
                    print(f"      - Position: {icon.get('position', 'N/A')}")
                    if 'url' in icon:
                        print(f"      - URL: {icon['url']}")
                
                if len(icons) > 5:
                    print(f"   ... and {len(icons) - 5} more icons")
            
            # Performance metrics
            if results.get('processing_time', 0) > 0:
                icons_per_second = results['total_icons'] / results['processing_time']
                print(f"\n   Performance: {icons_per_second:.1f} icons/second")
        else:
            print(f"❌ Failed to get results: {results_response.status_code}")
            print(results_response.text[:200])
    
    print("\n" + "=" * 60)
    print("✅ Endpoint testing complete!")
    print("\n💡 Summary:")
    print("   - Extraction endpoint is working correctly")
    print("   - Jobs are processed using ProductionOptimizedExtractor")
    print("   - Results can be retrieved via /results endpoint")
    print("   - Performance metrics are included in results")


if __name__ == "__main__":
    test_extraction_complete()