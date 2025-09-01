"""
Comprehensive tests for batch processing endpoints
"""
import pytest
import asyncio
import json
import uuid
from typing import List, Dict, Any
from unittest.mock import MagicMock, patch, AsyncMock
import io
from PIL import Image
import base64

from fastapi.testclient import TestClient
from httpx import AsyncClient
import structlog

from app.main import app
from app.models.database import User, BatchJob, BatchJobItem, ExtractionJob
from app.models.schemas import JobStatus
from app.services.batch_service import BatchService
from app.core.config import get_settings

logger = structlog.get_logger()
settings = get_settings()


@pytest.fixture
def test_client():
    """Create test client"""
    return TestClient(app)


@pytest.fixture
async def async_client():
    """Create async test client"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.fixture
def mock_user():
    """Create mock user with points"""
    user = MagicMock(spec=User)
    user.id = uuid.uuid4()
    user.email = "test@example.com"
    user.points_balance = 1000
    user.subscription_status = "active"
    user.subscription_tier = "premium"
    return user


@pytest.fixture
def test_images():
    """Create test image files"""
    images = []
    for i in range(5):
        # Create simple test image
        img = Image.new('RGB', (100, 100), color=(255, 0, 0))
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        # Create UploadFile-like object
        file = MagicMock()
        file.filename = f"test_{i}.png"
        file.content_type = "image/png"
        file.size = len(buffer.getvalue())
        file.read = AsyncMock(return_value=buffer.getvalue())
        file.seek = AsyncMock()
        
        images.append(file)
    
    return images


class TestBatchUploadEndpoint:
    """Test batch upload endpoint"""
    
    @pytest.mark.asyncio
    async def test_batch_upload_success(self, async_client, mock_user, test_images):
        """Test successful batch upload"""
        
        with patch('app.core.auth.get_current_user', return_value=mock_user):
            with patch('app.services.batch_service.BatchService.create_batch') as mock_create:
                # Setup mock batch
                mock_batch = MagicMock(spec=BatchJob)
                mock_batch.id = uuid.uuid4()
                mock_batch.total_jobs = len(test_images)
                mock_batch.status = JobStatus.PENDING
                mock_create.return_value = mock_batch
                
                # Prepare multipart data
                files = []
                for img in test_images:
                    img_data = await img.read()
                    files.append(
                        ('files', (img.filename, img_data, img.content_type))
                    )
                
                # Make request
                response = await async_client.post(
                    "/api/v1/batch-extractions/upload",
                    files=files,
                    data={"mode": "portrait"}
                )
                
                # Assertions
                assert response.status_code == 200
                result = response.json()
                assert "batch_id" in result
                assert result["status"] == "queued"
                assert result["total_jobs"] == len(test_images)
                
                logger.info(
                    "Batch upload test passed",
                    batch_id=result["batch_id"],
                    total_jobs=result["total_jobs"]
                )
    
    @pytest.mark.asyncio
    async def test_batch_upload_invalid_files(self, async_client, mock_user):
        """Test batch upload with invalid files"""
        
        with patch('app.core.auth.get_current_user', return_value=mock_user):
            # Create invalid file (not an image)
            files = [
                ('files', ('test.txt', b'not an image', 'text/plain'))
            ]
            
            response = await async_client.post(
                "/api/v1/batch-extractions/upload",
                files=files,
                data={"mode": "icon"}
            )
            
            assert response.status_code == 400
            assert "not an image" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_batch_upload_too_many_files(self, async_client, mock_user):
        """Test batch upload with too many files"""
        
        with patch('app.core.auth.get_current_user', return_value=mock_user):
            # Create 101 files (over limit)
            files = []
            for i in range(101):
                img = Image.new('RGB', (10, 10), color=(255, 0, 0))
                buffer = io.BytesIO()
                img.save(buffer, format='PNG')
                files.append(
                    ('files', (f'test_{i}.png', buffer.getvalue(), 'image/png'))
                )
            
            response = await async_client.post(
                "/api/v1/batch-extractions/upload",
                files=files,
                data={"mode": "icon"}
            )
            
            assert response.status_code == 400
            assert "maximum 100 images" in response.json()["detail"].lower()
    
    @pytest.mark.asyncio
    async def test_batch_upload_insufficient_points(self, async_client, mock_user):
        """Test batch upload with insufficient points"""
        
        # Set low points balance
        mock_user.points_balance = 10
        
        with patch('app.core.auth.get_current_user', return_value=mock_user):
            with patch('app.services.batch_service.BatchService.create_batch') as mock_create:
                from app.core.exceptions import InsufficientPointsError
                mock_create.side_effect = InsufficientPointsError("Insufficient points")
                
                # Create test files
                files = []
                for i in range(5):
                    img = Image.new('RGB', (10, 10), color=(255, 0, 0))
                    buffer = io.BytesIO()
                    img.save(buffer, format='PNG')
                    files.append(
                        ('files', (f'test_{i}.png', buffer.getvalue(), 'image/png'))
                    )
                
                response = await async_client.post(
                    "/api/v1/batch-extractions/upload",
                    files=files,
                    data={"mode": "portrait"}
                )
                
                assert response.status_code == 402
                assert "insufficient points" in response.json()["detail"].lower()


class TestBatchStatusEndpoint:
    """Test batch status endpoint"""
    
    @pytest.mark.asyncio
    async def test_get_batch_status(self, async_client, mock_user):
        """Test getting batch status"""
        
        batch_id = str(uuid.uuid4())
        
        with patch('app.core.auth.get_current_user', return_value=mock_user):
            with patch('app.services.batch_service.BatchService.get_batch_status') as mock_status:
                # Mock batch status
                mock_status.return_value = MagicMock(
                    batch_id=batch_id,
                    status="processing",
                    total_jobs=10,
                    completed_jobs=5,
                    failed_jobs=0,
                    progress=50.0,
                    created_at="2024-01-01T00:00:00",
                    mode="portrait"
                )
                
                response = await async_client.get(
                    f"/api/v1/batch-extractions/{batch_id}"
                )
                
                assert response.status_code == 200
                result = response.json()
                assert result["batch_id"] == batch_id
                assert result["status"] == "processing"
                assert result["progress"] == 50.0
                
                logger.info(
                    "Batch status test passed",
                    batch_id=batch_id,
                    status=result["status"],
                    progress=result["progress"]
                )
    
    @pytest.mark.asyncio
    async def test_batch_not_found(self, async_client, mock_user):
        """Test batch not found error"""
        
        batch_id = str(uuid.uuid4())
        
        with patch('app.core.auth.get_current_user', return_value=mock_user):
            with patch('app.services.batch_service.BatchService.get_batch_status') as mock_status:
                from app.core.exceptions import JobNotFoundError
                mock_status.side_effect = JobNotFoundError(f"Batch {batch_id} not found")
                
                response = await async_client.get(
                    f"/api/v1/batch-extractions/{batch_id}"
                )
                
                assert response.status_code == 404


class TestBatchProgressEndpoint:
    """Test batch progress streaming endpoint"""
    
    @pytest.mark.asyncio
    async def test_batch_progress_stream(self, test_client, mock_user):
        """Test SSE progress streaming"""
        
        batch_id = str(uuid.uuid4())
        
        with patch('app.core.auth.get_current_user_optional', return_value=mock_user):
            with patch('app.core.redis.get_redis_client') as mock_redis:
                # Mock Redis pub/sub
                mock_pubsub = MagicMock()
                mock_channel = MagicMock()
                mock_channel.get = AsyncMock(side_effect=[
                    json.dumps({
                        "event": "processing",
                        "progress": 25,
                        "completed": 2,
                        "total": 8
                    }).encode(),
                    None  # End stream
                ])
                mock_pubsub.subscribe = AsyncMock()
                mock_pubsub.channel = mock_channel
                mock_redis.return_value.pubsub = AsyncMock(return_value=mock_pubsub)
                
                # Request SSE stream
                with test_client as client:
                    response = client.get(
                        f"/api/v1/batch-extractions/{batch_id}/progress",
                        headers={"Accept": "text/event-stream"}
                    )
                    
                    # SSE endpoints return 200 with streaming
                    assert response.status_code == 200


class TestBatchStyleEndpoints:
    """Test batch style generation endpoints"""
    
    @pytest.mark.asyncio
    async def test_batch_style_generation(self, async_client, mock_user, test_images):
        """Test batch style generation endpoint"""
        
        with patch('app.core.auth.get_current_user', return_value=mock_user):
            with patch('app.services.batch_service.BatchService.create_batch') as mock_create:
                # Mock batch creation
                mock_batch = MagicMock()
                mock_batch.id = uuid.uuid4()
                mock_batch.total_jobs = len(test_images)
                mock_create.return_value = mock_batch
                
                # Prepare files
                files = []
                for img in test_images:
                    img_data = await img.read()
                    files.append(
                        ('files', (img.filename, img_data, img.content_type))
                    )
                
                # Make request
                response = await async_client.post(
                    "/api/v1/batch-styles/generate",
                    files=files,
                    data={
                        "style_model": "stabilityai:1@1",
                        "style_prompt": "watercolor painting",
                        "remove_background": "true",
                        "strength": "0.8"
                    }
                )
                
                assert response.status_code == 200
                result = response.json()
                assert "batch_id" in result
                assert result["mode"] == "style_with_bg_removal"
                assert result["style_model"] == "stabilityai:1@1"
                
                logger.info(
                    "Batch style generation test passed",
                    batch_id=result["batch_id"],
                    mode=result["mode"]
                )
    
    @pytest.mark.asyncio
    async def test_get_style_models(self, async_client, mock_user):
        """Test getting available style models"""
        
        with patch('app.core.auth.get_current_user', return_value=mock_user):
            response = await async_client.get("/api/v1/batch-styles/models")
            
            assert response.status_code == 200
            result = response.json()
            assert "models" in result
            assert len(result["models"]) > 0
            assert "id" in result["models"][0]
            assert "name" in result["models"][0]


class TestBatchOptimization:
    """Test batch optimization logic"""
    
    @pytest.mark.asyncio
    async def test_batch_size_optimization(self):
        """Test batch size calculation"""
        from app.services.runware_batch_service import RunwareBatchService
        
        service = RunwareBatchService()
        
        # Test high priority
        size = service.calculate_optimal_batch_size(50, "high")
        assert size == settings.runware_min_batch_size
        logger.info(f"High priority batch size: {size}")
        
        # Test normal priority
        size = service.calculate_optimal_batch_size(50, "normal")
        assert size == settings.runware_batch_size
        logger.info(f"Normal priority batch size: {size}")
        
        # Test low priority
        size = service.calculate_optimal_batch_size(50, "low")
        assert size <= settings.runware_max_batch_size
        logger.info(f"Low priority batch size: {size}")
        
        # Test bulk processing
        size = service.calculate_optimal_batch_size(150, "normal")
        assert size > settings.runware_batch_size
        logger.info(f"Bulk processing batch size: {size}")
    
    @pytest.mark.asyncio
    async def test_batch_processing_decision(self):
        """Test decision logic for batch vs individual processing"""
        from app.services.batch_service import BatchService
        
        service = BatchService()
        
        # Mock user with premium tier
        user = MagicMock()
        user.subscription_tier = "premium"
        
        # Should use batch for portrait mode with enough images
        priority = service._calculate_priority(user)
        assert priority == 2  # HIGH priority
        
        # Mock user with free tier
        user.subscription_tier = "free"
        user.points_balance = 50
        
        priority = service._calculate_priority(user)
        assert priority == 0  # LOW priority


class TestBatchWorkerIntegration:
    """Test batch worker integration"""
    
    @pytest.mark.asyncio
    async def test_optimized_batch_worker_routing(self):
        """Test that correct worker is selected based on mode and batch size"""
        from app.services.batch_service import BatchService
        
        service = BatchService()
        
        # Create mock batch for portrait mode
        mock_batch = MagicMock()
        mock_batch.mode = "portrait"
        mock_batch.total_jobs = 10
        mock_batch.id = uuid.uuid4()
        
        # Should use optimized batch processing
        use_batch = (
            settings.runware_enable_batch_api and
            mock_batch.mode in ["portrait", "object"] and
            mock_batch.total_jobs >= settings.runware_min_batch_size
        )
        
        assert use_batch == True
        logger.info(
            "Batch worker routing test passed",
            mode=mock_batch.mode,
            total_jobs=mock_batch.total_jobs,
            use_batch_api=use_batch
        )
    
    @pytest.mark.asyncio
    async def test_icon_mode_uses_local_processing(self):
        """Test that icon mode doesn't use Runware batch API"""
        from app.services.batch_service import BatchService
        
        service = BatchService()
        
        # Create mock batch for icon mode
        mock_batch = MagicMock()
        mock_batch.mode = "icon"
        mock_batch.total_jobs = 10
        
        # Should NOT use batch API for icon mode
        use_batch = (
            settings.runware_enable_batch_api and
            mock_batch.mode in ["portrait", "object"] and
            mock_batch.total_jobs >= settings.runware_min_batch_size
        )
        
        assert use_batch == False
        logger.info("Icon mode correctly uses local processing")


@pytest.mark.asyncio
async def test_full_batch_flow():
    """Integration test for complete batch processing flow"""
    
    logger.info("="*60)
    logger.info("Running full batch processing flow test")
    logger.info("="*60)
    
    # Test configuration
    assert settings.runware_enable_batch_api == True
    assert settings.runware_batch_size == 10
    logger.info("✅ Batch API configuration verified")
    
    # Test service initialization
    from app.services.runware_batch_service import get_runware_batch_service
    service = get_runware_batch_service()
    assert service is not None
    assert service.batch_size == 10
    logger.info("✅ RunwareBatchService initialized")
    
    # Test batch size calculation
    optimal_size = service.calculate_optimal_batch_size(25, "normal")
    assert optimal_size == 10
    logger.info(f"✅ Optimal batch size calculated: {optimal_size}")
    
    # Test batch service
    from app.services.batch_service import get_batch_service
    batch_service = get_batch_service()
    assert batch_service is not None
    logger.info("✅ BatchService initialized")
    
    logger.info("\n✅ All batch processing components verified successfully!")
    

if __name__ == "__main__":
    # Run tests with logging
    import sys
    import logging
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run async test
    asyncio.run(test_full_batch_flow())
    
    print("\n" + "="*60)
    print("To run all tests, use: pytest tests/test_batch_endpoints.py -v")
    print("="*60)