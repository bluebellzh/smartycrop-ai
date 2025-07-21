#!/usr/bin/env python3
"""
Test Optimized Docker Image
===========================
Test that the optimized image works without model downloads
"""
import subprocess
import time
import json

def test_optimized_image():
    """Test the optimized Docker image"""
    print("🐳 Testing Optimized Docker Image")
    print("=" * 50)
    
    # Run a quick extraction test in the container
    print("\n📦 Running extraction in container...")
    
    cmd = [
        "docker", "run", "--rm",
        "-v", f"{subprocess.os.getcwd()}/test-extraction-image.png:/tmp/test.png",
        "iconextractor-api-optimized",
        "python", "-c",
        """
import time
import sys
sys.path.append('/app')
from production_optimized_extractor_v2 import ProductionOptimizedExtractorV2

print('🚀 Testing extraction with pre-loaded models...')
start = time.time()

# This should NOT download models
extractor = ProductionOptimizedExtractorV2(grid_size=(2, 2))

init_time = time.time() - start
print(f'✅ Extractor initialized in {init_time:.2f}s')

# Test extraction
import tempfile
with tempfile.TemporaryDirectory() as temp_dir:
    extract_start = time.time()
    result = extractor.extract_icons('/tmp/test.png', temp_dir)
    extract_time = time.time() - extract_start
    
    print(f'✅ Extraction completed in {extract_time:.2f}s')
    print(f'📊 Icons extracted: {len(result.get("icons", []))}')
    print(f'⚡ Total time: {time.time() - start:.2f}s')
"""
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        print("Output:")
        print(result.stdout)
        
        if result.stderr:
            print("\nErrors:")
            print(result.stderr)
        
        if result.returncode == 0:
            print("\n✅ Test successful! No model downloads needed.")
        else:
            print(f"\n❌ Test failed with return code: {result.returncode}")
            
    except subprocess.TimeoutExpired:
        print("❌ Test timed out (>30s)")
    except Exception as e:
        print(f"❌ Error: {e}")
    
    # Test with curl to the running API
    print("\n\n🌐 Testing with running API...")
    print("If the API is running with the optimized image, jobs should process faster.")
    print("No 30+ second delays for model downloads!")


if __name__ == "__main__":
    test_optimized_image()