"""
Integration tests for the API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient
from unittest.mock import patch, MagicMock

from app.main import app


@pytest.mark.integration
class TestHealthEndpoint:
    """Test health check endpoint"""
    
    def test_health_check(self, client: TestClient):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "timestamp" in data
    
    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "docs" in data


@pytest.mark.integration
class TestExtractionEndpoints:
    """Test extraction endpoints"""
    
    @pytest.mark.asyncio
    async def test_create_extraction_without_auth(self, async_client: AsyncClient):
        """Test creating extraction without authentication"""
        response = await async_client.post(
            "/api/v1/extractions/",
            json={
                "image_url": "https://example.com/test.png",
                "export_formats": ["png"]
            }
        )
        assert response.status_code == 401
    
    @pytest.mark.asyncio
    async def test_create_extraction_with_auth(self, async_client: AsyncClient, auth_headers):
        """Test creating extraction with authentication"""
        with patch('app.services.extraction.ExtractionService.create_job') as mock_create:
            with patch('app.services.extraction.ExtractionService.queue_job') as mock_queue:
                # Mock the job creation
                mock_job = MagicMock()
                mock_job.id = "test-job-id"
                mock_job.status = "pending"
                mock_job.created_at = "2023-01-01T00:00:00"
                mock_job.updated_at = "2023-01-01T00:00:00"
                mock_create.return_value = mock_job
                
                response = await async_client.post(
                    "/api/v1/extractions/",
                    headers=auth_headers,
                    json={
                        "image_url": "https://example.com/test.png",
                        "export_formats": ["png"]
                    }
                )
                
                assert response.status_code == 200
                data = response.json()
                assert "job_id" in data
                assert data["status"] == "pending"
    
    @pytest.mark.asyncio
    async def test_get_job_status_not_found(self, async_client: AsyncClient, auth_headers):
        """Test getting status of non-existent job"""
        response = await async_client.get(
            "/api/v1/extractions/nonexistent-job-id",
            headers=auth_headers
        )
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_upload_extraction_invalid_file(self, async_client: AsyncClient, auth_headers):
        """Test upload extraction with invalid file type"""
        files = {"file": ("test.txt", b"not an image", "text/plain")}
        
        response = await async_client.post(
            "/api/v1/extractions/upload",
            headers=auth_headers,
            files=files
        )
        assert response.status_code == 400
        assert "must be an image" in response.json()["detail"]


@pytest.mark.integration
class TestAuthenticationFlow:
    """Test authentication flow"""
    
    def test_invalid_api_key_format(self, client: TestClient):
        """Test invalid API key format"""
        headers = {"Authorization": "Bearer invalid-key"}
        
        response = client.get("/api/v1/extractions/test-job", headers=headers)
        assert response.status_code == 401
        assert "Invalid API key format" in response.json()["detail"]
    
    def test_missing_authorization_header(self, client: TestClient):
        """Test missing authorization header"""
        response = client.get("/api/v1/extractions/test-job")
        assert response.status_code == 401


@pytest.mark.integration
class TestRateLimiting:
    """Test rate limiting (if enabled)"""
    
    @pytest.mark.skip(reason="Rate limiting disabled in test config")
    def test_rate_limit_exceeded(self, client: TestClient, auth_headers):
        """Test rate limit exceeded"""
        # This test would be relevant if rate limiting was enabled
        # Make many requests rapidly
        responses = []
        for _ in range(150):  # Exceed default limit of 100
            response = client.get("/api/v1/extractions/test-job", headers=auth_headers)
            responses.append(response)
        
        # Should get rate limited
        assert any(r.status_code == 429 for r in responses[-10:])


@pytest.mark.integration
class TestErrorHandling:
    """Test error handling"""
    
    def test_404_endpoint(self, client: TestClient):
        """Test 404 for non-existent endpoint"""
        response = client.get("/nonexistent-endpoint")
        assert response.status_code == 404
    
    def test_invalid_json(self, client: TestClient, auth_headers):
        """Test invalid JSON in request body"""
        response = client.post(
            "/api/v1/extractions/",
            headers={**auth_headers, "Content-Type": "application/json"},
            data="invalid json"
        )
        assert response.status_code == 422  # Unprocessable Entity


@pytest.mark.integration
class TestCORS:
    """Test CORS headers"""
    
    def test_cors_headers_present(self, client: TestClient):
        """Test that CORS headers are present"""
        response = client.options("/api/v1/extractions/", headers={
            "Origin": "https://example.com",
            "Access-Control-Request-Method": "POST"
        })
        
        assert response.status_code == 200
        assert "Access-Control-Allow-Origin" in response.headers