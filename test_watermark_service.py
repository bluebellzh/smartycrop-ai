#!/usr/bin/env python3
"""
Test the watermark service directly
"""
import sys
import os
from PIL import Image
import io

# Add the API directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'api'))

from app.services.watermark import WatermarkService

def test_watermark_service():
    """Test watermark service with a simple image"""
    print("🧪 Testing Watermark Service")
    print("=" * 40)
    
    # Create a test image
    print("📸 Creating test image...")
    img = Image.new('RGB', (800, 600), color='lightblue')
    
    # Save to bytes
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes = img_bytes.getvalue()
    
    # Initialize watermark service
    print("💧 Initializing watermark service...")
    watermark_service = WatermarkService()
    
    # Apply watermark
    print("🎨 Applying watermark...")
    watermarked_bytes = watermark_service.add_watermark(img_bytes)
    
    # Save result
    output_path = "test_watermarked_output.png"
    with open(output_path, 'wb') as f:
        f.write(watermarked_bytes)
    
    print(f"✅ Watermarked image saved to: {output_path}")
    print(f"   Text: {watermark_service.text}")
    print(f"   Position: {watermark_service.position}")
    print(f"   Opacity: {watermark_service.opacity/255:.1%}")
    
    # Check file size
    original_size = len(img_bytes)
    watermarked_size = len(watermarked_bytes)
    print(f"\n📊 File sizes:")
    print(f"   Original: {original_size:,} bytes")
    print(f"   Watermarked: {watermarked_size:,} bytes")
    print(f"   Difference: {watermarked_size - original_size:,} bytes")

if __name__ == "__main__":
    test_watermark_service()