#!/usr/bin/env python3
"""
Test the API integration for Runware portrait mode
"""
import requests
import base64
from PIL import Image
from io import BytesIO
import json

def create_test_portrait():
    """Create a test portrait image"""
    img = Image.new('RGB', (400, 600), color='lightblue')
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    
    # Draw a simple face
    draw.ellipse([150, 100, 250, 250], fill='peachpuff', outline='black')
    draw.ellipse([170, 140, 190, 160], fill='black')  # left eye
    draw.ellipse([210, 140, 230, 160], fill='black')  # right eye
    draw.arc([170, 180, 230, 210], 0, 180, fill='black', width=2)  # mouth
    draw.rectangle([100, 250, 300, 600], fill='darkgreen', outline='black')  # body
    
    # Convert to bytes
    buffer = BytesIO()
    img.save(buffer, format='JPEG')
    buffer.seek(0)
    return buffer.read()

def test_api_portrait_mode():
    """Test portrait mode through the API"""
    print("Testing Portrait Mode API Integration")
    print("=====================================\n")
    
    # API configuration
    base_url = "http://localhost:8000"
    api_key = "test-api-key"  # Replace with actual API key if needed
    
    # Create test image
    print("1. Creating test portrait image...")
    image_data = create_test_portrait()
    print(f"   ✓ Created test image ({len(image_data)} bytes)")
    
    # Test health endpoint
    print("\n2. Checking API health...")
    try:
        response = requests.get(f"{base_url}/api/v1/health")
        if response.status_code == 200:
            health_data = response.json()
            runware_status = health_data.get("services", {}).get("runware", {})
            print(f"   ✓ API is healthy")
            print(f"   ✓ Runware status: {runware_status.get('status', 'unknown')}")
            print(f"   ✓ Runware model: {runware_status.get('model', 'not configured')}")
            print(f"   ✓ API key configured: {runware_status.get('api_key_configured', False)}")
        else:
            print(f"   ✗ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"   ✗ Cannot connect to API: {e}")
        print("   Make sure the API is running: cd api && uvicorn app.main:app --reload")
        return
    
    # Test portrait processing
    print("\n3. Testing portrait background removal...")
    
    # Prepare request
    files = {
        'file': ('portrait.jpg', image_data, 'image/jpeg')
    }
    
    data = {
        'mode': 'portrait',
        'background': json.dumps({
            'type': 'transparent'
        })
    }
    
    headers = {
        'X-API-Key': api_key
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/v1/process",
            files=files,
            data=data,
            headers=headers
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✓ Processing successful")
            print(f"   ✓ Job ID: {result.get('job_id', 'N/A')}")
            print(f"   ✓ Status: {result.get('status', 'N/A')}")
            
            # Check if files were returned
            if 'files' in result:
                print(f"   ✓ Files returned: {list(result['files'].keys())}")
        else:
            print(f"   ✗ Processing failed: {response.status_code}")
            print(f"   ✗ Error: {response.text}")
    except Exception as e:
        print(f"   ✗ Request failed: {e}")
    
    # Test different background types
    print("\n4. Testing background replacement options...")
    
    background_configs = [
        {"type": "color", "value": "#FF0000", "name": "red"},
        {"type": "color", "value": "#00FF00", "name": "green"},
        {"type": "gradient", "start": "#FF0000", "end": "#0000FF", "name": "gradient"}
    ]
    
    for bg_config in background_configs:
        data['background'] = json.dumps(bg_config)
        
        try:
            response = requests.post(
                f"{base_url}/api/v1/process",
                files={'file': ('portrait.jpg', image_data, 'image/jpeg')},
                data=data,
                headers=headers
            )
            
            if response.status_code == 200:
                print(f"   ✓ {bg_config['name']} background: OK")
            else:
                print(f"   ✗ {bg_config['name']} background: Failed ({response.status_code})")
        except Exception as e:
            print(f"   ✗ {bg_config['name']} background: Error - {e}")
    
    print("\n" + "="*50)
    print("API INTEGRATION TEST COMPLETE")
    print("="*50)

if __name__ == "__main__":
    test_api_portrait_mode()