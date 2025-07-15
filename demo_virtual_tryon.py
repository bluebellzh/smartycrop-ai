#!/usr/bin/env python3
"""
Demo script for virtual try-on processor
"""
from virtual_tryon_processor import VirtualTryOnProcessor
import os

def main():
    """Run virtual try-on demo"""
    processor = VirtualTryOnProcessor()
    
    # Test images
    person_image = "test_images/person.png"
    clothing_items = {
        'top': 'test_images/top.png',
        'bottom': 'test_images/bottom.png',
        'shoes': 'test_images/shoes.png',
        'hat': 'test_images/hat.png'
    }
    
    # Check if test images exist
    if not os.path.exists(person_image):
        print("❌ Person image not found. Run create_test_images.py first!")
        return
    
    for category, path in clothing_items.items():
        if not os.path.exists(path):
            print(f"❌ {category} image not found: {path}")
            return
    
    print("🎬 Starting Virtual Try-On Demo...")
    print(f"👤 Person image: {person_image}")
    print(f"👕 Clothing items: {len(clothing_items)} items")
    
    # Process virtual try-on
    output_path = "test_images/tryon_result.png"
    success = processor.process_tryon(person_image, clothing_items, output_path)
    
    if success:
        print(f"✅ Virtual try-on completed successfully!")
        print(f"🎨 Result saved to: {output_path}")
        
        # Show what was processed
        print("\n📋 Processing Summary:")
        print(f"   • Person image: {person_image}")
        for category, path in clothing_items.items():
            print(f"   • {category.capitalize()}: {path}")
        print(f"   • Output: {output_path}")
    else:
        print("❌ Virtual try-on failed!")

if __name__ == "__main__":
    main()