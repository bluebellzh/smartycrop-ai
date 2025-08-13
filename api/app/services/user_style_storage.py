"""
User Style Storage Service for managing user-generated style images
"""
from app.services.local_storage import LocalStorageService
import uuid
from typing import Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class UserStyleStorageService:
    """Service for managing user-generated style images"""
    
    BASE_PATH = "styles/user_generations"
    
    @classmethod
    async def upload_original_image(
        cls,
        user_id: str,
        job_id: str,
        image_data: bytes,
        filename: str
    ) -> str:
        """Upload user's original image"""
        
        # Generate key
        key = f"{cls.BASE_PATH}/{user_id}/{job_id}/original_{filename}"
        
        # Upload using LocalStorageService
        try:
            storage = LocalStorageService()
            await storage.upload_data(
                data=image_data,
                key=key,
                content_type='image/png'
            )
            return key
        except Exception as e:
            logger.error(f"Failed to upload original image: {str(e)}")
            raise
    
    @classmethod
    async def upload_result_image(
        cls,
        user_id: str,
        job_id: str,
        image_data: bytes,
        is_watermarked: bool = False
    ) -> str:
        """Upload style generation result"""
        
        filename = "result_watermarked.png" if is_watermarked else "result.png"
        key = f"{cls.BASE_PATH}/{user_id}/{job_id}/{filename}"
        
        try:
            storage = LocalStorageService()
            await storage.upload_data(
                data=image_data,
                key=key,
                content_type='image/png'
            )
            return key
        except Exception as e:
            logger.error(f"Failed to upload result image: {str(e)}")
            raise
    
    @classmethod
    async def upload_preview_image(
        cls,
        user_id: str,
        job_id: str,
        image_data: bytes
    ) -> str:
        """Upload preview image"""
        
        key = f"{cls.BASE_PATH}/{user_id}/{job_id}/preview.jpg"
        
        try:
            storage = LocalStorageService()
            await storage.upload_data(
                data=image_data,
                key=key,
                content_type='image/jpeg'
            )
            return key
        except Exception as e:
            logger.error(f"Failed to upload preview image: {str(e)}")
            raise
    
    @classmethod
    async def get_download_url(
        cls,
        file_key: str,
        filename: Optional[str] = None,
        expires_in: int = 3600
    ) -> str:
        """Get presigned download URL for user's result"""
        
        try:
            storage = LocalStorageService()
            # For local storage, this returns a simple path
            return await storage.get_presigned_url(file_key, expires_in=expires_in)
        except Exception as e:
            logger.error(f"Failed to get download URL: {str(e)}")
            # Fallback to direct path
            return f"/api/v1/storage/download/{file_key}"
    
    @classmethod
    async def delete_job_images(cls, user_id: str, job_id: str):
        """Delete all images for a job"""
        
        directory_prefix = f"{cls.BASE_PATH}/{user_id}/{job_id}"
        try:
            storage = LocalStorageService()
            # List and delete files with this prefix
            files = await storage.list_files(prefix=directory_prefix)
            for file_info in files:
                await storage.delete_file(file_info['key'])
            logger.info(f"Deleted {len(files)} images for job {job_id}")
        except Exception as e:
            logger.error(f"Failed to delete job images: {str(e)}")
            # Non-critical error, don't raise
    
    # Synchronous methods for Celery workers
    def upload_result_image_sync(
        self,
        user_id: str,
        job_id: str,
        image_data: bytes,
        is_watermarked: bool = False
    ) -> str:
        """Upload style generation result (sync version for workers)"""
        
        filename = "result_watermarked.png" if is_watermarked else "result.png"
        key = f"{self.BASE_PATH}/{user_id}/{job_id}/{filename}"
        
        try:
            storage = LocalStorageService()
            storage.upload_data_sync(
                data=image_data,
                key=key,
                content_type='image/png'
            )
            return key
        except Exception as e:
            logger.error(f"Failed to upload result image: {str(e)}")
            raise
    
    def upload_preview_image_sync(
        self,
        user_id: str,
        job_id: str,
        image_data: bytes
    ) -> str:
        """Upload preview image (sync version for workers)"""
        
        key = f"{self.BASE_PATH}/{user_id}/{job_id}/preview.jpg"
        
        try:
            storage = LocalStorageService()
            storage.upload_data_sync(
                data=image_data,
                key=key,
                content_type='image/jpeg'
            )
            return key
        except Exception as e:
            logger.error(f"Failed to upload preview image: {str(e)}")
            raise
    
    def upload_intermediate_image_sync(
        self,
        user_id: str,
        job_id: str,
        image_data: bytes,
        suffix: str = "intermediate"
    ) -> str:
        """Upload intermediate processing image (e.g., background removed)"""
        
        key = f"{self.BASE_PATH}/{user_id}/{job_id}/{suffix}.png"
        
        try:
            storage = LocalStorageService()
            storage.upload_data_sync(
                data=image_data,
                key=key,
                content_type='image/png'
            )
            return key
        except Exception as e:
            logger.error(f"Failed to upload intermediate image: {str(e)}")
            raise