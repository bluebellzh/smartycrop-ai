#!/usr/bin/env python3
"""
Test script to verify the icon extraction flow
"""
import requests
import time
import json
from pathlib import Path

API_BASE = "http://localhost:8000/api/v1"

def test_extraction_flow():
    print("🧪 Testing Icon Extraction Flow")
    print("=" * 50)
    
    # 1. Create a test image (3x3 grid of colored squares)
    from PIL import Image, ImageDraw
    
    img_size = 300
    grid_size = 3
    cell_size = img_size // grid_size
    
    img = Image.new('RGB', (img_size, img_size), 'white')
    draw = ImageDraw.Draw(img)
    
    colors = [
        '#FF0000', '#00FF00', '#0000FF',
        '#FFFF00', '#FF00FF', '#00FFFF',
        '#FFA500', '#800080', '#008000'
    ]
    
    for i in range(grid_size):
        for j in range(grid_size):
            x1 = j * cell_size + 10
            y1 = i * cell_size + 10
            x2 = (j + 1) * cell_size - 10
            y2 = (i + 1) * cell_size - 10
            
            color = colors[i * grid_size + j]
            draw.rectangle([x1, y1, x2, y2], fill=color)
    
    test_image_path = "test_grid.png"
    img.save(test_image_path)
    print(f"✅ Created test image: {test_image_path}")
    
    # 2. Submit extraction job
    print("\n📤 Submitting extraction job...")
    with open(test_image_path, 'rb') as f:
        files = {'file': f}
        data = {
            'grid_rows': 3,
            'grid_cols': 3
        }
        response = requests.post(f"{API_BASE}/extractions/", files=files, data=data)
    
    if response.status_code != 200:
        print(f"❌ Failed to submit job: {response.status_code}")
        print(response.text)
        return
    
    job_data = response.json()
    job_id = job_data['jobId']
    print(f"✅ Job created: {job_id}")
    
    # 3. Poll job status
    print("\n⏳ Polling job status...")
    max_attempts = 30
    for i in range(max_attempts):
        response = requests.get(f"{API_BASE}/extractions/{job_id}")
        if response.status_code != 200:
            print(f"❌ Failed to get job status: {response.status_code}")
            break
        
        status_data = response.json()
        status = status_data['status']
        progress = status_data.get('progress', 0)
        
        print(f"  Status: {status} (Progress: {progress}%)")
        
        if status == 'completed':
            print("✅ Job completed!")
            break
        elif status == 'failed':
            print(f"❌ Job failed: {status_data.get('error', 'Unknown error')}")
            return
        
        time.sleep(1)
    else:
        print("❌ Job timed out")
        return
    
    # 4. Get results
    print("\n📥 Getting results...")
    response = requests.get(f"{API_BASE}/extractions/{job_id}/results")
    if response.status_code != 200:
        print(f"❌ Failed to get results: {response.status_code}")
        print(response.text)
        return
    
    results = response.json()
    print(f"✅ Got results:")
    print(f"  - Grid: {results['gridInfo']['rows']}x{results['gridInfo']['cols']}")
    print(f"  - Background: {results['gridInfo']['detectedBackground']['type']}")
    print(f"  - Icons extracted: {len(results['icons'])}")
    
    # 5. Test icon download
    if results['icons']:
        print("\n🖼️  Testing icon download...")
        first_icon = results['icons'][0]
        icon_url = first_icon['downloadUrls']['png']
        print(f"  Downloading: {first_icon['name']}")
        
        response = requests.get(icon_url)
        if response.status_code == 200:
            with open(f"test_{first_icon['name']}.png", 'wb') as f:
                f.write(response.content)
            print(f"✅ Successfully downloaded icon")
        else:
            print(f"❌ Failed to download icon: {response.status_code}")
    
    # Cleanup
    Path(test_image_path).unlink(missing_ok=True)
    
    print("\n✨ Test complete!")
    print(f"🔗 View results at: http://localhost:5173/#/results/{job_id}")

if __name__ == "__main__":
    test_extraction_flow()