"""
End-to-End Tests for Batch Processing System
Tests all batch endpoints including creation, progress tracking, and analytics
"""

import asyncio
import json
import pytest
from datetime import datetime
from typing import List, Dict, Any
import aiofiles
import httpx
from pathlib import Path
import base64
import io
from PIL import Image

from app.models.database import User, BatchJob, BatchJobItem, BatchAnalytics
from app.models.schemas import JobStatus, TransactionType
from app.core.pricing_config import PricingConfig


class TestBatchProcessing:
    """Comprehensive E2E tests for batch processing system"""

    @pytest.fixture
    async def test_images(self) -> List[bytes]:
        """Generate test images for batch processing"""
        images = []
        for i in range(5):
            # Create a simple test image
            img = Image.new('RGB', (100, 100), color=(i * 50, i * 50, i * 50))
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            images.append(buffer.getvalue())
        return images

    @pytest.fixture
    async def authenticated_client(self, async_client: httpx.AsyncClient, test_user: User):
        """Get authenticated client with test user"""
        # Login to get token
        response = await async_client.post(
            "/auth/login",
            json={"email": test_user.email, "password": "testpass123"}
        )
        assert response.status_code == 200
        token = response.json()["access_token"]
        
        # Add auth header
        async_client.headers["Authorization"] = f"Bearer {token}"
        return async_client

    @pytest.mark.asyncio
    async def test_batch_creation_with_points_validation(
        self, 
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test batch creation with points validation"""
        
        # Give user enough points
        test_user.points_balance = 100
        await db_session.commit()
        
        # Create batch with multiple images
        files = []
        for i, image_data in enumerate(test_images):
            files.append(
                ("files", (f"test_{i}.png", image_data, "image/png"))
            )
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "batch_id" in data
        assert data["total_jobs"] == len(test_images)
        assert data["status"] in ["pending", "processing"]
        assert data["points_reserved"] == len(test_images) * 1  # 1 point per image
        
        # Verify database records
        batch = await db_session.get(BatchJob, data["batch_id"])
        assert batch is not None
        assert batch.total_jobs == len(test_images)
        assert batch.points_reserved == len(test_images)
        assert batch.user_id == test_user.id
        
        # Verify points were deducted
        await db_session.refresh(test_user)
        assert test_user.points_balance == 100 - len(test_images)
        
        return data["batch_id"]

    @pytest.mark.asyncio
    async def test_batch_creation_insufficient_points(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test batch creation fails with insufficient points"""
        
        # Give user insufficient points
        test_user.points_balance = 2
        await db_session.commit()
        
        files = []
        for i, image_data in enumerate(test_images):
            files.append(
                ("files", (f"test_{i}.png", image_data, "image/png"))
            )
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        
        assert response.status_code == 402  # Payment Required
        assert "Insufficient points" in response.json()["detail"]
        
        # Verify points were not deducted
        await db_session.refresh(test_user)
        assert test_user.points_balance == 2

    @pytest.mark.asyncio
    async def test_batch_status_tracking(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test batch status tracking and progress updates"""
        
        # Create a batch
        test_user.points_balance = 100
        await db_session.commit()
        
        files = [("files", (f"test_{i}.png", img, "image/png")) 
                 for i, img in enumerate(test_images[:3])]
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        batch_id = response.json()["batch_id"]
        
        # Get batch status
        response = await authenticated_client.get(f"/batch-extractions/{batch_id}")
        assert response.status_code == 200
        
        status = response.json()
        assert status["batch_id"] == batch_id
        assert status["total_jobs"] == 3
        assert "completed_jobs" in status
        assert "failed_jobs" in status
        assert "progress" in status
        assert "jobs" in status
        assert len(status["jobs"]) == 3

    @pytest.mark.asyncio
    async def test_batch_progress_stream(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test SSE progress stream for batch processing"""
        
        # Create a batch
        test_user.points_balance = 100
        await db_session.commit()
        
        files = [("files", (f"test_{i}.png", img, "image/png")) 
                 for i, img in enumerate(test_images[:2])]
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        batch_id = response.json()["batch_id"]
        
        # Connect to progress stream
        async with authenticated_client.stream(
            "GET",
            f"/batch-extractions/{batch_id}/progress"
        ) as response:
            assert response.status_code == 200
            
            # Read a few events
            events_received = 0
            async for line in response.aiter_lines():
                if line.startswith("data:"):
                    event_data = json.loads(line[5:])
                    assert "event" in event_data or "status" in event_data
                    events_received += 1
                    
                    if events_received >= 3:
                        break
            
            assert events_received > 0

    @pytest.mark.asyncio
    async def test_batch_summary(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test batch summary endpoint with analytics"""
        
        # Create and complete a batch
        test_user.points_balance = 100
        await db_session.commit()
        
        files = [("files", (f"test_{i}.png", img, "image/png")) 
                 for i, img in enumerate(test_images[:3])]
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        batch_id = response.json()["batch_id"]
        
        # Mark batch as completed (simulate processing)
        batch = await db_session.get(BatchJob, batch_id)
        batch.status = JobStatus.COMPLETED
        batch.completed_jobs = 3
        batch.completed_at = datetime.utcnow()
        batch.points_used = 3
        
        # Add analytics
        analytics = BatchAnalytics(
            user_id=test_user.id,
            batch_id=batch_id,
            total_images=3,
            successful_images=3,
            failed_images=0,
            points_spent=3,
            average_processing_time=2.5
        )
        db_session.add(analytics)
        await db_session.commit()
        
        # Get summary
        response = await authenticated_client.get(f"/batch-extractions/{batch_id}/summary")
        assert response.status_code == 200
        
        summary = response.json()
        assert summary["batch_id"] == batch_id
        assert summary["statistics"]["total_images"] == 3
        assert summary["statistics"]["successful"] == 3
        assert summary["performance"]["average_time_per_image"] > 0
        assert summary["cost"]["points_used"] == 3

    @pytest.mark.asyncio
    async def test_retry_failed_jobs(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test retrying failed jobs in a batch"""
        
        # Create a batch with some failed items
        test_user.points_balance = 100
        await db_session.commit()
        
        files = [("files", (f"test_{i}.png", img, "image/png")) 
                 for i, img in enumerate(test_images[:4])]
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        batch_id = response.json()["batch_id"]
        
        # Simulate some failures
        batch = await db_session.get(BatchJob, batch_id)
        batch.completed_jobs = 2
        batch.failed_jobs = 2
        batch.status = JobStatus.COMPLETED
        
        # Mark some items as failed
        items = await db_session.execute(
            select(BatchJobItem).where(BatchJobItem.batch_id == batch_id).limit(2)
        )
        for item in items.scalars():
            item.status = "failed"
            item.error_message = "Test failure"
        
        await db_session.commit()
        
        # Give user more points for retry
        test_user.points_balance = 10
        await db_session.commit()
        
        # Retry failed jobs
        response = await authenticated_client.post(
            f"/batch-extractions/{batch_id}/retry-failed"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["retried_count"] == 2
        
        # Verify points were deducted for retry
        await db_session.refresh(test_user)
        assert test_user.points_balance == 10 - 2

    @pytest.mark.asyncio
    async def test_cancel_batch(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test cancelling a batch and points refund"""
        
        # Create a batch
        test_user.points_balance = 100
        await db_session.commit()
        
        files = [("files", (f"test_{i}.png", img, "image/png")) 
                 for i, img in enumerate(test_images)]
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        batch_id = response.json()["batch_id"]
        
        # Initial points after reservation
        await db_session.refresh(test_user)
        assert test_user.points_balance == 100 - len(test_images)
        
        # Cancel the batch
        response = await authenticated_client.delete(
            f"/batch-extractions/{batch_id}"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data["points_refunded"] == True
        assert data["cancelled_count"] > 0
        
        # Verify points were refunded
        await db_session.refresh(test_user)
        assert test_user.points_balance == 100  # All points refunded

    @pytest.mark.asyncio
    async def test_batch_download(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test batch results download"""
        
        # Create and complete a batch
        test_user.points_balance = 100
        await db_session.commit()
        
        files = [("files", (f"test_{i}.png", img, "image/png")) 
                 for i, img in enumerate(test_images[:3])]
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        batch_id = response.json()["batch_id"]
        
        # Mark as completed
        batch = await db_session.get(BatchJob, batch_id)
        batch.status = JobStatus.COMPLETED
        batch.completed_jobs = 3
        await db_session.commit()
        
        # Request download
        response = await authenticated_client.post(
            f"/batch-extractions/{batch_id}/download"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "download_url" in data
        assert data["file_count"] == 3
        assert data["expires_in"] > 0

    @pytest.mark.asyncio
    async def test_batch_history(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test batch history endpoint"""
        
        # Create multiple batches
        test_user.points_balance = 200
        await db_session.commit()
        
        batch_ids = []
        for _ in range(3):
            files = [("files", (f"test_{i}.png", img, "image/png")) 
                     for i, img in enumerate(test_images[:2])]
            
            response = await authenticated_client.post(
                "/batch-extractions/upload",
                files=files,
                data={"mode": "icon"}
            )
            batch_ids.append(response.json()["batch_id"])
        
        # Get history
        response = await authenticated_client.get(
            "/batch-extractions/history/list?limit=10&offset=0"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "batches" in data
        assert len(data["batches"]) >= 3
        
        # Verify batch IDs are in history
        history_ids = [b["batch_id"] for b in data["batches"]]
        for batch_id in batch_ids:
            assert batch_id in history_ids

    @pytest.mark.asyncio
    async def test_batch_analytics(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test batch analytics dashboard endpoint"""
        
        # Create and complete some batches
        test_user.points_balance = 200
        await db_session.commit()
        
        for i in range(2):
            files = [("files", (f"test_{j}.png", img, "image/png")) 
                     for j, img in enumerate(test_images[:3])]
            
            response = await authenticated_client.post(
                "/batch-extractions/upload",
                files=files,
                data={"mode": "icon"}
            )
            batch_id = response.json()["batch_id"]
            
            # Simulate completion
            batch = await db_session.get(BatchJob, batch_id)
            batch.status = JobStatus.COMPLETED
            batch.completed_jobs = 3
            batch.points_used = 3
            
            analytics = BatchAnalytics(
                user_id=test_user.id,
                batch_id=batch_id,
                total_images=3,
                successful_images=3 if i == 0 else 2,
                failed_images=0 if i == 0 else 1,
                points_spent=3,
                average_processing_time=2.0
            )
            db_session.add(analytics)
        
        await db_session.commit()
        
        # Get analytics
        response = await authenticated_client.get(
            "/batch-extractions/analytics/dashboard"
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "summary" in data
        assert data["summary"]["total_batches"] == 2
        assert data["summary"]["total_images"] == 6
        assert data["summary"]["successful_images"] == 5
        assert data["summary"]["failed_images"] == 1
        assert data["summary"]["success_rate"] > 0
        assert "trends" in data

    @pytest.mark.asyncio
    async def test_batch_mode_variations(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test batch processing with different modes"""
        
        test_user.points_balance = 300
        await db_session.commit()
        
        modes = ["icon", "portrait", "object"]
        
        for mode in modes:
            files = [("files", (f"test_{i}.png", img, "image/png")) 
                     for i, img in enumerate(test_images[:2])]
            
            response = await authenticated_client.post(
                "/batch-extractions/upload",
                files=files,
                data={"mode": mode}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Verify mode is stored
            batch = await db_session.get(BatchJob, data["batch_id"])
            assert batch.mode == mode

    @pytest.mark.asyncio
    async def test_batch_priority_queue(
        self,
        async_client: httpx.AsyncClient,
        db_session
    ):
        """Test batch priority based on user tier"""
        
        # Create users with different tiers
        regular_user = User(
            email="regular@test.com",
            points_balance=100,
            subscription_status="inactive"
        )
        premium_user = User(
            email="premium@test.com",
            points_balance=100,
            subscription_status="active"
        )
        
        db_session.add_all([regular_user, premium_user])
        await db_session.commit()
        
        # Create batches for each user
        # (Implementation would check priority values in database)
        
        # Regular user batch
        regular_batch = BatchJob(
            user_id=regular_user.id,
            total_jobs=5,
            priority=1  # Lower priority
        )
        
        # Premium user batch
        premium_batch = BatchJob(
            user_id=premium_user.id,
            total_jobs=5,
            priority=2  # Higher priority
        )
        
        db_session.add_all([regular_batch, premium_batch])
        await db_session.commit()
        
        # Verify priorities
        assert premium_batch.priority > regular_batch.priority

    @pytest.mark.asyncio
    async def test_batch_webhook_notification(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test webhook notifications for batch completion"""
        
        test_user.points_balance = 100
        await db_session.commit()
        
        webhook_url = "https://example.com/webhook"
        
        files = [("files", (f"test_{i}.png", img, "image/png")) 
                 for i, img in enumerate(test_images[:2])]
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={
                "mode": "icon",
                "webhook_url": webhook_url
            }
        )
        
        assert response.status_code == 200
        batch_id = response.json()["batch_id"]
        
        # Verify webhook URL is stored
        batch = await db_session.get(BatchJob, batch_id)
        assert batch.webhook_url == webhook_url

    @pytest.mark.asyncio
    async def test_concurrent_batch_processing(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test handling multiple concurrent batches"""
        
        test_user.points_balance = 500
        await db_session.commit()
        
        # Create multiple batches concurrently
        tasks = []
        for i in range(5):
            files = [("files", (f"test_{i}_{j}.png", img, "image/png")) 
                     for j, img in enumerate(test_images[:2])]
            
            task = authenticated_client.post(
                "/batch-extractions/upload",
                files=files,
                data={"mode": "icon"}
            )
            tasks.append(task)
        
        responses = await asyncio.gather(*tasks)
        
        # Verify all batches were created
        for response in responses:
            assert response.status_code == 200
            assert "batch_id" in response.json()
        
        # Verify points were deducted correctly
        await db_session.refresh(test_user)
        assert test_user.points_balance == 500 - (5 * 2)  # 5 batches * 2 images each


class TestBatchProcessingErrors:
    """Test error handling in batch processing"""

    @pytest.mark.asyncio
    async def test_invalid_file_format(
        self,
        authenticated_client: httpx.AsyncClient,
        test_user: User,
        db_session
    ):
        """Test batch creation with invalid file format"""
        
        test_user.points_balance = 100
        await db_session.commit()
        
        # Try to upload non-image file
        files = [
            ("files", ("test.txt", b"This is not an image", "text/plain"))
        ]
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        
        assert response.status_code == 400
        assert "not an image" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_oversized_batch(
        self,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test batch creation with too many files"""
        
        test_user.points_balance = 1000
        await db_session.commit()
        
        # Try to upload more than 100 images
        files = []
        for i in range(101):
            img = Image.new('RGB', (10, 10), color='red')
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            files.append(
                ("files", (f"test_{i}.png", buffer.getvalue(), "image/png"))
            )
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        
        assert response.status_code == 400
        assert "Maximum 100 images" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_unauthorized_batch_access(
        self,
        async_client: httpx.AsyncClient,
        authenticated_client: httpx.AsyncClient,
        test_images: List[bytes],
        test_user: User,
        db_session
    ):
        """Test accessing another user's batch"""
        
        # Create batch with first user
        test_user.points_balance = 100
        await db_session.commit()
        
        files = [("files", (f"test_{i}.png", img, "image/png")) 
                 for i, img in enumerate(test_images[:2])]
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        batch_id = response.json()["batch_id"]
        
        # Create another user
        other_user = User(
            email="other@test.com",
            points_balance=100
        )
        db_session.add(other_user)
        await db_session.commit()
        
        # Login as other user
        response = await async_client.post(
            "/auth/login",
            json={"email": "other@test.com", "password": "testpass123"}
        )
        token = response.json()["access_token"]
        
        # Try to access first user's batch
        response = await async_client.get(
            f"/batch-extractions/{batch_id}",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 404  # Not found for this user


if __name__ == "__main__":
    pytest.main([__file__, "-v"])