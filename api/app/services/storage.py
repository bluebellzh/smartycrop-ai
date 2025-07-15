"""
Storage service for S3-compatible backends (AWS S3, Cloudflare R2, etc.)
"""
import os
import tempfile
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from pathlib import Path
import aiofiles
import aioboto3
import structlog
from fastapi import UploadFile
from botocore.exceptions import ClientError, NoCredentialsError

from app.core.config import get_settings
from app.core.exceptions import StorageError

logger = structlog.get_logger()
settings = get_settings()


class StorageService:
    """Service for managing file storage operations"""
    
    def __init__(self):
        self.settings = settings
        self.bucket_name = settings.s3_bucket_name
        self.region = settings.s3_region
        
    async def _get_s3_client(self):
        """Get async S3 client"""
        session = aioboto3.Session()
        
        client_kwargs = {
            "region_name": self.region,
        }
        
        # Add endpoint URL for S3-compatible services (like Cloudflare R2)
        if self.settings.s3_endpoint_url:
            client_kwargs["endpoint_url"] = self.settings.s3_endpoint_url
        
        # Add credentials if provided
        if self.settings.s3_access_key_id and self.settings.s3_secret_access_key:
            client_kwargs.update({
                "aws_access_key_id": self.settings.s3_access_key_id,
                "aws_secret_access_key": self.settings.s3_secret_access_key,
            })
        
        return session.client("s3", **client_kwargs)
    
    async def upload_file(
        self, 
        file: UploadFile, 
        prefix: str = "",
        content_type: Optional[str] = None
    ) -> str:
        """
        Upload file to storage
        
        Args:
            file: FastAPI UploadFile object
            prefix: Path prefix for the file
            content_type: Override content type
            
        Returns:
            Storage key/path for the uploaded file
        """
        try:
            # Generate unique filename
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{file.filename}"
            
            if prefix:
                key = f"{prefix.rstrip('/')}/{filename}"
            else:
                key = filename
            
            # Use provided content type or detect from file
            content_type = content_type or file.content_type or "application/octet-stream"
            
            # Read file content
            await file.seek(0)
            content = await file.read()
            
            # Upload to S3
            await self.upload_file_content(content, key, content_type)
            
            logger.info(
                "File uploaded successfully",
                key=key,
                size=len(content),
                content_type=content_type
            )
            
            return key
            
        except Exception as e:
            logger.error(
                "Failed to upload file",
                filename=file.filename,
                error=str(e),
                exc_info=True
            )
            raise StorageError(f"Failed to upload file: {str(e)}")
    
    async def upload_data(
        self,
        data: bytes,
        key: str,
        content_type: str = "application/octet-stream",
        metadata: Optional[Dict[str, str]] = None
    ):
        """
        Upload data directly to storage (alias for upload_file_content)
        
        Args:
            data: Data content as bytes
            key: Storage key/path
            content_type: MIME type of the content
            metadata: Additional metadata to store with the file
        """
        return await self.upload_file_content(data, key, content_type, metadata)
    
    async def upload_file_content(
        self,
        content: bytes,
        key: str,
        content_type: str = "application/octet-stream",
        metadata: Optional[Dict[str, str]] = None
    ):
        """
        Upload file content directly to storage
        
        Args:
            content: File content as bytes
            key: Storage key/path
            content_type: MIME type of the content
            metadata: Additional metadata to store with the file
        """
        try:
            async with await self._get_s3_client() as s3:
                upload_args = {
                    "Bucket": self.bucket_name,
                    "Key": key,
                    "Body": content,
                    "ContentType": content_type,
                }
                
                if metadata:
                    upload_args["Metadata"] = metadata
                
                await s3.put_object(**upload_args)
                
                logger.debug(
                    "Content uploaded to storage",
                    key=key,
                    size=len(content),
                    content_type=content_type
                )
                
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            logger.error(
                "S3 client error during upload",
                key=key,
                error_code=error_code,
                error=str(e)
            )
            raise StorageError(f"Storage upload failed: {error_code}")
        except Exception as e:
            logger.error(
                "Failed to upload content",
                key=key,
                error=str(e)
            )
            raise StorageError(f"Failed to upload content: {str(e)}")
    
    async def download_file(self, key: str) -> bytes:
        """
        Download file content from storage
        
        Args:
            key: Storage key/path
            
        Returns:
            File content as bytes
        """
        try:
            async with await self._get_s3_client() as s3:
                response = await s3.get_object(Bucket=self.bucket_name, Key=key)
                content = await response["Body"].read()
                
                logger.debug(
                    "File downloaded from storage",
                    key=key,
                    size=len(content)
                )
                
                return content
                
        except ClientError as e:
            error_code = e.response["Error"]["Code"]
            if error_code == "NoSuchKey":
                raise StorageError(f"File not found: {key}")
            else:
                logger.error(
                    "S3 client error during download",
                    key=key,
                    error_code=error_code
                )
                raise StorageError(f"Storage download failed: {error_code}")
        except Exception as e:
            logger.error("Failed to download file", key=key, error=str(e))
            raise StorageError(f"Failed to download file: {str(e)}")
    
    async def delete_file(self, key: str):
        """
        Delete file from storage
        
        Args:
            key: Storage key/path
        """
        try:
            async with await self._get_s3_client() as s3:
                await s3.delete_object(Bucket=self.bucket_name, Key=key)
                
                logger.debug("File deleted from storage", key=key)
                
        except ClientError as e:
            # Ignore if file doesn't exist
            if e.response["Error"]["Code"] != "NoSuchKey":
                logger.error(
                    "Failed to delete file",
                    key=key,
                    error_code=e.response["Error"]["Code"]
                )
                raise StorageError(f"Failed to delete file: {key}")
        except Exception as e:
            logger.error("Failed to delete file", key=key, error=str(e))
            raise StorageError(f"Failed to delete file: {str(e)}")
    
    async def file_exists(self, key: str) -> bool:
        """
        Check if file exists in storage
        
        Args:
            key: Storage key/path
            
        Returns:
            True if file exists, False otherwise
        """
        try:
            async with await self._get_s3_client() as s3:
                await s3.head_object(Bucket=self.bucket_name, Key=key)
                return True
                
        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                return False
            else:
                logger.error(
                    "Error checking file existence",
                    key=key,
                    error_code=e.response["Error"]["Code"]
                )
                raise StorageError(f"Failed to check file existence: {key}")
        except Exception as e:
            logger.error("Failed to check file existence", key=key, error=str(e))
            raise StorageError(f"Failed to check file existence: {str(e)}")
    
    async def generate_presigned_url(
        self,
        key: str,
        expires_in: int = None,
        method: str = "get_object"
    ) -> str:
        """
        Generate presigned URL for file access
        
        Args:
            key: Storage key/path
            expires_in: URL expiration time in seconds
            method: S3 operation method
            
        Returns:
            Presigned URL string
        """
        expires_in = expires_in or self.settings.s3_presigned_url_expires
        
        try:
            async with await self._get_s3_client() as s3:
                url = await s3.generate_presigned_url(
                    method,
                    Params={"Bucket": self.bucket_name, "Key": key},
                    ExpiresIn=expires_in
                )
                
                logger.debug(
                    "Generated presigned URL",
                    key=key,
                    expires_in=expires_in
                )
                
                return url
                
        except Exception as e:
            logger.error(
                "Failed to generate presigned URL",
                key=key,
                error=str(e)
            )
            raise StorageError(f"Failed to generate presigned URL: {str(e)}")
    
    async def generate_upload_url(
        self,
        key: str,
        content_type: str = "image/png",
        expires_in: int = None
    ) -> Dict[str, Any]:
        """
        Generate presigned URL for direct upload
        
        Args:
            key: Storage key/path for upload
            content_type: Expected content type
            expires_in: URL expiration time in seconds
            
        Returns:
            Dict with upload URL and metadata
        """
        expires_in = expires_in or self.settings.s3_presigned_url_expires
        
        try:
            async with await self._get_s3_client() as s3:
                url = await s3.generate_presigned_url(
                    "put_object",
                    Params={
                        "Bucket": self.bucket_name,
                        "Key": key,
                        "ContentType": content_type,
                    },
                    ExpiresIn=expires_in
                )
                
                return {
                    "upload_url": url,
                    "key": key,
                    "expires_at": datetime.utcnow() + timedelta(seconds=expires_in),
                    "content_type": content_type,
                }
                
        except Exception as e:
            logger.error(
                "Failed to generate upload URL",
                key=key,
                error=str(e)
            )
            raise StorageError(f"Failed to generate upload URL: {str(e)}")
    
    async def list_files(
        self,
        prefix: str = "",
        max_keys: int = 1000
    ) -> List[Dict[str, Any]]:
        """
        List files in storage with optional prefix
        
        Args:
            prefix: Key prefix to filter by
            max_keys: Maximum number of files to return
            
        Returns:
            List of file information dictionaries
        """
        try:
            async with await self._get_s3_client() as s3:
                kwargs = {
                    "Bucket": self.bucket_name,
                    "MaxKeys": max_keys,
                }
                
                if prefix:
                    kwargs["Prefix"] = prefix
                
                response = await s3.list_objects_v2(**kwargs)
                
                files = []
                for obj in response.get("Contents", []):
                    files.append({
                        "key": obj["Key"],
                        "size": obj["Size"],
                        "last_modified": obj["LastModified"],
                        "etag": obj["ETag"].strip('"'),
                    })
                
                logger.debug(
                    "Listed files from storage",
                    prefix=prefix,
                    count=len(files)
                )
                
                return files
                
        except Exception as e:
            logger.error(
                "Failed to list files",
                prefix=prefix,
                error=str(e)
            )
            raise StorageError(f"Failed to list files: {str(e)}")
    
    async def get_file_info(self, key: str) -> Dict[str, Any]:
        """
        Get file metadata
        
        Args:
            key: Storage key/path
            
        Returns:
            File metadata dictionary
        """
        try:
            async with await self._get_s3_client() as s3:
                response = await s3.head_object(Bucket=self.bucket_name, Key=key)
                
                return {
                    "key": key,
                    "size": response["ContentLength"],
                    "last_modified": response["LastModified"],
                    "content_type": response.get("ContentType", ""),
                    "etag": response["ETag"].strip('"'),
                    "metadata": response.get("Metadata", {}),
                }
                
        except ClientError as e:
            if e.response["Error"]["Code"] == "404":
                raise StorageError(f"File not found: {key}")
            else:
                logger.error(
                    "Failed to get file info",
                    key=key,
                    error_code=e.response["Error"]["Code"]
                )
                raise StorageError(f"Failed to get file info: {key}")
        except Exception as e:
            logger.error("Failed to get file info", key=key, error=str(e))
            raise StorageError(f"Failed to get file info: {str(e)}")


# Local storage fallback (for development)
class LocalStorageService(StorageService):
    """Local filesystem storage service for development"""
    
    def __init__(self):
        super().__init__()
        self.base_path = Path(settings.local_storage_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def _get_file_path(self, key: str) -> Path:
        """Get local file path for storage key"""
        return self.base_path / key
    
    async def upload_file_content(
        self,
        content: bytes,
        key: str,
        content_type: str = "application/octet-stream",
        metadata: Optional[Dict[str, str]] = None
    ):
        """Upload content to local storage"""
        file_path = self._get_file_path(key)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        async with aiofiles.open(file_path, "wb") as f:
            await f.write(content)
        
        logger.debug("Content uploaded to local storage", path=str(file_path))
    
    async def download_file(self, key: str) -> bytes:
        """Download file from local storage"""
        file_path = self._get_file_path(key)
        
        if not file_path.exists():
            raise StorageError(f"File not found: {key}")
        
        async with aiofiles.open(file_path, "rb") as f:
            content = await f.read()
        
        return content
    
    async def delete_file(self, key: str):
        """Delete file from local storage"""
        file_path = self._get_file_path(key)
        
        if file_path.exists():
            file_path.unlink()
    
    async def file_exists(self, key: str) -> bool:
        """Check if file exists in local storage"""
        return self._get_file_path(key).exists()
    
    async def generate_presigned_url(
        self,
        key: str,
        expires_in: int = None,
        method: str = "get_object"
    ) -> str:
        """Generate URL for local file access"""
        # For local storage, return a direct access URL
        # This assumes we'll add an endpoint to serve local files
        base_url = settings.api_base_url or "http://localhost:8000"
        return f"{base_url}/api/v1/storage/local/{key}"
    
    async def generate_upload_url(
        self,
        key: str,
        content_type: str = "image/png",
        expires_in: int = None
    ) -> Dict[str, Any]:
        """Generate upload URL for local storage"""
        # For local storage, we'll handle uploads directly
        base_url = settings.api_base_url or "http://localhost:8000"
        return {
            "upload_url": f"{base_url}/api/v1/storage/upload",
            "key": key,
            "expires_at": datetime.utcnow() + timedelta(seconds=3600),
            "content_type": content_type,
        }
    
    async def list_files(
        self,
        prefix: str = "",
        max_keys: int = 1000
    ) -> List[Dict[str, Any]]:
        """List files in local storage"""
        files = []
        search_path = self.base_path / prefix if prefix else self.base_path
        
        if search_path.exists():
            for file_path in search_path.rglob("*"):
                if file_path.is_file():
                    relative_path = file_path.relative_to(self.base_path)
                    stat = file_path.stat()
                    files.append({
                        "key": str(relative_path),
                        "size": stat.st_size,
                        "last_modified": datetime.fromtimestamp(stat.st_mtime),
                        "etag": str(stat.st_mtime),
                    })
        
        return files[:max_keys]
    
    async def get_file_info(self, key: str) -> Dict[str, Any]:
        """Get file metadata from local storage"""
        file_path = self._get_file_path(key)
        
        if not file_path.exists():
            raise StorageError(f"File not found: {key}")
        
        stat = file_path.stat()
        return {
            "key": key,
            "size": stat.st_size,
            "last_modified": datetime.fromtimestamp(stat.st_mtime),
            "content_type": "application/octet-stream",  # Would need mime type detection
            "etag": str(stat.st_mtime),
            "metadata": {},
        }


def get_storage_service() -> StorageService:
    """Factory function to get appropriate storage service"""
    if settings.storage_backend == "local":
        return LocalStorageService()
    else:
        return StorageService()