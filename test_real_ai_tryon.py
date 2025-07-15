#!/usr/bin/env python3
"""
Test real AI virtual try-on with Hugging Face token
"""
import os
from real_virtual_tryon_processor import RealVirtualTryOnProcessor

def test_real_ai_tryon():
    """Test real AI virtual try-on functionality"""
    token = os.environ.get('HUGGINGFACE_API_TOKEN')
    
    if not token:
        print("❌ HUGGINGFACE_API_TOKEN not found")
        print("💡 Please set your token first:")
        print("   export HUGGINGFACE_API_TOKEN='hf_your_token_here'")
        return
    
    print(f"🔑 Using token: {token[:10]}...")
    
    # Initialize processor
    processor = RealVirtualTryOnProcessor()
    
    # Test images
    person_image = "test_images/person.png"
    clothing_image = "test_images/top.png"
    output_path = "test_images/real_ai_result.png"
    
    if not os.path.exists(person_image):
        print("❌ Test images not found. Creating them...")
        os.system("python create_test_images.py")
    
    print("🚀 Testing real AI virtual try-on...")
    print(f"👤 Person: {person_image}")
    print(f"👕 Clothing: {clothing_image}")
    
    # Test the processor
    success = processor.process_tryon_simple(person_image, clothing_image, output_path)
    
    if success:
        print("✅ Real AI virtual try-on completed!")
        print(f"🎨 Result saved to: {output_path}")
        print("🔥 You now have access to state-of-the-art virtual try-on!")
    else:
        print("❌ Real AI virtual try-on failed")
        print("💡 This might be due to:")
        print("   - API rate limits")
        print("   - Model temporarily unavailable")
        print("   - Network issues")
        print("   - The system will fall back to overlay method")

if __name__ == "__main__":
    test_real_ai_tryon()