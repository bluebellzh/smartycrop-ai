#!/usr/bin/env python3
"""
Test script for Runware AI portrait background removal integration
"""
import asyncio
import os
import sys
from pathlib import Path
from PIL import Image
import base64
from io import BytesIO

# Add the API directory to the path
sys.path.append(str(Path(__file__).parent / "api"))

from app.services.runware_portrait_service import RunwarePortraitService
from app.core.config import Settings


async def test_runware_portrait():
    """Test Runware portrait background removal"""
    
    # Check if API key is set
    if not os.environ.get("RUNWARE_API_KEY"):
        print("ERROR: Please set RUNWARE_API_KEY environment variable")
        print("Example: export RUNWARE_API_KEY=your_api_key_here")
        return
    
    # Create test settings
    settings = Settings(
        runware_api_key=os.environ.get("RUNWARE_API_KEY"),
        enable_runware_portrait=True,
        runware_model="runware:110@1",  # Bria RMBG 2.0
        runware_cost_limit_per_day=1.0  # $1 limit for testing
    )
    
    # Initialize service
    service = RunwarePortraitService()
    service.api_key = settings.runware_api_key
    service.model = settings.runware_model
    
    # Test with a sample portrait image
    test_image_path = "test_portrait.jpg"
    
    if not os.path.exists(test_image_path):
        print(f"Creating test portrait image at {test_image_path}")
        # Create a simple test portrait image
        img = Image.new('RGB', (400, 600), color='lightblue')
        from PIL import ImageDraw
        draw = ImageDraw.Draw(img)
        # Draw a simple face
        draw.ellipse([150, 100, 250, 250], fill='peachpuff', outline='black')
        # Eyes
        draw.ellipse([170, 140, 190, 160], fill='black')
        draw.ellipse([210, 140, 230, 160], fill='black')
        # Mouth
        draw.arc([170, 180, 230, 210], 0, 180, fill='black', width=2)
        # Body
        draw.rectangle([100, 250, 300, 600], fill='darkgreen', outline='black')
        
        img.save(test_image_path)
        print(f"Created test image: {test_image_path}")
    
    # Read test image
    with open(test_image_path, 'rb') as f:
        image_data = f.read()
    
    print(f"\nTesting Runware portrait background removal with {service.model}")
    print(f"Input image size: {len(image_data) / 1024:.1f} KB")
    
    try:
        # Remove background
        result_data, metadata = await service.remove_background_http(image_data)
        
        print(f"\nSuccess! Background removed.")
        print(f"Output image size: {len(result_data) / 1024:.1f} KB")
        print(f"Processing time: {metadata['processing_time']:.2f} seconds")
        print(f"API cost: ${metadata['cost']:.4f}")
        print(f"Output format: {metadata['mode']}")
        print(f"Image dimensions: {metadata['original_size']}")
        
        # Save result
        output_path = "test_portrait_removed.png"
        with open(output_path, 'wb') as f:
            f.write(result_data)
        print(f"\nResult saved to: {output_path}")
        
        # Test background replacement
        print("\nTesting background replacement...")
        
        # Load result as RGBA
        img = Image.open(BytesIO(result_data))
        print(f"Result image mode: {img.mode}")
        
        # Apply different backgrounds
        backgrounds = [
            {"type": "color", "value": "#FF0000", "name": "red"},
            {"type": "color", "value": "#00FF00", "name": "green"},
            {"type": "color", "value": "#0000FF", "name": "blue"},
        ]
        
        for bg_config in backgrounds:
            # Create background
            bg = Image.new("RGBA", img.size, bg_config["value"])
            
            # Composite
            result = Image.alpha_composite(bg, img)
            
            # Save
            output_name = f"test_portrait_{bg_config['name']}_bg.png"
            result.save(output_name)
            print(f"Created {output_name}")
        
        print("\nRunware integration test completed successfully!")
        
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()


async def test_cost_tracking():
    """Test cost tracking and limits"""
    print("\n=== Testing Cost Tracking ===")
    
    service = RunwarePortraitService()
    service.api_key = os.environ.get("RUNWARE_API_KEY")
    
    # Simulate cost tracking
    await service._track_cost(0.0025)  # $0.0025 per image
    print(f"Daily cost so far: ${service.daily_cost:.4f}")
    
    # Check limit
    can_process = await service._check_daily_limit()
    print(f"Can process more images: {can_process}")


if __name__ == "__main__":
    print("Runware Portrait Integration Test")
    print("=================================")
    
    # Run tests
    asyncio.run(test_runware_portrait())
    asyncio.run(test_cost_tracking())