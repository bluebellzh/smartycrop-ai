"""
Integration tests to verify style generation optimizations work correctly
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """Test that all required modules can be imported"""
    from worker.tasks.style_generation_with_bg_removal import (
        process_style_generation_with_bg_removal,
        generate_style_params,
        process_image_optimized,
        generate_preview_optimized,
    )
    from app.core.sync_redis import (
        SyncCacheManager,
        JobStatusCache,
        ModelParameterCache,
        APIResponseCache,
    )
    from app.core.http_pool import HTTPClientPool
    print("✓ All imports successful")

def test_style_params():
    """Test style parameter generation"""
    from worker.tasks.style_generation_with_bg_removal import generate_style_params
    
    # Test watercolor style
    params = generate_style_params("watercolor", "detailed")
    assert params["guidanceScale"] == 8.5  # 7.5 + 1 for detailed
    assert params["strength"] == 0.8
    assert params["steps"] == 40  # 30 + 10 for detailed
    
    # Test one-line style
    params = generate_style_params("one-line", "minimal")
    assert params["guidanceScale"] == 8.0
    assert params["strength"] == 0.7
    assert params["steps"] == 20  # 25 - 5 for minimal
    
    print("✓ Style parameter generation works correctly")

def test_http_pool_singleton():
    """Test that HTTP pool is a singleton"""
    from app.core.http_pool import HTTPClientPool
    
    pool1 = HTTPClientPool()
    pool2 = HTTPClientPool()
    assert pool1 is pool2
    print("✓ HTTP pool singleton pattern works")

def test_image_optimization():
    """Test image processing optimization"""
    from worker.tasks.style_generation_with_bg_removal import process_image_optimized
    from PIL import Image
    import io
    
    # Create a test image
    img = Image.new('RGB', (100, 100), color='red')
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    image_data = buffer.getvalue()
    
    # Test PNG processing (no conversion needed)
    result, metadata = process_image_optimized(image_data, "PNG")
    assert "processing_time" in metadata
    assert metadata["original_format"] == "PNG"
    
    print("✓ Image optimization works correctly")

def test_preview_generation():
    """Test preview generation optimization"""
    from worker.tasks.style_generation_with_bg_removal import generate_preview_optimized
    from PIL import Image
    import io
    
    # Create a large test image
    img = Image.new('RGB', (2000, 2000), color='blue')
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    large_image = buffer.getvalue()
    
    # Generate preview
    preview = generate_preview_optimized(large_image, max_size=800)
    
    # Verify preview is smaller
    preview_img = Image.open(io.BytesIO(preview))
    assert preview_img.width <= 800
    assert preview_img.height <= 800
    assert preview_img.format == "JPEG"
    
    print("✓ Preview generation works correctly")

def test_cache_manager():
    """Test basic cache manager functionality"""
    from app.core.sync_redis import SyncCacheManager
    from unittest.mock import Mock, patch
    
    with patch('app.core.sync_redis.get_sync_redis') as mock_redis:
        mock_redis_instance = Mock()
        mock_redis.return_value = mock_redis_instance
        
        cache = SyncCacheManager(prefix="test", ttl=100)
        
        # Test key generation
        key = cache._make_key("mykey")
        assert key == "test:mykey"
        
        print("✓ Cache manager works correctly")

def main():
    """Run all integration tests"""
    print("\n=== Running Style Generation Optimization Integration Tests ===\n")
    
    try:
        test_imports()
        test_style_params()
        test_http_pool_singleton()
        test_image_optimization()
        test_preview_generation()
        test_cache_manager()
        
        print("\n✅ All integration tests passed successfully!\n")
        return 0
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}\n")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit(main())