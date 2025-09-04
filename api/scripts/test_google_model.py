#!/usr/bin/env python3
"""
Test Google Gemini Flash Image 2.5 model with negative prompt support
"""
import asyncio
import sys
import os
import base64
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from app.services.runware_batch_service import RunwareBatchService
from app.core.config import settings
import httpx


async def test_google_model():
    """Test Google Gemini model with reference image and negative prompt"""
    
    # Initialize the batch service
    batch_service = RunwareBatchService()
    
    # Test parameters for Google model
    model_id = "google:4@1"
    
    # Example positive prompt for hairstyle generation
    positive_prompt = """
    根据用户提供的照片，给出九种完全不同的发型设计（日式韩式的甜美发型），
    要求输出白底证件照，输出在一张照片，可以进行不同的发型展示。微笑。
    """
    
    # Example negative prompt to avoid unwanted features
    negative_prompt = "ugly, deformed, blurry, low quality, distorted face, extra fingers"
    
    # Load a test image (you'll need to provide your own test image)
    test_image_path = Path("test_portrait.jpg")
    
    if test_image_path.exists():
        with open(test_image_path, "rb") as f:
            image_data = f.read()
    else:
        print(f"Please provide a test image at {test_image_path}")
        # Create a simple test image for demo
        from PIL import Image
        import io
        
        img = Image.new('RGB', (512, 512), color='white')
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='JPEG')
        img_byte_arr.seek(0)
        image_data = img_byte_arr.getvalue()
    
    # Prepare parameters including negative prompt
    params = {
        "negativePrompt": negative_prompt,
        "outputFormat": "JPEG",
        "outputQuality": 85,
        "numberResults": 1,
        "includeCost": True,
        "CFGScale": 5.5
    }
    
    try:
        # Test single image processing
        print("Testing Google Gemini Flash Image 2.5 model...")
        print(f"Model ID: {model_id}")
        print(f"Positive Prompt: {positive_prompt[:100]}...")
        print(f"Negative Prompt: {negative_prompt}")
        print("-" * 50)
        
        # Process with batch service
        results = await batch_service.process_style_generation_batch(
            [("test_001", image_data, model_id, positive_prompt, params)]
        )
        
        if results:
            result = results[0]
            if result.success:
                print(f"✅ Success!")
                print(f"   Task ID: {result.task_id}")
                print(f"   Cost: ${result.cost:.4f}")
                
                # Save the result
                if result.image_data:
                    output_path = Path("google_model_output.jpg")
                    with open(output_path, "wb") as f:
                        f.write(result.image_data)
                    print(f"   Output saved to: {output_path}")
                
                if result.metadata:
                    print(f"   Metadata: {result.metadata}")
            else:
                print(f"❌ Failed: {result.error}")
        else:
            print("No results returned")
            
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()


async def test_direct_api_call():
    """Test direct API call to Runware with Google model"""
    
    api_key = settings.runware_api_key
    if not api_key:
        print("Runware API key not configured")
        return
    
    print("\nTesting direct API call to Runware...")
    print("-" * 50)
    
    # Prepare a simple test image
    from PIL import Image
    import io
    
    img = Image.new('RGB', (512, 512), color='white')
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    img_byte_arr.seek(0)
    image_data = img_byte_arr.getvalue()
    
    # Encode image as base64
    image_base64 = base64.b64encode(image_data).decode('utf-8')
    reference_image = f"data:image/jpeg;base64,{image_base64}"
    
    # Prepare the request
    payload = [
        {
            "taskType": "imageInference",
            "taskUUID": "test-google-model-001",
            "model": "google:4@1",
            "positivePrompt": "Beautiful portrait with different hairstyles, professional photo",
            "negativePrompt": "ugly, deformed, blurry, low quality",
            "referenceImages": [reference_image],
            "numberResults": 1,
            "outputType": ["dataURI", "URL"],
            "outputFormat": "JPEG",
            "outputQuality": 85,
            "includeCost": True,
            "CFGScale": 5.5
        }
    ]
    
    try:
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                "https://api.runware.ai/tasks",
                json=payload,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
            )
            
            print(f"Response Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print("✅ API call successful!")
                print(f"Response: {data}")
            else:
                print(f"❌ API call failed: {response.text}")
                
    except Exception as e:
        print(f"Error in API call: {str(e)}")


async def main():
    """Run all tests"""
    print("=" * 60)
    print("Google Gemini Flash Image 2.5 Model Test")
    print("=" * 60)
    
    # Test with batch service
    await test_google_model()
    
    # Test direct API call
    await test_direct_api_call()
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())