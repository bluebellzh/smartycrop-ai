#!/usr/bin/env python3
"""
Real Working AI Virtual Try-On with proper API calls
"""
import os
import time
from gradio_client import Client
from PIL import Image
import tempfile
import json

class RealWorkingAIVirtualTryOn:
    """Real working AI virtual try-on with proper API calls"""
    
    def __init__(self):
        self.token = os.environ.get('HUGGINGFACE_API_TOKEN')
        
    def process_with_idm_vton(self, person_image_path, garment_image_path, output_path):
        """Process with IDM-VTON using correct API"""
        try:
            print("🚀 Connecting to IDM-VTON...")
            client = Client("yisol/IDM-VTON")
            
            # Prepare the dict parameter (background, layers, composite)
            image_dict = {
                "background": person_image_path,
                "layers": [],
                "composite": None
            }
            
            print("📤 Sending request to IDM-VTON...")
            result = client.predict(
                image_dict,            # dict with person image
                garment_image_path,    # garment image
                "Virtual Try-On",      # garment description
                True,                  # is_checked
                False,                 # is_checked_crop
                30,                    # denoise_steps
                42,                    # seed
                api_name="/tryon"
            )
            
            print(f"📥 Received result: {result}")
            
            # Extract the output image
            if result and len(result) > 0:
                output_image_path = result[0]  # First element is the output
                
                # Copy result to output path
                if output_image_path and os.path.exists(output_image_path):
                    with open(output_image_path, 'rb') as src, open(output_path, 'wb') as dst:
                        dst.write(src.read())
                    print(f"✅ IDM-VTON result saved to: {output_path}")
                    return True
            
            print("❌ IDM-VTON: No valid output received")
            return False
            
        except Exception as e:
            print(f"❌ IDM-VTON error: {e}")
            return False
    
    def process_with_ootdiffusion(self, person_image_path, garment_image_path, output_path):
        """Process with OOTDiffusion"""
        try:
            print("🚀 Connecting to OOTDiffusion...")
            client = Client("levihsu/OOTDiffusion")
            
            print("📤 Sending request to OOTDiffusion...")
            result = client.predict(
                person_image_path,     # person image
                garment_image_path,    # garment image
                "Upper-body",          # category
                1,                     # n_samples
                20,                    # n_steps
                2.0,                   # image_scale
                42,                    # seed
                api_name="/process_dc"
            )
            
            print(f"📥 Received result: {result}")
            
            # Extract the output image from gallery
            if result and len(result) > 0:
                gallery_item = result[0]
                if gallery_item and 'image' in gallery_item:
                    output_image_path = gallery_item['image']
                    
                    # Copy result to output path
                    if output_image_path and os.path.exists(output_image_path):
                        with open(output_image_path, 'rb') as src, open(output_path, 'wb') as dst:
                            dst.write(src.read())
                        print(f"✅ OOTDiffusion result saved to: {output_path}")
                        return True
            
            print("❌ OOTDiffusion: No valid output received")
            return False
            
        except Exception as e:
            print(f"❌ OOTDiffusion error: {e}")
            return False
    
    def process_tryon(self, person_image_path, garment_image_path, output_path):
        """Process virtual try-on with real AI models"""
        
        # Check if files exist
        if not os.path.exists(person_image_path):
            print(f"❌ Person image not found: {person_image_path}")
            return False
        
        if not os.path.exists(garment_image_path):
            print(f"❌ Garment image not found: {garment_image_path}")
            return False
        
        print(f"👤 Person: {person_image_path}")
        print(f"👕 Garment: {garment_image_path}")
        print(f"📁 Output: {output_path}")
        
        # Try different AI models
        methods = [
            ("OOTDiffusion", self.process_with_ootdiffusion),
            ("IDM-VTON", self.process_with_idm_vton),
        ]
        
        for name, method in methods:
            try:
                print(f"\n🤖 Trying {name}...")
                if method(person_image_path, garment_image_path, output_path):
                    print(f"🎉 {name} succeeded!")
                    return True
                else:
                    print(f"❌ {name} failed")
            except Exception as e:
                print(f"❌ {name} error: {e}")
        
        print("❌ All AI methods failed")
        return False

def test_real_working_ai():
    """Test the real working AI virtual try-on"""
    print("🚀 Testing Real Working AI Virtual Try-On")
    print("🔑 Using Hugging Face token for authentication")
    print("=" * 60)
    
    # Set token
    os.environ['HUGGINGFACE_API_TOKEN'] = "hf_REDACTED"
    
    # Initialize processor
    processor = RealWorkingAIVirtualTryOn()
    
    # Test images
    person_image = "test_images/person.png"
    garment_image = "test_images/top.png"
    output_path = "test_images/real_working_ai_result.png"
    
    if not os.path.exists(person_image):
        print("❌ Test images not found. Creating them...")
        os.system("python create_test_images.py")
    
    # Process try-on
    start_time = time.time()
    success = processor.process_tryon(person_image, garment_image, output_path)
    end_time = time.time()
    
    if success:
        print(f"\n🎉 Real AI virtual try-on completed!")
        print(f"⏱️ Processing time: {end_time - start_time:.2f} seconds")
        
        if os.path.exists(output_path):
            file_size = os.path.getsize(output_path)
            print(f"📊 Result file size: {file_size} bytes")
            print(f"🎨 Result saved to: {output_path}")
            
            # Show image info
            try:
                with Image.open(output_path) as img:
                    print(f"📏 Image dimensions: {img.size}")
                    print(f"🎨 Image mode: {img.mode}")
            except Exception as e:
                print(f"⚠️ Could not read image info: {e}")
    else:
        print("\n❌ Real AI virtual try-on failed!")
        print("💡 This could be due to:")
        print("   - Hugging Face Spaces being overloaded")
        print("   - Rate limiting on free tier")
        print("   - Model maintenance or updates")
        print("   - Network connectivity issues")
        print("   - Image format incompatibilities")

if __name__ == "__main__":
    test_real_working_ai()