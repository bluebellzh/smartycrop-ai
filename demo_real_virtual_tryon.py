#!/usr/bin/env python3
"""
Demo script for real virtual try-on processor
"""
from real_virtual_tryon_processor import RealVirtualTryOnProcessor
import os
import time

def main():
    """Run real virtual try-on demo"""
    print("🚀 Starting Real Virtual Try-On Demo...")
    
    # Initialize the processor
    processor = RealVirtualTryOnProcessor()
    
    # Test images
    person_image = "test_images/person.png"
    clothing_image = "test_images/top.png"
    
    # Check if test images exist
    if not os.path.exists(person_image):
        print(f"❌ Person image not found: {person_image}")
        print("💡 Run create_test_images.py first to create test images")
        return
    
    if not os.path.exists(clothing_image):
        print(f"❌ Clothing image not found: {clothing_image}")
        print("💡 Run create_test_images.py first to create test images")
        return
    
    print(f"👤 Person image: {person_image}")
    print(f"👕 Clothing image: {clothing_image}")
    
    # Process virtual try-on
    output_path = "test_images/real_tryon_result.png"
    print(f"🔄 Processing virtual try-on...")
    
    start_time = time.time()
    success = processor.process_tryon_simple(person_image, clothing_image, output_path)
    end_time = time.time()
    
    if success:
        print(f"✅ Real virtual try-on completed successfully!")
        print(f"🎨 Result saved to: {output_path}")
        print(f"⏱️ Processing time: {end_time - start_time:.2f} seconds")
        
        # Try with different clothing items
        print("\n🔄 Testing with different clothing items...")
        
        test_items = [
            ("test_images/bottom.png", "test_images/real_tryon_bottom.png", "bottom"),
            ("test_images/hat.png", "test_images/real_tryon_hat.png", "hat"),
            ("test_images/shoes.png", "test_images/real_tryon_shoes.png", "shoes")
        ]
        
        for clothing_path, output_path, item_name in test_items:
            if os.path.exists(clothing_path):
                print(f"  🧥 Processing {item_name}...")
                success = processor.process_tryon_simple(person_image, clothing_path, output_path)
                if success:
                    print(f"  ✅ {item_name.capitalize()} try-on saved to: {output_path}")
                else:
                    print(f"  ❌ {item_name.capitalize()} try-on failed")
    else:
        print("❌ Real virtual try-on failed!")
        print("💡 Check your internet connection and try again")
    
    # Show instructions for getting better results
    print("\n📋 For better results:")
    print("1. Set HUGGINGFACE_API_TOKEN environment variable")
    print("2. Use high-resolution images (512x512 or larger)")
    print("3. Ensure good lighting and clear background")
    print("4. Use front-facing person images")

if __name__ == "__main__":
    main()