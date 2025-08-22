#!/usr/bin/env python3
"""
Test Runware API upscaling and HD image generation capabilities
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

import httpx
import json
import base64
from datetime import datetime
from PIL import Image
import io

# Get API key from environment
RUNWARE_API_KEY = os.getenv("RUNWARE_API_KEY")
RUNWARE_API_URL = "https://api.runware.ai/v1/tasks"

async def test_upscaling():
    """Test image upscaling capabilities"""
    
    if not RUNWARE_API_KEY:
        print("❌ RUNWARE_API_KEY not set in environment")
        return
    
    print("🔬 Testing Runware API Upscaling Capabilities")
    print("=" * 60)
    
    # Create a small test image
    test_image = Image.new('RGB', (512, 512), color='blue')
    
    # Add some text to make it interesting
    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(test_image)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 48)
    except:
        font = ImageFont.load_default()
    
    draw.text((100, 200), "TEST IMAGE", fill='white', font=font)
    draw.text((150, 250), "512x512", fill='yellow', font=font)
    
    # Convert to bytes
    img_buffer = io.BytesIO()
    test_image.save(img_buffer, format='PNG')
    img_bytes = img_buffer.getvalue()
    
    # Encode to base64
    img_base64 = base64.b64encode(img_bytes).decode('utf-8')
    img_data_uri = f"data:image/png;base64,{img_base64}"
    
    print(f"📸 Created test image: {test_image.size}")
    
    # Test 1: Try upscaling with upscaleFactor
    print("\n🧪 Test 1: Image Upscaling with upscaleFactor")
    print("-" * 40)
    
    upscale_payload = [
        {
            "taskType": "imageUpscale",
            "taskUUID": "test-upscale-1",
            "inputImage": img_data_uri,
            "upscaleFactor": 4,  # Try to upscale 4x (512 -> 2048)
            "outputFormat": "PNG",
            "outputType": ["dataURI"],
            "includeCost": True
        }
    ]
    
    async with httpx.AsyncClient(timeout=60) as client:
        try:
            response = await client.post(
                RUNWARE_API_URL,
                json=upscale_payload,
                headers={
                    "Authorization": f"Bearer {RUNWARE_API_KEY}",
                    "Content-Type": "application/json"
                }
            )
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Upscaling successful!")
                print(f"Response structure: {json.dumps(result, indent=2)[:500]}...")
                
                # Extract and analyze the upscaled image
                if isinstance(result, list) and len(result) > 0:
                    task_result = result[0]
                    if 'imageDataURI' in task_result or 'outputImageDataURI' in task_result:
                        data_uri = task_result.get('imageDataURI') or task_result.get('outputImageDataURI')
                        # Decode and check dimensions
                        header, encoded = data_uri.split(',', 1)
                        img_bytes = base64.b64decode(encoded)
                        upscaled_img = Image.open(io.BytesIO(img_bytes))
                        print(f"📏 Upscaled image dimensions: {upscaled_img.size}")
                        print(f"💰 Cost: {task_result.get('cost', 'N/A')}")
            else:
                print(f"❌ Failed: {response.text}")
                
        except Exception as e:
            print(f"❌ Error during upscaling test: {str(e)}")
    
    # Test 2: Try generating HD image directly with SeedEdit 3.0
    print("\n🧪 Test 2: HD Image Generation with SeedEdit 3.0")
    print("-" * 40)
    
    hd_payload = [
        {
            "taskType": "imageInference",
            "taskUUID": "test-hd-generation",
            "model": "bytedance:4@1",  # SeedEdit 3.0
            "positivePrompt": "A beautiful landscape painting, high quality, detailed",
            "width": 2048,
            "height": 2048,
            "numberResults": 1,
            "outputFormat": "JPEG",
            "outputQuality": 95,
            "outputType": ["URL"],
            "includeCost": True,
            "CFGScale": 5.5,
            "advancedFeatures": {
                "guidanceEndStepPercentage": 75
            }
        }
    ]
    
    async with httpx.AsyncClient(timeout=120) as client:
        try:
            response = await client.post(
                RUNWARE_API_URL,
                json=hd_payload,
                headers={
                    "Authorization": f"Bearer {RUNWARE_API_KEY}",
                    "Content-Type": "application/json"
                }
            )
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ HD generation request successful!")
                print(f"Response: {json.dumps(result, indent=2)[:500]}...")
                
                if isinstance(result, list) and len(result) > 0:
                    task_result = result[0]
                    print(f"💰 Cost: {task_result.get('cost', 'N/A')}")
                    if 'imageURL' in task_result or 'outputImageURL' in task_result:
                        img_url = task_result.get('imageURL') or task_result.get('outputImageURL')
                        print(f"🔗 Image URL: {img_url[:100]}...")
            else:
                print(f"❌ Failed: {response.text}")
                
        except Exception as e:
            print(f"❌ Error during HD generation test: {str(e)}")
    
    # Test 3: Image enhancement/restoration
    print("\n🧪 Test 3: Image Enhancement/Restoration")
    print("-" * 40)
    
    enhance_payload = [
        {
            "taskType": "imageInference",
            "taskUUID": "test-enhance",
            "model": "bytedance:4@1",
            "positivePrompt": "enhance quality, restore details, sharpen, improve clarity, high resolution",
            "referenceImages": [img_data_uri],
            "strength": 0.5,  # Lower strength to preserve original
            "width": 1024,
            "height": 1024,
            "numberResults": 1,
            "outputFormat": "PNG",
            "outputType": ["dataURI"],
            "includeCost": True,
            "CFGScale": 3.0,  # Lower CFG for closer to original
        }
    ]
    
    async with httpx.AsyncClient(timeout=60) as client:
        try:
            response = await client.post(
                RUNWARE_API_URL,
                json=enhance_payload,
                headers={
                    "Authorization": f"Bearer {RUNWARE_API_KEY}",
                    "Content-Type": "application/json"
                }
            )
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Enhancement successful!")
                print(f"Response: {json.dumps(result, indent=2)[:500]}...")
                
                if isinstance(result, list) and len(result) > 0:
                    task_result = result[0]
                    print(f"💰 Cost: {task_result.get('cost', 'N/A')}")
            else:
                print(f"❌ Failed: {response.text}")
                
        except Exception as e:
            print(f"❌ Error during enhancement test: {str(e)}")
    
    print("\n" + "=" * 60)
    print("📊 Summary of Capabilities:")
    print("1. Upscaling: Use 'imageUpscale' taskType with upscaleFactor (2-4x)")
    print("2. HD Generation: Specify width/height up to 2048x2048 in imageInference")
    print("3. Enhancement: Use imageInference with reference image and restoration prompts")
    print("4. Photo Restoration: Combine upscaling + enhancement with appropriate prompts")

if __name__ == "__main__":
    asyncio.run(test_upscaling())