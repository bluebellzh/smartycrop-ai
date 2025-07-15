#!/usr/bin/env python3
"""
Compare virtual try-on methods
"""
from virtual_tryon_processor import VirtualTryOnProcessor
from real_virtual_tryon_processor import RealVirtualTryOnProcessor
import os
import time

def main():
    """Compare different virtual try-on methods"""
    print("🔄 Comparing Virtual Try-On Methods...")
    
    # Test images
    person_image = "test_images/person.png"
    clothing_items = {
        'top': 'test_images/top.png'
    }
    
    # Check if test images exist
    if not os.path.exists(person_image):
        print(f"❌ Person image not found: {person_image}")
        return
    
    if not os.path.exists(clothing_items['top']):
        print(f"❌ Clothing image not found: {clothing_items['top']}")
        return
    
    print(f"👤 Person image: {person_image}")
    print(f"👕 Clothing items: {len(clothing_items)} items")
    
    # Method 1: Enhanced processor (tries real AI first, then overlay)
    print("\n🚀 Method 1: Enhanced Processor (Real AI + Overlay Fallback)")
    processor = VirtualTryOnProcessor()
    
    output_path_1 = "test_images/enhanced_tryon_result.png"
    start_time = time.time()
    success_1 = processor.process_tryon(person_image, clothing_items, output_path_1)
    end_time = time.time()
    
    if success_1:
        print(f"✅ Enhanced method completed successfully!")
        print(f"🎨 Result saved to: {output_path_1}")
        print(f"⏱️ Processing time: {end_time - start_time:.2f} seconds")
    else:
        print("❌ Enhanced method failed!")
    
    # Method 2: Real processor only
    print("\n🤖 Method 2: Real AI Processor Only")
    real_processor = RealVirtualTryOnProcessor()
    
    output_path_2 = "test_images/real_ai_tryon_result.png"
    start_time = time.time()
    success_2 = real_processor.process_tryon_simple(person_image, clothing_items['top'], output_path_2)
    end_time = time.time()
    
    if success_2:
        print(f"✅ Real AI method completed successfully!")
        print(f"🎨 Result saved to: {output_path_2}")
        print(f"⏱️ Processing time: {end_time - start_time:.2f} seconds")
    else:
        print("❌ Real AI method failed!")
    
    # Method 3: Simple overlay only
    print("\n🎨 Method 3: Simple Overlay Only")
    output_path_3 = "test_images/overlay_tryon_result.png"
    start_time = time.time()
    success_3 = processor._process_tryon_overlay(person_image, clothing_items, output_path_3)
    end_time = time.time()
    
    if success_3:
        print(f"✅ Overlay method completed successfully!")
        print(f"🎨 Result saved to: {output_path_3}")
        print(f"⏱️ Processing time: {end_time - start_time:.2f} seconds")
    else:
        print("❌ Overlay method failed!")
    
    # Summary
    print("\n📊 Summary:")
    print(f"Enhanced processor: {'✅ Success' if success_1 else '❌ Failed'}")
    print(f"Real AI processor: {'✅ Success' if success_2 else '❌ Failed'}")
    print(f"Simple overlay: {'✅ Success' if success_3 else '❌ Failed'}")
    
    # Show all results
    print("\n📋 Results:")
    results = [
        (output_path_1, "Enhanced", success_1),
        (output_path_2, "Real AI", success_2),
        (output_path_3, "Overlay", success_3)
    ]
    
    for path, method, success in results:
        if success and os.path.exists(path):
            print(f"  📁 {method}: {path}")
    
    print("\n💡 Tips for better results:")
    print("1. Set HUGGINGFACE_API_TOKEN environment variable for real AI processing")
    print("2. Use front-facing person photos")
    print("3. Use clothing images with transparent backgrounds")
    print("4. Ensure good lighting and image quality")

if __name__ == "__main__":
    main()