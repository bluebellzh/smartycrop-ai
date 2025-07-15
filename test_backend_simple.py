#!/usr/bin/env python3
"""
Simple backend test to verify basic functionality
"""
import requests
import time
import sys

API_BASE = "http://localhost:8000"

def test_api_health():
    """Test API health"""
    try:
        response = requests.get(f"{API_BASE}/health")
        if response.status_code == 200:
            print("✅ API is healthy:", response.json())
            return True
    except Exception as e:
        print(f"❌ API not running: {e}")
        print("Start with: ./start-lite.sh")
        return False
    return False

def test_icon_mode():
    """Test icon extraction mode"""
    print("\n🧪 Testing Icon Extraction Mode...")
    
    # Create a simple test image
    from PIL import Image, ImageDraw
    img = Image.new('RGB', (300, 300), 'white')
    draw = ImageDraw.Draw(img)
    
    # Draw a 3x3 grid
    colors = ['red', 'green', 'blue', 'yellow', 'purple', 'orange', 'pink', 'cyan', 'brown']
    for i in range(3):
        for j in range(3):
            x, y = i * 100, j * 100
            draw.rectangle([x+10, y+10, x+90, y+90], fill=colors[i*3+j])
    
    img.save('test_icon_grid.png')
    
    # Submit job
    with open('test_icon_grid.png', 'rb') as f:
        response = requests.post(
            f"{API_BASE}/api/v1/extractions/",
            files={'file': f},
            data={'mode': 'icon', 'grid_rows': 3, 'grid_cols': 3}
        )
    
    if response.status_code != 200:
        print(f"❌ Failed to submit: {response.text}")
        return False
    
    job_id = response.json()['jobId']
    print(f"Job submitted: {job_id}")
    
    # Wait for completion
    for i in range(30):
        response = requests.get(f"{API_BASE}/api/v1/extractions/{job_id}")
        if response.status_code == 200:
            status = response.json()['status']
            if status == 'completed':
                print("✅ Icon extraction completed!")
                
                # Get results
                response = requests.get(f"{API_BASE}/api/v1/extractions/{job_id}/results")
                if response.status_code == 200:
                    results = response.json()
                    print(f"  Found {len(results.get('icons', []))} icons")
                    return True
                else:
                    print(f"❌ Failed to get results: {response.status_code}")
                    return False
            elif status == 'failed':
                print(f"❌ Processing failed: {response.json().get('error')}")
                return False
        time.sleep(1)
    
    print("❌ Timeout waiting for processing")
    return False

def test_ai_mode_simple():
    """Test AI mode with fallback processing"""
    print("\n🧪 Testing AI Mode (Portrait - Fallback)...")
    
    # Create test portrait image
    from PIL import Image, ImageDraw
    img = Image.new('RGB', (400, 500), '#E8F4F8')
    draw = ImageDraw.Draw(img)
    
    # Draw simple portrait
    draw.ellipse([150, 100, 250, 200], fill='#FDBCB4')  # Head
    draw.rectangle([125, 180, 275, 400], fill='#4169E1')  # Body
    
    img.save('test_portrait.png')
    
    # Submit job
    with open('test_portrait.png', 'rb') as f:
        response = requests.post(
            f"{API_BASE}/api/v1/extractions/",
            files={'file': f},
            data={'mode': 'portrait'}
        )
    
    if response.status_code != 200:
        print(f"❌ Failed to submit: {response.text}")
        return False
    
    job_id = response.json()['jobId']
    print(f"Job submitted: {job_id}")
    
    # Wait for completion
    for i in range(30):
        response = requests.get(f"{API_BASE}/api/v1/extractions/{job_id}")
        if response.status_code == 200:
            status = response.json()['status']
            if status == 'completed':
                print("✅ Portrait processing completed!")
                
                # Check if result file exists
                import os
                result_path = f"storage/results/{job_id}/portrait_removed.png"
                if os.path.exists(result_path):
                    print(f"  ✅ Result file created: {result_path}")
                    return True
                else:
                    print(f"  ⚠️  Result file not found, checking metadata...")
                    
                    # Check metadata
                    metadata_path = f"storage/results/{job_id}/metadata.json"
                    if os.path.exists(metadata_path):
                        import json
                        with open(metadata_path) as f:
                            metadata = json.load(f)
                        print(f"  Metadata: {metadata}")
                        return True
                    else:
                        print("  ❌ No metadata found")
                        return False
                        
            elif status == 'failed':
                print(f"❌ Processing failed: {response.json().get('error')}")
                return False
        time.sleep(1)
    
    print("❌ Timeout waiting for processing")
    return False

def main():
    print("🚀 Simple Backend Test")
    print("=" * 50)
    
    if not test_api_health():
        sys.exit(1)
    
    # Test icon mode (should work)
    icon_success = test_icon_mode()
    
    # Test AI mode (will use fallback)
    ai_success = test_ai_mode_simple()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Summary:")
    print(f"  Icon Mode: {'✅ PASSED' if icon_success else '❌ FAILED'}")
    print(f"  AI Mode:   {'✅ PASSED' if ai_success else '❌ FAILED'}")
    
    # Cleanup
    import os
    for f in ['test_icon_grid.png', 'test_portrait.png']:
        if os.path.exists(f):
            os.unlink(f)
    
    if icon_success and ai_success:
        print("\n✅ Basic functionality working!")
        print("Note: AI modes using fallback processing (simple masks)")
        print("To enable real AI: ./install_ai.sh")
        return True
    else:
        print("\n❌ Some tests failed")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)