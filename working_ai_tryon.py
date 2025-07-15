#!/usr/bin/env python3
"""
Working AI Virtual Try-On using Gradio Client
"""
import os
import time
from gradio_client import Client
from PIL import Image
import tempfile

class WorkingAIVirtualTryOn:
    """Working AI virtual try-on using Gradio client"""
    
    def __init__(self):
        self.spaces = [
            "yisol/IDM-VTON",
            "Kwai-Kolors/Kolors-Virtual-Try-On",
            "zhengchong/CatVTON",
            "multimodalart/Florence-2-PromptGen-VLM"
        ]
        self.working_client = None
        
    def find_working_space(self):
        """Find a working virtual try-on space"""
        for space in self.spaces:
            try:
                print(f"🔍 Trying space: {space}")
                client = Client(space)
                self.working_client = client
                print(f"✅ Connected to: {space}")
                return True
            except Exception as e:
                print(f"❌ Failed to connect to {space}: {e}")
                continue
        
        print("❌ No working spaces found")
        return False
    
    def process_with_idm_vton(self, person_image_path, garment_image_path, output_path):
        """Process with IDM-VTON space"""
        try:
            client = Client("yisol/IDM-VTON")
            
            result = client.predict(
                person_image_path,   # person image
                garment_image_path,  # garment image
                "Virtual Try-On",    # prompt
                True,               # is_checked
                True,               # is_checked_crop
                0,                  # denoising_steps
                42,                 # seed
                api_name="/tryon"
            )
            
            # Save result
            if result and isinstance(result, str):
                # Copy result to output path
                with open(result, 'rb') as src, open(output_path, 'wb') as dst:
                    dst.write(src.read())
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ IDM-VTON failed: {e}")
            return False
    
    def process_with_kolors(self, person_image_path, garment_image_path, output_path):
        """Process with Kolors Virtual Try-On"""
        try:
            client = Client("Kwai-Kolors/Kolors-Virtual-Try-On")
            
            result = client.predict(
                person_image_path,   # person image
                garment_image_path,  # garment image
                api_name="/tryon"
            )
            
            # Save result
            if result and isinstance(result, str):
                with open(result, 'rb') as src, open(output_path, 'wb') as dst:
                    dst.write(src.read())
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ Kolors failed: {e}")
            return False
    
    def process_with_catvton(self, person_image_path, garment_image_path, output_path):
        """Process with CatVTON"""
        try:
            client = Client("zhengchong/CatVTON")
            
            result = client.predict(
                person_image_path,   # person image
                garment_image_path,  # garment image
                "Virtual Try-On",    # prompt
                42,                 # seed
                api_name="/process"
            )
            
            # Save result
            if result and isinstance(result, str):
                with open(result, 'rb') as src, open(output_path, 'wb') as dst:
                    dst.write(src.read())
                return True
            
            return False
            
        except Exception as e:
            print(f"❌ CatVTON failed: {e}")
            return False
    
    def process_tryon(self, person_image_path, garment_image_path, output_path):
        """Process virtual try-on with multiple fallbacks"""
        methods = [
            ("IDM-VTON", self.process_with_idm_vton),
            ("Kolors", self.process_with_kolors),
            ("CatVTON", self.process_with_catvton)
        ]
        
        for name, method in methods:
            try:
                print(f"🚀 Trying {name}...")
                if method(person_image_path, garment_image_path, output_path):
                    print(f"✅ {name} succeeded!")
                    return True
                else:
                    print(f"❌ {name} failed")
            except Exception as e:
                print(f"❌ {name} error: {e}")
        
        print("❌ All AI methods failed")
        return False

def test_working_ai():
    """Test the working AI virtual try-on"""
    print("🚀 Testing Working AI Virtual Try-On")
    print("=" * 50)
    
    # Set token
    os.environ['HUGGINGFACE_API_TOKEN'] = "hf_REDACTED"
    
    # Initialize processor
    processor = WorkingAIVirtualTryOn()
    
    # Test images
    person_image = "test_images/person.png"
    garment_image = "test_images/top.png"
    output_path = "test_images/working_ai_result.png"
    
    if not os.path.exists(person_image):
        print("❌ Test images not found. Creating them...")
        os.system("python create_test_images.py")
    
    print(f"👤 Person: {person_image}")
    print(f"👕 Garment: {garment_image}")
    print(f"📁 Output: {output_path}")
    
    # Process try-on
    start_time = time.time()
    success = processor.process_tryon(person_image, garment_image, output_path)
    end_time = time.time()
    
    if success:
        print(f"🎉 Working AI virtual try-on completed!")
        print(f"⏱️ Processing time: {end_time - start_time:.2f} seconds")
        print(f"📊 Result file size: {os.path.getsize(output_path)} bytes")
        print(f"🎨 Result saved to: {output_path}")
    else:
        print("❌ All AI methods failed")
        print("💡 This might be due to:")
        print("   - Spaces being down or overloaded")
        print("   - Rate limiting on free tier")
        print("   - Model updates or changes")
        print("   - Network connectivity issues")

if __name__ == "__main__":
    test_working_ai()