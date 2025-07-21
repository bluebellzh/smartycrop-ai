#!/usr/bin/env python3
"""
Test AI Model Loading
====================
Quick test to verify AI models are loading correctly
"""

import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

def test_ai_model_loading():
    """Test if AI models load correctly"""
    print("🧪 Testing AI Model Loading...")
    print("=" * 50)
    
    try:
        # Import the AI background remover
        from ai_background_remover import AdvancedBackgroundRemover, ProcessingQuality, AdvancedBackgroundAnalyzer
        print("✅ AI modules imported successfully")
        
        # Initialize the processor
        processor = AdvancedBackgroundRemover(models_dir="models", quality=ProcessingQuality.HIGH_QUALITY)
        print("✅ AdvancedBackgroundRemover initialized")
        
        # Test model loading
        models_to_test = ["u2net", "rmbg-1.4", "sam-mobile"]
        
        for model_name in models_to_test:
            print(f"\n🔍 Testing model: {model_name}")
            model = processor.model_manager.load_model(model_name)
            if model is not None:
                print(f"✅ Model {model_name} loaded successfully")
                # Test model inputs/outputs
                try:
                    inputs = model.get_inputs()
                    outputs = model.get_outputs()
                    print(f"   📥 Input shape: {inputs[0].shape}")
                    print(f"   📤 Output shape: {outputs[0].shape}")
                except Exception as e:
                    print(f"   ⚠️  Could not get model info: {e}")
            else:
                print(f"❌ Failed to load model {model_name}")
        
        # Test background analyzer
        analyzer = AdvancedBackgroundAnalyzer()
        print(f"\n✅ AdvancedBackgroundAnalyzer initialized")
        
        print(f"\n🎯 Device detected: {processor.model_manager.device}")
        print(f"🔧 Quality level: {processor.quality}")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Try: pip install -r requirements-ai.txt")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_ai_model_loading()
    if success:
        print("\n🎉 AI model loading test completed successfully!")
    else:
        print("\n💥 AI model loading test failed!")
        sys.exit(1)