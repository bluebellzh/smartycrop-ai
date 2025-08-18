"""
Comprehensive tests for optimized style generation with background removal
"""
import pytest
import uuid
import json
import base64
from unittest.mock import Mock, patch, MagicMock, call
from datetime import datetime
from io import BytesIO
from PIL import Image

from app.models.database import StyleJob, JobStatus, Style, StyleTemplate, AIModel
from worker.tasks.style_generation_with_bg_removal import (
    process_style_generation_with_bg_removal,
    generate_style_params,
    process_image_optimized,
    generate_preview_optimized,
    get_cached_style_params,
    update_job_progress,
    job_transaction
)
from app.core.sync_redis import (
    JobStatusCache,
    ModelParameterCache,
    APIResponseCache,
    SyncCacheManager
)


class TestStyleGeneration:
    """Test suite for style generation optimization"""
    
    @pytest.fixture
    def mock_job(self):
        """Create a mock job with all relationships"""
        job = Mock(spec=StyleJob)
        job.id = uuid.uuid4()
        job.user_id = uuid.uuid4()
        job.status = JobStatus.PENDING
        job.final_prompt = "test prompt"
        job.processing_steps = [
            {"name": "prepare", "status": "pending", "progress": 0},
            {"name": "style", "status": "pending", "progress": 0},
            {"name": "finalize", "status": "pending", "progress": 0}
        ]
        job.model_parameters = {"test_param": "value"}
        job.retry_count = 0
        
        # Mock relationships
        job.style = Mock(spec=Style)
        job.style.code = "watercolor"
        
        job.template = Mock(spec=StyleTemplate)
        job.template.code = "detailed"
        
        job.model = Mock(spec=AIModel)
        job.model.model_id = "test-model-v1"
        job.model.default_parameters = {"steps": 30}
        
        return job
    
    @pytest.fixture
    def sample_image_data(self):
        """Create sample image data for testing"""
        img = Image.new('RGB', (100, 100), color='red')
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        return buffer.getvalue()
    
    def test_style_params_generation(self):
        """Test style parameter generation and caching"""
        params = generate_style_params("watercolor", "detailed")
        
        assert params["guidanceScale"] == 7.5
        assert params["strength"] == 0.8
        assert params["steps"] == 40  # 30 base + 10 for detailed
        
        # Test caching
        with patch.object(ModelParameterCache, 'get_style_params', return_value=params):
            cached_params = get_cached_style_params("watercolor", "detailed")
            assert cached_params == params
    
    def test_image_processing_optimization(self, sample_image_data):
        """Test optimized image processing"""
        # Test PNG format (no conversion needed for PNG->PNG)
        result, metadata = process_image_optimized(sample_image_data, "PNG")
        assert metadata["original_format"] == "PNG"
        assert "processing_time" in metadata
        
        # Create RGBA image for JPEG conversion test
        img = Image.new('RGBA', (100, 100), color=(255, 0, 0, 128))
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        rgba_data = buffer.getvalue()
        
        # Test JPEG conversion from RGBA
        result, metadata = process_image_optimized(rgba_data, "JPEG")
        assert metadata["original_mode"] == "RGBA"
        
        # Verify result is valid JPEG
        img_result = Image.open(BytesIO(result))
        assert img_result.format == "JPEG"
        assert img_result.mode == "RGB"
    
    def test_preview_generation_optimization(self, sample_image_data):
        """Test optimized preview generation"""
        # Create large image
        img = Image.new('RGB', (2000, 2000), color='blue')
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        large_image = buffer.getvalue()
        
        preview = generate_preview_optimized(large_image, max_size=800)
        
        # Check preview is smaller
        preview_img = Image.open(BytesIO(preview))
        assert preview_img.width <= 800
        assert preview_img.height <= 800
        assert preview_img.format == "JPEG"
    
    @patch('worker.tasks.style_generation_with_bg_removal.job_transaction')
    @patch('worker.tasks.style_generation_with_bg_removal.RunwarePortraitService')
    @patch('worker.tasks.style_generation_with_bg_removal.RunwareIntegration')
    @patch('worker.tasks.style_generation_with_bg_removal.UserStyleStorageService')
    def test_background_removal_caching(
        self,
        mock_storage,
        mock_runware,
        mock_portrait,
        mock_transaction,
        mock_job,
        sample_image_data
    ):
        """Test that background removal results are cached"""
        # Setup mocks
        mock_transaction.return_value.__enter__.return_value = (Mock(), mock_job)
        
        bg_removed_data = b"background_removed_image"
        mock_portrait_instance = Mock()
        mock_portrait_instance.remove_background_sync.return_value = (
            bg_removed_data,
            {"cost": 0.01}
        )
        mock_portrait.return_value = mock_portrait_instance
        
        mock_runware.generate_style_sync.return_value = Mock(
            success=True,
            image_data=b"styled_image",
            cost=0.02,
            metadata={}
        )
        
        # First call - should perform background removal
        with patch.object(SyncCacheManager, 'get', return_value=None):
            with patch.object(SyncCacheManager, 'set') as mock_cache_set:
                process_style_generation_with_bg_removal(
                    Mock(request=Mock(id="task1", retries=0)),
                    str(mock_job.id),
                    sample_image_data
                )
                
                # Verify background removal was called
                mock_portrait_instance.remove_background_sync.assert_called_once_with(sample_image_data)
                
                # Verify cache was set
                cache_calls = mock_cache_set.call_args_list
                bg_cache_call = [c for c in cache_calls if 'bg_removed:' in str(c)]
                assert len(bg_cache_call) > 0
        
        # Second call - should use cached background removal
        cached_bg = {
            "data": bg_removed_data.hex(),
            "metadata": {"cost": 0.01}
        }
        with patch.object(SyncCacheManager, 'get', return_value=cached_bg):
            mock_portrait_instance.reset_mock()
            
            process_style_generation_with_bg_removal(
                Mock(request=Mock(id="task2", retries=0)),
                str(mock_job.id),
                sample_image_data
            )
            
            # Verify background removal was NOT called again
            mock_portrait_instance.remove_background_sync.assert_not_called()
    
    @patch('worker.tasks.style_generation_with_bg_removal.job_transaction')
    @patch('worker.tasks.style_generation_with_bg_removal.RunwarePortraitService')
    @patch('worker.tasks.style_generation_with_bg_removal.RunwareIntegration')
    def test_api_response_caching(
        self,
        mock_runware,
        mock_portrait,
        mock_transaction,
        mock_job,
        sample_image_data
    ):
        """Test that API responses are cached for duplicate requests"""
        # Setup mocks
        mock_transaction.return_value.__enter__.return_value = (Mock(), mock_job)
        
        bg_removed_data = b"background_removed_image"
        mock_portrait.return_value.remove_background_sync.return_value = (
            bg_removed_data,
            {"cost": 0.01}
        )
        
        styled_image = b"styled_image_data"
        mock_runware.generate_style_sync.return_value = Mock(
            success=True,
            image_data=styled_image,
            cost=0.02,
            metadata={"model": "test"}
        )
        
        # First call - should make API request
        with patch.object(APIResponseCache, 'get_cached_response', return_value=None):
            with patch.object(APIResponseCache, 'cache_response') as mock_cache_response:
                process_style_generation_with_bg_removal(
                    Mock(request=Mock(id="task1", retries=0)),
                    str(mock_job.id),
                    sample_image_data
                )
                
                # Verify API was called
                mock_runware.generate_style_sync.assert_called_once()
                
                # Verify response was cached
                mock_cache_response.assert_called_once()
        
        # Second call - should use cached response
        cached_response = {
            "image_data": styled_image.hex(),
            "cost": 0.02,
            "metadata": {"model": "test"}
        }
        with patch.object(APIResponseCache, 'get_cached_response', return_value=cached_response):
            mock_runware.generate_style_sync.reset_mock()
            
            process_style_generation_with_bg_removal(
                Mock(request=Mock(id="task2", retries=0)),
                str(mock_job.id),
                sample_image_data
            )
            
            # Verify API was NOT called again
            mock_runware.generate_style_sync.assert_not_called()
    
    @patch('worker.tasks.style_generation_with_bg_removal.job_transaction')
    def test_database_transaction_optimization(self, mock_transaction, mock_job):
        """Test that database commits are minimized"""
        mock_session = Mock()
        mock_transaction.return_value.__enter__.return_value = (mock_session, mock_job)
        
        with patch('worker.tasks.style_generation_with_bg_removal.RunwarePortraitService'):
            with patch('worker.tasks.style_generation_with_bg_removal.RunwareIntegration'):
                process_style_generation_with_bg_removal(
                    Mock(request=Mock(id="task1", retries=0)),
                    str(mock_job.id),
                    b"test_image"
                )
        
        # Count the number of transaction contexts (each has one commit)
        # Should be 3-4 maximum (initial, model config check, final)
        transaction_calls = mock_transaction.call_count
        assert transaction_calls <= 4, f"Too many database transactions: {transaction_calls}"
    
    @patch('worker.tasks.style_generation_with_bg_removal.JobStatusCache')
    def test_redis_progress_updates(self, mock_job_cache, mock_job, sample_image_data):
        """Test that progress updates are sent to Redis"""
        mock_cache_instance = Mock()
        mock_job_cache.return_value = mock_cache_instance
        
        with patch('worker.tasks.style_generation_with_bg_removal.job_transaction'):
            with patch('worker.tasks.style_generation_with_bg_removal.update_job_progress') as mock_update:
                with patch('worker.tasks.style_generation_with_bg_removal.RunwarePortraitService'):
                    with patch('worker.tasks.style_generation_with_bg_removal.RunwareIntegration'):
                        process_style_generation_with_bg_removal(
                            Mock(request=Mock(id="task1", retries=0)),
                            str(mock_job.id),
                            sample_image_data
                        )
                
                # Verify progress updates were sent
                progress_calls = mock_update.call_args_list
                assert len(progress_calls) >= 3  # prepare, style, finalize
                
                # Check progress values increase
                progress_values = [call[0][2] for call in progress_calls]  # Get progress float
                assert progress_values == sorted(progress_values)  # Should be in ascending order
    
    def test_job_transaction_context_manager(self, mock_job):
        """Test the job transaction context manager"""
        with patch('worker.tasks.style_generation_with_bg_removal.SyncSessionLocal') as mock_session_local:
            mock_session = Mock()
            mock_session.query.return_value.options.return_value.filter.return_value.first.return_value = mock_job
            mock_session_local.return_value = mock_session
            
            # Test successful transaction
            with job_transaction(str(mock_job.id)) as (session, job):
                assert session == mock_session
                assert job == mock_job
            
            mock_session.commit.assert_called_once()
            mock_session.close.assert_called_once()
            
            # Test failed transaction
            mock_session.reset_mock()
            try:
                with job_transaction(str(mock_job.id)) as (session, job):
                    raise ValueError("Test error")
            except ValueError:
                pass
            
            mock_session.rollback.assert_called_once()
            mock_session.close.assert_called_once()
    
    def test_background_removal_fallback(self, mock_job, sample_image_data):
        """Test that original image is used if background removal fails"""
        with patch('worker.tasks.style_generation_with_bg_removal.job_transaction'):
            with patch('worker.tasks.style_generation_with_bg_removal.RunwarePortraitService') as mock_portrait:
                # Make background removal fail
                mock_portrait.return_value.remove_background_sync.side_effect = Exception("BG removal failed")
                
                with patch('worker.tasks.style_generation_with_bg_removal.RunwareIntegration') as mock_runware:
                    mock_runware.generate_style_sync.return_value = Mock(
                        success=True,
                        image_data=b"styled",
                        cost=0.02,
                        metadata={}
                    )
                    
                    process_style_generation_with_bg_removal(
                        Mock(request=Mock(id="task1", retries=0)),
                        str(mock_job.id),
                        sample_image_data
                    )
                    
                    # Verify style generation was called with original image
                    call_args = mock_runware.generate_style_sync.call_args
                    assert call_args[1]['image_data'] == sample_image_data


class TestHTTPConnectionPooling:
    """Test HTTP connection pooling optimization"""
    
    def test_singleton_http_pool(self):
        """Test that HTTP pool is a singleton"""
        from app.core.http_pool import HTTPClientPool
        
        pool1 = HTTPClientPool()
        pool2 = HTTPClientPool()
        
        assert pool1 is pool2
    
    def test_sync_client_reuse(self):
        """Test that sync client is reused"""
        from app.core.http_pool import HTTPClientPool
        
        pool = HTTPClientPool()
        client1 = pool.get_sync_client()
        client2 = pool.get_sync_client()
        
        assert client1 is client2
    
    @patch('httpx.Client')
    def test_client_configuration(self, mock_client_class):
        """Test that client is configured with proper limits"""
        from app.core.http_pool import HTTPClientPool
        
        pool = HTTPClientPool()
        pool._client = None  # Reset to force creation
        pool.get_sync_client()
        
        mock_client_class.assert_called_once()
        call_kwargs = mock_client_class.call_args[1]
        
        assert call_kwargs['http2'] is True
        assert call_kwargs['follow_redirects'] is True
        assert call_kwargs['limits'].max_connections == 20
        assert call_kwargs['limits'].max_keepalive_connections == 10


class TestRedisCaching:
    """Test Redis caching functionality"""
    
    @patch('redis.Redis')
    def test_sync_cache_manager(self, mock_redis):
        """Test synchronous cache manager"""
        from app.core.sync_redis import SyncCacheManager
        
        mock_redis_instance = Mock()
        mock_redis.return_value = mock_redis_instance
        
        cache = SyncCacheManager(prefix="test", ttl=100)
        
        # Test set
        cache.set("key1", {"data": "value"})
        mock_redis_instance.set.assert_called_with(
            "test:key1",
            '{"data": "value"}',
            ex=100
        )
        
        # Test get
        mock_redis_instance.get.return_value = '{"data": "value"}'
        result = cache.get("key1")
        assert result == {"data": "value"}
    
    def test_job_status_cache(self):
        """Test job status cache functionality"""
        from app.core.sync_redis import JobStatusCache
        
        with patch('app.core.sync_redis.get_sync_redis') as mock_get_redis:
            mock_redis = Mock()
            mock_get_redis.return_value = mock_redis
            
            cache = JobStatusCache()
            
            # Test status update
            cache.update_status("job123", {"status": "processing"})
            
            # Verify set was called
            assert mock_redis.method_calls[0][0] == 'set'
            
            # Verify publish was called for real-time updates
            publish_calls = [c for c in mock_redis.method_calls if c[0] == 'publish']
            assert len(publish_calls) == 1
    
    def test_api_response_cache_key_generation(self):
        """Test API response cache key generation"""
        from app.core.sync_redis import APIResponseCache
        
        cache = APIResponseCache()
        
        image_data = b"test_image"
        model = "test-model"
        prompt = "test prompt"
        params = {"param1": "value1", "param2": "value2"}
        
        key1 = cache._generate_cache_key(
            hashlib.md5(image_data).hexdigest(),
            model, prompt, params
        )
        
        # Same inputs should generate same key
        key2 = cache._generate_cache_key(
            hashlib.md5(image_data).hexdigest(),
            model, prompt, params
        )
        
        assert key1 == key2
        
        # Different inputs should generate different keys
        key3 = cache._generate_cache_key(
            hashlib.md5(b"different").hexdigest(),
            model, prompt, params
        )
        
        assert key1 != key3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])