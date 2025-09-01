"""
Performance Tests for Batch Processing System
Tests system performance under various load conditions
"""

import asyncio
import time
from typing import List, Dict, Any
import pytest
import httpx
from concurrent.futures import ThreadPoolExecutor
import statistics
from PIL import Image
import io
import random

from app.models.database import User
from app.core.pricing_config import PricingConfig


class TestBatchPerformance:
    """Performance tests for batch processing system"""

    @pytest.fixture
    def generate_test_image(self) -> bytes:
        """Generate a single test image"""
        size = random.choice([(100, 100), (200, 200), (500, 500)])
        img = Image.new('RGB', size, color=(
            random.randint(0, 255),
            random.randint(0, 255),
            random.randint(0, 255)
        ))
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        return buffer.getvalue()

    @pytest.mark.asyncio
    async def test_batch_creation_throughput(
        self,
        authenticated_client: httpx.AsyncClient,
        generate_test_image: bytes,
        test_user: User,
        db_session
    ):
        """Test batch creation throughput"""
        
        # Give user enough points
        test_user.points_balance = 10000
        await db_session.commit()
        
        batch_sizes = [10, 25, 50, 100]
        results = {}
        
        for batch_size in batch_sizes:
            # Generate images
            files = []
            for i in range(batch_size):
                files.append(
                    ("files", (f"test_{i}.png", generate_test_image, "image/png"))
                )
            
            # Measure creation time
            start_time = time.time()
            
            response = await authenticated_client.post(
                "/batch-extractions/upload",
                files=files,
                data={"mode": "icon"}
            )
            
            end_time = time.time()
            duration = end_time - start_time
            
            assert response.status_code == 200
            
            results[batch_size] = {
                "duration": duration,
                "images_per_second": batch_size / duration,
                "batch_id": response.json()["batch_id"]
            }
            
            print(f"Batch size {batch_size}: {duration:.2f}s ({batch_size/duration:.1f} imgs/sec)")
        
        # Performance assertions
        assert results[10]["images_per_second"] > 5  # At least 5 imgs/sec for small batches
        assert results[100]["duration"] < 10  # Large batch should complete in < 10 seconds
        
        return results

    @pytest.mark.asyncio
    async def test_concurrent_batch_creation(
        self,
        async_client: httpx.AsyncClient,
        generate_test_image: bytes,
        db_session
    ):
        """Test system handling multiple concurrent batch creations"""
        
        # Create multiple users
        users = []
        for i in range(10):
            user = User(
                email=f"perf_user_{i}@test.com",
                points_balance=1000
            )
            users.append(user)
        
        db_session.add_all(users)
        await db_session.commit()
        
        # Create authenticated clients for each user
        clients = []
        for user in users:
            response = await async_client.post(
                "/auth/login",
                json={"email": user.email, "password": "testpass123"}
            )
            token = response.json()["access_token"]
            
            client = httpx.AsyncClient(
                base_url=str(async_client.base_url),
                headers={"Authorization": f"Bearer {token}"}
            )
            clients.append(client)
        
        # Submit batches concurrently
        async def submit_batch(client: httpx.AsyncClient, user_id: int):
            files = []
            for i in range(5):  # 5 images per batch
                files.append(
                    ("files", (f"test_{user_id}_{i}.png", generate_test_image, "image/png"))
                )
            
            start = time.time()
            response = await client.post(
                "/batch-extractions/upload",
                files=files,
                data={"mode": "icon"}
            )
            duration = time.time() - start
            
            return {
                "status": response.status_code,
                "duration": duration,
                "batch_id": response.json().get("batch_id") if response.status_code == 200 else None
            }
        
        # Run concurrent submissions
        start_time = time.time()
        tasks = [submit_batch(client, i) for i, client in enumerate(clients)]
        results = await asyncio.gather(*tasks)
        total_duration = time.time() - start_time
        
        # Close clients
        for client in clients:
            await client.aclose()
        
        # Analyze results
        successful = [r for r in results if r["status"] == 200]
        durations = [r["duration"] for r in successful]
        
        print(f"\nConcurrent batch creation results:")
        print(f"Total batches: {len(results)}")
        print(f"Successful: {len(successful)}")
        print(f"Total time: {total_duration:.2f}s")
        print(f"Avg duration: {statistics.mean(durations):.2f}s")
        print(f"Max duration: {max(durations):.2f}s")
        print(f"Min duration: {min(durations):.2f}s")
        
        # Performance assertions
        assert len(successful) >= 8  # At least 80% success rate
        assert total_duration < 30  # Should handle 10 concurrent batches in < 30s
        assert statistics.mean(durations) < 10  # Average batch creation < 10s

    @pytest.mark.asyncio
    async def test_batch_status_query_performance(
        self,
        authenticated_client: httpx.AsyncClient,
        generate_test_image: bytes,
        test_user: User,
        db_session
    ):
        """Test performance of batch status queries"""
        
        # Create a large batch
        test_user.points_balance = 1000
        await db_session.commit()
        
        files = []
        for i in range(50):
            files.append(
                ("files", (f"test_{i}.png", generate_test_image, "image/png"))
            )
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        batch_id = response.json()["batch_id"]
        
        # Measure status query performance
        query_times = []
        
        for _ in range(100):  # 100 status queries
            start = time.time()
            response = await authenticated_client.get(f"/batch-extractions/{batch_id}")
            duration = time.time() - start
            
            assert response.status_code == 200
            query_times.append(duration)
        
        avg_query_time = statistics.mean(query_times)
        p95_query_time = statistics.quantiles(query_times, n=20)[18]  # 95th percentile
        
        print(f"\nStatus query performance:")
        print(f"Average: {avg_query_time*1000:.2f}ms")
        print(f"P95: {p95_query_time*1000:.2f}ms")
        print(f"Max: {max(query_times)*1000:.2f}ms")
        
        # Performance assertions
        assert avg_query_time < 0.1  # Average query < 100ms
        assert p95_query_time < 0.2  # 95% of queries < 200ms

    @pytest.mark.asyncio
    async def test_batch_processing_queue_throughput(
        self,
        authenticated_client: httpx.AsyncClient,
        generate_test_image: bytes,
        test_user: User,
        db_session
    ):
        """Test processing queue throughput with multiple batches"""
        
        test_user.points_balance = 5000
        await db_session.commit()
        
        # Submit multiple batches to queue
        batch_ids = []
        total_images = 0
        
        for i in range(5):  # 5 batches
            batch_size = random.randint(10, 30)
            total_images += batch_size
            
            files = []
            for j in range(batch_size):
                files.append(
                    ("files", (f"test_{i}_{j}.png", generate_test_image, "image/png"))
                )
            
            response = await authenticated_client.post(
                "/batch-extractions/upload",
                files=files,
                data={"mode": random.choice(["icon", "portrait", "object"])}
            )
            
            assert response.status_code == 200
            batch_ids.append(response.json()["batch_id"])
        
        print(f"\nSubmitted {len(batch_ids)} batches with {total_images} total images")
        
        # Monitor processing progress
        start_time = time.time()
        completed_images = 0
        check_interval = 2  # Check every 2 seconds
        max_wait_time = 120  # Maximum 2 minutes
        
        while time.time() - start_time < max_wait_time:
            current_completed = 0
            all_done = True
            
            for batch_id in batch_ids:
                response = await authenticated_client.get(f"/batch-extractions/{batch_id}")
                status = response.json()
                current_completed += status["completed_jobs"]
                
                if status["status"] not in ["completed", "failed"]:
                    all_done = False
            
            if current_completed > completed_images:
                elapsed = time.time() - start_time
                rate = current_completed / elapsed
                print(f"Progress: {current_completed}/{total_images} images "
                      f"({rate:.1f} imgs/sec)")
                completed_images = current_completed
            
            if all_done:
                break
            
            await asyncio.sleep(check_interval)
        
        total_time = time.time() - start_time
        throughput = completed_images / total_time
        
        print(f"\nProcessing completed:")
        print(f"Total images processed: {completed_images}/{total_images}")
        print(f"Total time: {total_time:.2f}s")
        print(f"Throughput: {throughput:.2f} images/second")
        
        # Performance assertions
        assert completed_images > 0  # At least some images processed
        assert throughput > 0.5  # At least 0.5 images per second

    @pytest.mark.asyncio
    async def test_batch_memory_usage(
        self,
        authenticated_client: httpx.AsyncClient,
        test_user: User,
        db_session
    ):
        """Test memory usage with large image batches"""
        
        test_user.points_balance = 1000
        await db_session.commit()
        
        # Create large images to test memory handling
        large_images = []
        for i in range(10):
            # Create 1MB+ images
            img = Image.new('RGB', (1000, 1000), color='white')
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            large_images.append(buffer.getvalue())
        
        print(f"Image sizes: {[len(img)/1024/1024 for img in large_images][:3]} MB...")
        
        # Submit batch with large images
        files = []
        for i, img_data in enumerate(large_images):
            files.append(
                ("files", (f"large_{i}.png", img_data, "image/png"))
            )
        
        start_time = time.time()
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"},
            timeout=30.0  # Longer timeout for large files
        )
        upload_time = time.time() - start_time
        
        assert response.status_code == 200
        
        print(f"Large batch upload time: {upload_time:.2f}s")
        
        # Performance assertion
        assert upload_time < 20  # Should handle large files in reasonable time

    @pytest.mark.asyncio
    async def test_batch_analytics_query_performance(
        self,
        authenticated_client: httpx.AsyncClient,
        generate_test_image: bytes,
        test_user: User,
        db_session
    ):
        """Test performance of analytics queries"""
        
        # Create multiple batches to generate analytics data
        test_user.points_balance = 2000
        await db_session.commit()
        
        for _ in range(10):
            files = []
            for i in range(10):
                files.append(
                    ("files", (f"test_{i}.png", generate_test_image, "image/png"))
                )
            
            await authenticated_client.post(
                "/batch-extractions/upload",
                files=files,
                data={"mode": "icon"}
            )
        
        # Test analytics query performance
        query_times = []
        
        for _ in range(50):
            start = time.time()
            response = await authenticated_client.get(
                "/batch-extractions/analytics/dashboard"
            )
            duration = time.time() - start
            
            assert response.status_code == 200
            query_times.append(duration)
        
        avg_time = statistics.mean(query_times)
        p95_time = statistics.quantiles(query_times, n=20)[18]
        
        print(f"\nAnalytics query performance:")
        print(f"Average: {avg_time*1000:.2f}ms")
        print(f"P95: {p95_time*1000:.2f}ms")
        
        # Performance assertions
        assert avg_time < 0.2  # Average < 200ms
        assert p95_time < 0.5  # 95% < 500ms

    @pytest.mark.asyncio
    async def test_batch_retry_performance(
        self,
        authenticated_client: httpx.AsyncClient,
        generate_test_image: bytes,
        test_user: User,
        db_session
    ):
        """Test performance of batch retry operations"""
        
        test_user.points_balance = 1000
        await db_session.commit()
        
        # Create a batch
        files = []
        for i in range(20):
            files.append(
                ("files", (f"test_{i}.png", generate_test_image, "image/png"))
            )
        
        response = await authenticated_client.post(
            "/batch-extractions/upload",
            files=files,
            data={"mode": "icon"}
        )
        batch_id = response.json()["batch_id"]
        
        # Simulate some failures (would be done by worker in real scenario)
        from app.models.database import BatchJob, BatchJobItem
        batch = await db_session.get(BatchJob, batch_id)
        batch.failed_jobs = 10
        batch.completed_jobs = 10
        await db_session.commit()
        
        # Measure retry performance
        start = time.time()
        response = await authenticated_client.post(
            f"/batch-extractions/{batch_id}/retry-failed"
        )
        retry_time = time.time() - start
        
        assert response.status_code == 200
        
        print(f"Retry operation time: {retry_time:.2f}s")
        
        # Performance assertion
        assert retry_time < 2  # Retry should be fast < 2s


class TestBatchScalability:
    """Test batch processing scalability"""

    @pytest.mark.asyncio
    async def test_user_scalability(
        self,
        async_client: httpx.AsyncClient,
        db_session
    ):
        """Test system with increasing number of users"""
        
        user_counts = [10, 50, 100]
        results = {}
        
        for user_count in user_counts:
            # Create users
            users = []
            for i in range(user_count):
                user = User(
                    email=f"scale_user_{i}@test.com",
                    points_balance=100
                )
                users.append(user)
            
            db_session.add_all(users)
            await db_session.commit()
            
            # Simulate activity from all users
            start = time.time()
            
            async def user_activity(user: User):
                # Login
                response = await async_client.post(
                    "/auth/login",
                    json={"email": user.email, "password": "testpass123"}
                )
                token = response.json()["access_token"]
                
                # Create a small batch
                img = Image.new('RGB', (100, 100), color='red')
                buffer = io.BytesIO()
                img.save(buffer, format='PNG')
                
                files = [
                    ("files", ("test.png", buffer.getvalue(), "image/png"))
                ]
                
                response = await async_client.post(
                    "/batch-extractions/upload",
                    files=files,
                    data={"mode": "icon"},
                    headers={"Authorization": f"Bearer {token}"}
                )
                
                return response.status_code == 200
            
            tasks = [user_activity(user) for user in users]
            successes = await asyncio.gather(*tasks)
            
            duration = time.time() - start
            success_rate = sum(successes) / len(successes)
            
            results[user_count] = {
                "duration": duration,
                "success_rate": success_rate,
                "users_per_second": user_count / duration
            }
            
            print(f"{user_count} users: {duration:.2f}s "
                  f"({success_rate*100:.1f}% success)")
        
        # Scalability assertions
        assert results[10]["success_rate"] > 0.9  # 90% success for 10 users
        assert results[50]["duration"] < 60  # 50 users handled in < 1 minute
        
        return results


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])