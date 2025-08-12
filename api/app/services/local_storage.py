"""
Local file storage service - replacement for S3 storage
"""
import os
import shutil
import tempfile
from datetime import datetime
from typing import Optional, Dict, Any, List
from pathlib import Path
import aiofiles
import structlog
from fastapi import UploadFile

from app.core.config import get_settings
from app.core.exceptions import StorageError

logger = structlog.get_logger()
settings = get_settings()


class LocalStorageService:
    """Service for managing local file storage operations"""

    def __init__(self):
        self.settings = settings
        self.storage_path = Path(
            getattr(settings, "local_storage_path", "/app/uploads")
        )
        self.storage_path.mkdir(parents=True, exist_ok=True)

    async def upload_file(
        self, file: UploadFile, prefix: str = "", content_type: Optional[str] = None
    ) -> str:
        """
        Upload file to local storage

        Args:
            file: FastAPI UploadFile object
            prefix: Path prefix for the file
            content_type: Override content type (ignored for local storage)

        Returns:
            Storage key/path for the uploaded file
        """
        try:
            # Generate unique filename
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{file.filename}"

            if prefix:
                relative_path = f"{prefix.rstrip('/')}/{filename}"
            else:
                relative_path = filename

            # Create full path
            full_path = self.storage_path / relative_path
            full_path.parent.mkdir(parents=True, exist_ok=True)

            # Write file
            async with aiofiles.open(full_path, "wb") as f:
                content = await file.read()
                await f.write(content)

            logger.debug(
                "File uploaded to local storage",
                key=relative_path,
                size=len(content),
                path=str(full_path),
            )

            return relative_path

        except Exception as e:
            logger.error("Failed to upload file to local storage", error=str(e))
            raise StorageError(f"Failed to upload file: {str(e)}")

    async def upload_data(
        self, data: bytes, key: str, content_type: Optional[str] = None
    ) -> str:
        """
        Upload raw data to local storage

        Args:
            data: Raw file data
            key: Storage key/path
            content_type: Content type (ignored for local storage)

        Returns:
            Storage key
        """
        try:
            full_path = self.storage_path / key
            full_path.parent.mkdir(parents=True, exist_ok=True)

            async with aiofiles.open(full_path, "wb") as f:
                await f.write(data)

            logger.debug(
                "Data uploaded to local storage",
                key=key,
                size=len(data),
                path=str(full_path),
            )

            return key

        except Exception as e:
            logger.error("Failed to upload data to local storage", error=str(e))
            raise StorageError(f"Failed to upload data: {str(e)}")

    async def download_file(self, key: str) -> bytes:
        """Download file from local storage"""
        try:
            full_path = self.storage_path / key

            if not full_path.exists():
                raise StorageError(f"File not found: {key}")

            async with aiofiles.open(full_path, "rb") as f:
                content = await f.read()

            logger.debug(
                "File downloaded from local storage", key=key, size=len(content)
            )
            return content

        except Exception as e:
            logger.error("Failed to download file from local storage", error=str(e))
            raise StorageError(f"Failed to download file: {str(e)}")

    async def delete_file(self, key: str) -> None:
        """Delete file from local storage"""
        try:
            full_path = self.storage_path / key

            if full_path.exists():
                full_path.unlink()
                logger.debug("File deleted from local storage", key=key)
            else:
                logger.warning("File not found for deletion", key=key)

        except Exception as e:
            logger.error("Failed to delete file from local storage", error=str(e))
            raise StorageError(f"Failed to delete file: {str(e)}")

    async def file_exists(self, key: str) -> bool:
        """Check if file exists in local storage"""
        try:
            full_path = self.storage_path / key
            return full_path.exists()
        except Exception as e:
            logger.error("Failed to check file existence", error=str(e))
            return False

    async def get_presigned_url(
        self, key: str, method: str = "get_object", expires_in: int = 3600
    ) -> str:
        """
        Get presigned URL for file access
        For local storage, return a direct file path
        """
        return f"/storage/local/{key}"

    async def get_upload_url(
        self, key: str, content_type: str = None, expires_in: int = 3600
    ) -> Dict[str, Any]:
        """
        Get presigned upload URL
        Not applicable for local storage
        """
        raise StorageError("Presigned upload URLs not supported for local storage")

    async def list_files(
        self, prefix: str = "", max_keys: int = 1000
    ) -> List[Dict[str, Any]]:
        """List files in local storage"""
        try:
            files = []
            search_path = self.storage_path / prefix if prefix else self.storage_path

            if search_path.exists():
                for file_path in search_path.rglob("*"):
                    if file_path.is_file():
                        relative_path = file_path.relative_to(self.storage_path)
                        stat = file_path.stat()

                        files.append(
                            {
                                "key": str(relative_path),
                                "size": stat.st_size,
                                "last_modified": datetime.fromtimestamp(stat.st_mtime),
                                "etag": f'"{stat.st_mtime}-{stat.st_size}"',  # Simple etag
                            }
                        )

                        if len(files) >= max_keys:
                            break

            return files

        except Exception as e:
            logger.error("Failed to list files from local storage", error=str(e))
            raise StorageError(f"Failed to list files: {str(e)}")

    async def get_file_metadata(self, key: str) -> Dict[str, Any]:
        """Get file metadata from local storage"""
        try:
            full_path = self.storage_path / key

            if not full_path.exists():
                raise StorageError(f"File not found: {key}")

            stat = full_path.stat()

            return {
                "key": key,
                "size": stat.st_size,
                "last_modified": datetime.fromtimestamp(stat.st_mtime),
                "content_type": "application/octet-stream",  # Default type
                "etag": f'"{stat.st_mtime}-{stat.st_size}"',
            }

        except Exception as e:
            logger.error("Failed to get file metadata", error=str(e))
            raise StorageError(f"Failed to get metadata: {str(e)}")
    
    def upload_data_sync(
        self, data: bytes, key: str, content_type: Optional[str] = None
    ) -> str:
        """
        Upload raw data to local storage (synchronous version for workers)
        Args:
            data: Raw file data
            key: Storage key/path
            content_type: Content type (ignored for local storage)
        Returns:
            Storage key
        """
        try:
            full_path = self.storage_path / key
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(full_path, "wb") as f:
                f.write(data)
            
            logger.debug(
                "Data uploaded to local storage",
                key=key,
                path=str(full_path),
                size=len(data)
            )
            return key
            
        except Exception as e:
            logger.error("Failed to upload data to local storage", error=str(e))
            raise StorageError(f"Failed to upload data: {str(e)}")
