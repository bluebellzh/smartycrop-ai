"""
Cleanup Service for temporary files
Runs as a separate service to clean up old temporary files
"""
import os
import shutil
import time
import asyncio
from pathlib import Path
from datetime import datetime, timedelta
import structlog

from app.core.config import get_settings
from app.core.metrics import track_cleanup_operation, temp_files_count, temp_storage_usage_bytes

logger = structlog.get_logger()
settings = get_settings()


class CleanupService:
    """Service for cleaning up temporary files"""
    
    def __init__(self):
        self.temp_dir = Path(os.environ.get('TEMP_DIR', '/tmp/iconextractor'))
        self.cleanup_interval = int(os.environ.get('CLEANUP_INTERVAL', 3600))  # 1 hour
        self.file_max_age = int(os.environ.get('FILE_MAX_AGE', 3600))  # 1 hour
        self.running = True
    
    async def start(self):
        """Start the cleanup service"""
        logger.info(
            "Starting cleanup service",
            temp_dir=str(self.temp_dir),
            cleanup_interval=self.cleanup_interval,
            file_max_age=self.file_max_age
        )
        
        # Ensure temp directory exists
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        while self.running:
            try:
                await self.cleanup_old_files()
                await self.update_metrics()
            except Exception as e:
                logger.error(f"Error during cleanup: {str(e)}")
            
            # Wait for next cleanup cycle
            await asyncio.sleep(self.cleanup_interval)
    
    async def cleanup_old_files(self):
        """Clean up files older than max age"""
        logger.info("Starting cleanup cycle")
        
        cleanup_count = 0
        cleanup_size = 0
        current_time = time.time()
        max_age_seconds = self.file_max_age
        
        # Walk through temp directory
        for root, dirs, files in os.walk(self.temp_dir):
            root_path = Path(root)
            
            # Skip if root is the temp_dir itself
            if root_path == self.temp_dir:
                continue
            
            # Check directory age
            try:
                dir_stat = root_path.stat()
                dir_age = current_time - dir_stat.st_mtime
                
                # If directory is old enough, remove it entirely
                if dir_age > max_age_seconds:
                    dir_size = self._get_directory_size(root_path)
                    shutil.rmtree(root_path, ignore_errors=True)
                    cleanup_count += 1
                    cleanup_size += dir_size
                    logger.info(
                        "Removed old directory",
                        path=str(root_path),
                        age_hours=dir_age / 3600,
                        size_mb=dir_size / 1024 / 1024
                    )
                    # Track cleanup operation
                    track_cleanup_operation()
                    continue
                    
            except Exception as e:
                logger.error(f"Error checking directory {root_path}: {str(e)}")
            
            # Check individual files in directories that aren't being removed
            for file in files:
                file_path = root_path / file
                try:
                    file_stat = file_path.stat()
                    file_age = current_time - file_stat.st_mtime
                    
                    if file_age > max_age_seconds:
                        file_size = file_stat.st_size
                        file_path.unlink()
                        cleanup_count += 1
                        cleanup_size += file_size
                        logger.debug(
                            "Removed old file",
                            path=str(file_path),
                            age_hours=file_age / 3600,
                            size_kb=file_size / 1024
                        )
                        
                except Exception as e:
                    logger.error(f"Error removing file {file_path}: {str(e)}")
        
        if cleanup_count > 0:
            logger.info(
                "Cleanup cycle completed",
                files_removed=cleanup_count,
                space_freed_mb=cleanup_size / 1024 / 1024
            )
            # Track cleanup operations
            for _ in range(cleanup_count):
                track_cleanup_operation()
    
    async def update_metrics(self):
        """Update storage metrics"""
        try:
            total_size = 0
            file_count = 0
            
            for root, dirs, files in os.walk(self.temp_dir):
                for file in files:
                    file_path = Path(root) / file
                    try:
                        total_size += file_path.stat().st_size
                        file_count += 1
                    except:
                        pass
            
            # Update Prometheus metrics
            temp_storage_usage_bytes.set(total_size)
            temp_files_count.set(file_count)
            
            logger.debug(
                "Updated metrics",
                total_size_mb=total_size / 1024 / 1024,
                file_count=file_count
            )
            
        except Exception as e:
            logger.error(f"Error updating metrics: {str(e)}")
    
    def _get_directory_size(self, path: Path) -> int:
        """Calculate total size of a directory"""
        total_size = 0
        try:
            for entry in path.rglob('*'):
                if entry.is_file():
                    try:
                        total_size += entry.stat().st_size
                    except:
                        pass
        except:
            pass
        return total_size
    
    def stop(self):
        """Stop the cleanup service"""
        logger.info("Stopping cleanup service")
        self.running = False


async def main():
    """Main entry point for cleanup service"""
    service = CleanupService()
    
    try:
        await service.start()
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
        service.stop()
    except Exception as e:
        logger.error(f"Cleanup service error: {str(e)}")
        raise


if __name__ == "__main__":
    # Setup logging
    import logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run the service
    asyncio.run(main())