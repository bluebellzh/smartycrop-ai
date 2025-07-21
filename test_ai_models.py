#!/usr/bin/env python3
"""
Test script to validate AI models installation and functionality
"""
import os
import sys
import asyncio
from pathlib import Path
from PIL import Image
import tempfile

# Add the API directory to the path
sys.path.insert(0, str(Path(__file__).parent / "api"))

from app.core.ai_models import AIModelManager
from app.core.config import get_settings

async def test_ai_models():
    """Test AI models installation and functionality"""
    print("🤖 Testing AI Models")
    print("=" * 50)
    
    # Initialize AI model manager
    ai_manager = AIModelManager()
    
    # Test initialization
    print("1. Initializing AI models...")
    await ai_manager.initialize()
    
    # Get model info
    model_info = ai_manager.get_model_info()
    print(f"   Available: {model_info['available']}")
    print(f"   rembg Available: {model_info['rembg_available']}")
    print(f"   Models Loaded: {model_info['models_loaded']}")
    print(f"   Loaded Models: {model_info['loaded_models']}")
    
    if not ai_manager.is_available():
        print("⚠️  AI models not available - will use simulation mode")
        print("   This is expected if rembg is not installed")
        return
    
    # Test background removal
    print("\n2. Testing background removal...")
    
    # Create a test image
    test_image = Image.new('RGB', (100, 100), color='red')
    test_image_path = Path(tempfile.mktemp(suffix='.png'))
    test_image.save(test_image_path)
    
    try:
        # Test with general model
        print("   Testing general model...")
        with open(test_image_path, 'rb') as f:
            image_data = f.read()
        
        result = await ai_manager.remove_background(image_data, mode="general")
        print(f"   General model result: {len(result)} bytes")
        
        # Test with portrait model  
        print("   Testing portrait model...")
        result = await ai_manager.remove_background(image_data, mode="portrait")
        print(f"   Portrait model result: {len(result)} bytes")
        
        print("✅ AI models working correctly!")
        
    except Exception as e:
        print(f"❌ Error testing AI models: {e}")
    finally:
        # Cleanup
        if test_image_path.exists():
            test_image_path.unlink()

def test_imports():
    """Test that all required imports are available"""
    print("📦 Testing imports...")
    
    try:
        import rembg
        print("✅ rembg imported successfully")
        
        from rembg import new_session
        print("✅ rembg.new_session available")
        
        import torch
        print("✅ torch imported successfully")
        
        import onnxruntime
        print("✅ onnxruntime imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

async def test_health_endpoint():
    """Test the AI models health endpoint"""
    print("\n🏥 Testing health endpoint...")
    
    try:
        import httpx
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8080/api/v1/health/ai-models")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Health endpoint working: {data['status']}")
                return True
            else:
                print(f"❌ Health endpoint failed: {response.status_code}")
                return False
    except Exception as e:
        print(f"⚠️  Could not test health endpoint: {e}")
        print("   (This is expected if the server isn't running)")
        return False

async def main():
    """Main test function"""
    print("🔬 AI Models Test Suite")
    print("=" * 50)
    
    # Test imports first
    if not test_imports():
        print("\n❌ Import tests failed. Please install AI dependencies:")
        print("   pip install -r requirements-ai.txt")
        print("   pip install rembg[new]")
        return
    
    # Test AI models
    await test_ai_models()
    
    # Test health endpoint (if server is running)
    await test_health_endpoint()
    
    print("\n✅ AI Models test completed!")

if __name__ == "__main__":
    asyncio.run(main())