"""
Tests for storage service
"""
import pytest
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock
from fastapi import UploadFile
import io

from app.services.storage import StorageService, LocalStorageService, get_storage_service
from app.core.exceptions import StorageError


@pytest.fixture
def mock_upload_file():
    """Create mock UploadFile"""
    content = b"test file content"
    file = UploadFile(
        filename="test.png",
        file=io.BytesIO(content),
        content_type="image/png"
    )
    return file


class TestLocalStorageService:
    """Test local storage service"""
    
    @pytest.fixture
    def local_storage(self, temp_dir):
        """Create local storage service with temp directory"""
        with patch('app.services.storage.settings') as mock_settings:
            mock_settings.local_storage_path = str(temp_dir)
            service = LocalStorageService()
            service.base_path = temp_dir
            return service
    
    @pytest.mark.asyncio
    async def test_upload_file_content(self, local_storage, temp_dir):
        """Test uploading file content"""
        content = b"test content"
        key = "test/file.txt"
        
        await local_storage.upload_file_content(content, key)
        
        file_path = temp_dir / key
        assert file_path.exists()
        assert file_path.read_bytes() == content
    
    @pytest.mark.asyncio
    async def test_download_file(self, local_storage, temp_dir):
        """Test downloading file"""
        content = b"test download content"
        key = "test/download.txt"
        
        # First upload the file
        await local_storage.upload_file_content(content, key)
        
        # Then download it
        downloaded = await local_storage.download_file(key)
        assert downloaded == content
    
    @pytest.mark.asyncio
    async def test_download_nonexistent_file(self, local_storage):
        """Test downloading non-existent file"""
        with pytest.raises(StorageError, match="File not found"):
            await local_storage.download_file("nonexistent/file.txt")
    
    @pytest.mark.asyncio
    async def test_delete_file(self, local_storage, temp_dir):
        """Test deleting file"""
        content = b"test delete content"
        key = "test/delete.txt"
        
        # Upload file first
        await local_storage.upload_file_content(content, key)
        file_path = temp_dir / key
        assert file_path.exists()
        
        # Delete file
        await local_storage.delete_file(key)
        assert not file_path.exists()
    
    @pytest.mark.asyncio
    async def test_file_exists(self, local_storage):
        """Test checking file existence"""
        content = b"test exists content"
        key = "test/exists.txt"
        
        # File should not exist initially
        assert not await local_storage.file_exists(key)
        
        # Upload file
        await local_storage.upload_file_content(content, key)
        
        # File should exist now
        assert await local_storage.file_exists(key)
    
    @pytest.mark.asyncio
    async def test_upload_file(self, local_storage, mock_upload_file):
        """Test uploading FastAPI UploadFile"""
        key = await local_storage.upload_file(mock_upload_file, prefix="uploads")
        
        assert key.startswith("uploads/")
        assert key.endswith("_test.png")
        assert await local_storage.file_exists(key)


class TestS3StorageService:
    """Test S3 storage service (mocked)"""
    
    @pytest.fixture
    def s3_storage(self):
        """Create S3 storage service with mocked S3 client"""
        return StorageService()
    
    @pytest.mark.asyncio
    async def test_upload_file_content_success(self, s3_storage):
        """Test successful file upload to S3"""
        with patch.object(s3_storage, '_get_s3_client') as mock_get_client:
            mock_s3 = AsyncMock()
            mock_get_client.return_value.__aenter__.return_value = mock_s3
            
            content = b"test s3 content"
            key = "test/s3file.txt"
            
            await s3_storage.upload_file_content(content, key)
            
            mock_s3.put_object.assert_called_once()
            args, kwargs = mock_s3.put_object.call_args
            assert kwargs['Key'] == key
            assert kwargs['Body'] == content
    
    @pytest.mark.asyncio
    async def test_upload_file_content_client_error(self, s3_storage):
        """Test S3 client error during upload"""
        from botocore.exceptions import ClientError
        
        with patch.object(s3_storage, '_get_s3_client') as mock_get_client:
            mock_s3 = AsyncMock()
            mock_s3.put_object.side_effect = ClientError(
                {'Error': {'Code': 'AccessDenied'}}, 'PutObject'
            )
            mock_get_client.return_value.__aenter__.return_value = mock_s3
            
            with pytest.raises(StorageError, match="Storage upload failed"):
                await s3_storage.upload_file_content(b"content", "test/key")
    
    @pytest.mark.asyncio
    async def test_download_file_success(self, s3_storage):
        """Test successful file download from S3"""
        with patch.object(s3_storage, '_get_s3_client') as mock_get_client:
            mock_s3 = AsyncMock()
            mock_response = {
                'Body': AsyncMock()
            }
            mock_response['Body'].read.return_value = b"downloaded content"
            mock_s3.get_object.return_value = mock_response
            mock_get_client.return_value.__aenter__.return_value = mock_s3
            
            result = await s3_storage.download_file("test/key")
            
            assert result == b"downloaded content"
            mock_s3.get_object.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_download_file_not_found(self, s3_storage):
        """Test downloading non-existent file from S3"""
        from botocore.exceptions import ClientError
        
        with patch.object(s3_storage, '_get_s3_client') as mock_get_client:
            mock_s3 = AsyncMock()
            mock_s3.get_object.side_effect = ClientError(
                {'Error': {'Code': 'NoSuchKey'}}, 'GetObject'
            )
            mock_get_client.return_value.__aenter__.return_value = mock_s3
            
            with pytest.raises(StorageError, match="File not found"):
                await s3_storage.download_file("nonexistent/key")
    
    @pytest.mark.asyncio
    async def test_generate_presigned_url(self, s3_storage):
        """Test generating presigned URL"""
        with patch.object(s3_storage, '_get_s3_client') as mock_get_client:
            mock_s3 = AsyncMock()
            mock_s3.generate_presigned_url.return_value = "https://presigned.url/test"
            mock_get_client.return_value.__aenter__.return_value = mock_s3
            
            url = await s3_storage.generate_presigned_url("test/key")
            
            assert url == "https://presigned.url/test"
            mock_s3.generate_presigned_url.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_file_exists_true(self, s3_storage):
        """Test file exists check returning True"""
        with patch.object(s3_storage, '_get_s3_client') as mock_get_client:
            mock_s3 = AsyncMock()
            mock_s3.head_object.return_value = {}  # Success response
            mock_get_client.return_value.__aenter__.return_value = mock_s3
            
            result = await s3_storage.file_exists("existing/key")
            
            assert result is True
    
    @pytest.mark.asyncio
    async def test_file_exists_false(self, s3_storage):
        """Test file exists check returning False"""
        from botocore.exceptions import ClientError
        
        with patch.object(s3_storage, '_get_s3_client') as mock_get_client:
            mock_s3 = AsyncMock()
            mock_s3.head_object.side_effect = ClientError(
                {'Error': {'Code': '404'}}, 'HeadObject'
            )
            mock_get_client.return_value.__aenter__.return_value = mock_s3
            
            result = await s3_storage.file_exists("nonexistent/key")
            
            assert result is False


class TestStorageServiceFactory:
    """Test storage service factory function"""
    
    def test_get_local_storage_service(self):
        """Test getting local storage service"""
        with patch('app.services.storage.settings') as mock_settings:
            mock_settings.storage_backend = "local"
            
            service = get_storage_service()
            
            assert isinstance(service, LocalStorageService)
    
    def test_get_s3_storage_service(self):
        """Test getting S3 storage service"""
        with patch('app.services.storage.settings') as mock_settings:
            mock_settings.storage_backend = "s3"
            
            service = get_storage_service()
            
            assert isinstance(service, StorageService)
            assert not isinstance(service, LocalStorageService)