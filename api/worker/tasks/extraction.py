"""
Icon extraction Celery tasks
"""
import os
import sys
import tempfile
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional
import httpx
import structlog
from celery import Task
from datetime import datetime
import asyncio
import json

# Add parent directory to path to import pure-ai-icon-extractor
sys.path.append(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
)

from worker.celery_app import app
from worker.tasks.webhook import send_webhook_notification

# Import watermark service
sys.path.append(os.path.join(os.path.dirname(__file__), "../.."))
from app.services.watermark import WatermarkService

logger = structlog.get_logger()

# For production performance, use the optimized extractor with ONNX models
try:
    # Try V2 with smart model loading first
    from production_optimized_extractor_v2 import ProductionOptimizedExtractorV2 as PureAIIconExtractor
    logger.info("✅ Using ProductionOptimizedExtractorV2 with smart model loading")
except ImportError as e:
    logger.warning(f"Failed to import ProductionOptimizedExtractorV2: {e}")
    try:
        from production_optimized_extractor import ProductionOptimizedExtractor as PureAIIconExtractor
        logger.info("✅ Using ProductionOptimizedExtractor with ONNX models and batch processing")
    except ImportError as e2:
        logger.warning(f"Failed to import ProductionOptimizedExtractor: {e2}")
        try:
            # Try the pure AI version (uses ONNX models)
            from pure_ai_icon_extractor import PureAIIconExtractor
            logger.info("Using PureAIIconExtractor with ONNX AI models")
        except ImportError as e3:
            logger.warning(f"Failed to import PureAIIconExtractor: {e3}")
            try:
                from stable_icon_extractor import StableIconExtractor as PureAIIconExtractor
                logger.info("Fallback: Using StableIconExtractor")
            except ImportError:
                # Last resort fallback
                from simple_icon_extractor import SimpleIconExtractor as PureAIIconExtractor
                logger.info("Fallback: Using SimpleIconExtractor")


class ExtractionTask(Task):
    """Base task class with database connection"""

    _db_engine = None
    _storage_client = None

    @property
    def db_engine(self):
        """Lazy load database engine"""
        if self._db_engine is None:
            from app.core.sync_database import sync_engine

            self._db_engine = sync_engine
        return self._db_engine

    @property
    def storage_client(self):
        """Lazy load storage client"""
        if self._storage_client is None:
            from app.services.storage import StorageService, get_storage_service

            self._storage_client = get_storage_service()
        return self._storage_client


@app.task(
    bind=True, base=ExtractionTask, name="worker.tasks.extraction.process_extraction"
)
def process_extraction(self, job_id: str) -> Dict[str, Any]:
    """
    Process icon extraction job

    Args:
        job_id: Extraction job ID

    Returns:
        Dict with extraction results
    """
    return _process_extraction_sync(self, job_id)


def _process_extraction_sync(
    task: ExtractionTask, job_id: str
) -> Dict[str, Any]:
    """Synchronous implementation of extraction processing with caching"""
    from sqlalchemy.orm import Session
    from sqlalchemy import select, update
    from app.models.database import ExtractionJob
    from app.models.schemas import JobStatus
    from app.services.storage import StorageService, get_storage_service
    from app.core.sync_database import get_sync_db
    from app.services.extraction_cache import get_extraction_cache
    import os

    start_time = datetime.utcnow()
    temp_dir = None
    cache_service = get_extraction_cache()

    try:
        # Get job from database
        with next(get_sync_db()) as session:
            job = session.query(ExtractionJob).filter(ExtractionJob.id == job_id).first()

            if not job:
                raise ValueError(f"Job {job_id} not found")

            # Update job status to processing
            job.status = JobStatus.PROCESSING.value
            job.started_at = datetime.utcnow()
            job.celery_task_id = task.request.id
            session.commit()

            # Store job data for processing
            job_data = {
                "id": str(job.id),
                "image_url": job.image_url,
                "image_key": job.image_key,
                "grid_rows": job.grid_rows,
                "grid_cols": job.grid_cols,
                "custom_grid_lines": job.custom_grid_lines,
                "export_formats": job.export_formats or ["png"],
                "webhook_url": job.webhook_url,
                "metadata": job.user_metadata,  # Include user_metadata to get mode
                "user_id": str(job.user_id) if job.user_id else None,  # Include user_id for points deduction
                "is_watermarked": job.is_watermarked,  # Include watermark flag
                "background_config": job.background_config,
            }

        # Create temporary directory for processing
        temp_dir = tempfile.mkdtemp(prefix="iconextract_")
        logger.info("Created temp directory", temp_dir=temp_dir, job_id=job_id)

        # Download image and check cache
        image_path = download_image_sync(job_data, temp_dir, task.storage_client)
        
        # Read image data for caching
        with open(image_path, "rb") as f:
            image_data = f.read()
        
        # Get mode from metadata
        mode = job_data.get("metadata", {}).get("mode", "icon") if job_data.get("metadata") else "icon"
        
        # Check if we have cached extraction results
        cached_result = cache_service.get_cached_extraction(
            image_data=image_data,
            grid_rows=job_data.get("grid_rows"),
            grid_cols=job_data.get("grid_cols"),
            custom_lines=job_data.get("custom_grid_lines"),
            mode=mode,
            background_config=job_data.get("background_config")
        )
        
        if cached_result and cached_result.get("icon_files"):
            logger.info(f"Using cached extraction result for job {job_id}")
            extraction_results = cached_result
            
            # Recreate icon files from cached data for upload
            icons_dir = os.path.join(temp_dir, "icons")
            os.makedirs(icons_dir, exist_ok=True)
            
            for filename, file_data in cached_result["icon_files"].items():
                icon_path = os.path.join(icons_dir, filename)
                # Decode from hex if it's a string
                if isinstance(file_data, str):
                    file_data = bytes.fromhex(file_data)
                with open(icon_path, "wb") as f:
                    f.write(file_data)
        else:
            # Extract icons (no cache hit)
            extraction_results = extract_icons_sync(image_path, temp_dir, job_data)
            
            # Read all generated icon files for caching
            icon_files = {}
            icons_dir = os.path.join(temp_dir, "icons")
            if os.path.exists(icons_dir):
                for icon_file in os.listdir(icons_dir):
                    if icon_file.endswith(".png"):
                        icon_path = os.path.join(icons_dir, icon_file)
                        with open(icon_path, "rb") as f:
                            # Store as hex string for JSON compatibility
                            icon_files[icon_file] = f.read().hex()
            
            # Add icon files to extraction results for caching
            extraction_results["icon_files"] = icon_files
            
            # Cache the extraction results with icon files
            processing_time = (datetime.utcnow() - start_time).total_seconds()
            cache_service.cache_extraction_result(
                image_data=image_data,
                grid_rows=job_data.get("grid_rows"),
                grid_cols=job_data.get("grid_cols"),
                custom_lines=job_data.get("custom_grid_lines"),
                mode=mode,
                background_config=job_data.get("background_config"),
                result=extraction_results,
                processing_time=processing_time
            )

        # Upload results to storage (always needed for job-specific storage)
        storage_results = upload_results_sync(
            temp_dir, extraction_results, job_data, task.storage_client
        )

        # Update job with results
        with next(get_sync_db()) as session:
            processing_time = int(
                (datetime.utcnow() - start_time).total_seconds() * 1000
            )

            # For portrait/object modes, also store as intermediate result for background application
            intermediate_result = None
            mode = job_data.get("metadata", {}).get("mode", "icon") if job_data.get("metadata") else "icon"
            
            if mode in ["portrait", "object"] and storage_results.get("icons"):
                # Get the first (and only) icon as the processed image
                icon_key = list(storage_results["icons"].values())[0] if isinstance(storage_results["icons"], dict) else None
                if icon_key:
                    intermediate_result = {
                        "processed_image_key": icon_key,
                        "mode": mode,
                        "timestamp": datetime.utcnow().isoformat()
                    }

            update_data = {
                "status": JobStatus.COMPLETED.value,
                "completed_at": datetime.utcnow(),
                "processing_time_ms": processing_time,
                "progress": 100.0,
                "result_data": {
                    "source_image": {
                        "url": job_data.get("image_url"),
                        "key": job_data.get("image_key"),
                        "size": extraction_results.get("source_size"),
                    },
                    "grid_info": extraction_results.get("grid_info"),
                    "background_info": extraction_results.get("background_info"),
                    "icons_extracted": extraction_results.get("icons_extracted", 0),
                    "icons": extraction_results.get("icons", []),
                    "storage": storage_results,
                },
            }
            
            # Add intermediate result for portrait/object modes
            if intermediate_result:
                update_data["intermediate_result"] = intermediate_result

            session.query(ExtractionJob).filter(ExtractionJob.id == job_id).update(update_data)
            session.commit()
            
            # Deduct points after successful completion
            if job_data.get("user_id"):
                try:
                    from app.models.database import User, PointsTransaction
                    from uuid import UUID
                    
                    user_id = UUID(job_data["user_id"])
                    user = session.query(User).filter(User.id == user_id).first()
                    
                    if user and user.points_balance >= 1:
                        # Deduct 1 point
                        user.points_balance -= 1
                        
                        # Create transaction record
                        transaction = PointsTransaction(
                            user_id=user_id,
                            type="usage",
                            amount=-1,
                            description=f"Icon extraction - {mode} mode",
                            metadata={"job_id": str(job_id)},
                            balance_after=user.points_balance
                        )
                        session.add(transaction)
                        session.commit()
                        
                        logger.info(
                            "Points deducted after successful extraction",
                            user_id=str(user_id),
                            points_deducted=1,
                            new_balance=user.points_balance,
                            job_id=job_id
                        )
                    else:
                        logger.warning(
                            "User has insufficient points after job completion",
                            user_id=str(user_id),
                            points_balance=user.points_balance if user else None
                        )
                except Exception as e:
                    logger.error(
                        "Failed to deduct points after extraction",
                        error=str(e),
                        user_id=job_data.get("user_id"),
                        job_id=job_id
                    )
                    # Don't fail the job if points deduction fails

        # Send webhook notification if configured
        if job_data.get("webhook_url"):
            send_webhook_notification.delay(job_id)

        logger.info(
            "Extraction completed successfully",
            job_id=job_id,
            icons_extracted=extraction_results.get("icons_extracted", 0),
            processing_time_ms=processing_time,
        )

        return {
            "status": "completed",
            "icons_extracted": extraction_results.get("icons_extracted", 0),
            "processing_time_ms": processing_time,
        }

    except Exception as e:
        logger.error("Extraction failed", job_id=job_id, error=str(e), exc_info=True)

        # Update job status to failed
        with next(get_sync_db()) as session:
            session.query(ExtractionJob).filter(ExtractionJob.id == job_id).update({
                "status": JobStatus.FAILED.value,
                "completed_at": datetime.utcnow(),
                "error_message": str(e),
                "progress": 0.0,
            })
            session.commit()

        raise

    finally:
        # Cleanup temporary directory
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            logger.info("Cleaned up temp directory", temp_dir=temp_dir)


def download_image_sync(
    job_data: Dict[str, Any], temp_dir: str, storage_service
) -> str:
    """Download image from URL or storage"""
    output_path = os.path.join(temp_dir, "input_image")

    if job_data.get("image_key"):
        # Download from storage
        logger.info("Downloading from storage", key=job_data["image_key"])
        content = _download_file_sync(storage_service, job_data["image_key"])

        # Determine extension from key
        ext = Path(job_data["image_key"]).suffix or ".png"
        output_path = f"{output_path}{ext}"

        with open(output_path, "wb") as f:
            f.write(content)

    elif job_data.get("image_url"):
        # Download from URL
        logger.info("Downloading from URL", url=job_data["image_url"])

        with httpx.Client(timeout=30.0) as client:
            response = client.get(job_data["image_url"])
            response.raise_for_status()

            # Determine extension from content type
            content_type = response.headers.get("content-type", "")
            ext = {
                "image/jpeg": ".jpg",
                "image/png": ".png",
                "image/gif": ".gif",
                "image/webp": ".webp",
            }.get(content_type, ".png")

            output_path = f"{output_path}{ext}"

            with open(output_path, "wb") as f:
                f.write(response.content)
    else:
        raise ValueError("No image URL or key provided")

    return output_path


def process_portrait_with_runware_sync(
    image_path: str, output_dir: str, job_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Process portrait using Runware AI for background removal"""
    import base64
    from PIL import Image
    from io import BytesIO
    
    # Run async Runware processing in sync context
    async def run_runware():
        from app.services.runware_portrait_service import get_runware_service
        
        # Read image data
        with open(image_path, "rb") as f:
            image_data = f.read()
        
        # Get Runware service and process
        runware_service = get_runware_service()
        try:
            # Remove background using Runware
            result_data = await runware_service.remove_background(image_data)
            
            # Create icons directory
            icons_dir = os.path.join(output_dir, "icons")
            os.makedirs(icons_dir, exist_ok=True)
            
            # Save the result with ai_ prefix (matching the extractor pattern)
            output_path = os.path.join(icons_dir, "ai_icon_r01_c01.png")
            with open(output_path, "wb") as f:
                f.write(result_data)
            
            # Create metadata
            img = Image.open(BytesIO(result_data))
            metadata = {
                "extraction_info": {
                    "icons_extracted": 1,
                    "grid_size": [1, 1],
                    "mode": job_data.get("metadata", {}).get("mode", "portrait_removal") if job_data.get("metadata") else "portrait_removal",
                    "ai_model": "runware_bria_rmbg_2.0",
                    "processing_backend": "runware"
                },
                "icons": [{
                    "name": "ai_icon_r01_c01",
                    "position": {"row": 0, "col": 0},
                    "bounds": {"x": 0, "y": 0, "width": img.width, "height": img.height},
                    "size": {"width": img.width, "height": img.height},
                    "has_transparency": img.mode == "RGBA"
                }]
            }
            
            # Save metadata
            metadata_path = os.path.join(output_dir, "ai_extraction_metadata.json")
            with open(metadata_path, "w") as f:
                json.dump(metadata, f, indent=2)
            
            logger.info("Successfully processed portrait with Runware")
            
            # Return in the format expected by extract_icons_sync
            return {
                "source_size": {"width": img.width, "height": img.height},
                "grid_info": [1, 1],
                "background_info": {
                    "model_used": "runware_bria_rmbg_2.0",
                    "processing_backend": "runware"
                },
                "icons_extracted": 1,
                "icons": [{
                    "name": "ai_icon_r01_c01",
                    "success": True,
                    "size": {"width": img.width, "height": img.height},
                    "grid_pos": [0, 0],
                    "ai_quality_score": 1.0,
                    "ai_method": "runware_bria_rmbg_2.0"
                }]
            }
            
        finally:
            # Cleanup if needed
            pass
    
    # Run the async function
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(run_runware())
    finally:
        loop.close()


def extract_icons_sync(
    image_path: str, output_dir: str, job_data: Dict[str, Any]
) -> Dict[str, Any]:
    """Extract icons using PerfectIconExtractor with caching"""
    from app.services.extraction_cache import get_extraction_cache
    import hashlib
    import os
    
    logger.info("Starting icon extraction", image_path=image_path)
    cache_service = get_extraction_cache()

    # Extract processing mode from metadata
    mode = job_data.get("metadata", {}).get("mode", "icon") if job_data.get("metadata") else "icon"
    logger.info(f"Processing mode: {mode}")
    
    # Read image data for hashing
    with open(image_path, "rb") as f:
        image_data = f.read()
    image_hash = cache_service._generate_image_hash(image_data)
    
    # Check if we should use Runware for portrait mode
    if mode in ("portrait_removal", "portrait"):
        from app.core.config import get_settings
        settings = get_settings()
        
        if settings.runware_api_key:
            # Check cache for background removal
            cached_bg_removed = cache_service.get_cached_background_removal(image_hash)
            if cached_bg_removed:
                # Save cached result and create metadata
                output_path = os.path.join(output_dir, "ai_icon_r01_c01.png")
                with open(output_path, "wb") as f:
                    f.write(cached_bg_removed)
                
                # Create metadata for cached result
                from PIL import Image
                from io import BytesIO
                img = Image.open(BytesIO(cached_bg_removed))
                
                return {
                    "source_size": {"width": img.width, "height": img.height},
                    "grid_info": [1, 1],
                    "background_info": {
                        "model_used": "runware_bria_rmbg_2.0",
                        "processing_backend": "runware",
                        "from_cache": True
                    },
                    "icons_extracted": 1,
                    "icons": [{
                        "name": "ai_icon_r01_c01",
                        "success": True,
                        "size": {"width": img.width, "height": img.height},
                        "grid_pos": [0, 0],
                        "ai_quality_score": 1.0,
                        "ai_method": "runware_bria_rmbg_2.0"
                    }]
                }
            
            try:
                logger.info("Using Runware Bria RMBG 2.0 for portrait background removal")
                result = process_portrait_with_runware_sync(image_path, output_dir, job_data)
                
                # Cache the background removal result
                if result and result.get("icons_extracted") == 1:
                    output_path = os.path.join(output_dir, "ai_icon_r01_c01.png")
                    if os.path.exists(output_path):
                        with open(output_path, "rb") as f:
                            bg_removed_data = f.read()
                        cache_service.cache_background_removal(image_hash, bg_removed_data)
                
                return result
            except Exception as e:
                logger.error(f"Runware processing failed, falling back to standard AI: {e}")
                # Continue with standard processing below
        else:
            logger.info(f"Runware not available for portrait mode - enable_runware_portrait: {settings.enable_runware_portrait}, has_api_key: {bool(settings.runware_api_key)}")

    # Prepare grid specification (only for icon mode)
    grid_spec = None
    custom_lines = None

    if mode == "icon":
        if job_data.get("grid_rows") and job_data.get("grid_cols"):
            grid_spec = (int(job_data["grid_rows"]), int(job_data["grid_cols"]))
        elif not job_data.get("custom_grid_lines"):
            # Try to get cached grid detection for auto mode
            cached_grid = cache_service.get_cached_grid_detection(image_hash)
            if cached_grid:
                grid_spec = cached_grid

        if job_data.get("custom_grid_lines"):
            custom_lines = job_data["custom_grid_lines"]
    else:
        # For portrait and object modes, always use 1x1 grid
        grid_spec = (1, 1)
        logger.info(f"Using 1x1 grid for {mode} mode")

    # Create enhanced extractor with balanced quality and mode
    extractor = PureAIIconExtractor(
        grid_size=grid_spec, 
        custom_grid_lines=custom_lines, 
        ai_quality="balanced",
        mode=mode  # Pass the mode to the extractor
    )

    # Extract icons (this is synchronous)
    results = extractor.extract_icons(image_path, output_dir)

    # Handle both file-based and direct return metadata
    if isinstance(results, dict):
        # Direct return from production_optimized_extractor_v2
        metadata = results
    else:
        # Load metadata - AI extractor uses different filename
        metadata_path = os.path.join(output_dir, "ai_extraction_metadata.json")
        with open(metadata_path, "r") as f:
            metadata = json.load(f)

    # Handle different metadata structures
    if "extraction_info" in metadata and isinstance(metadata["extraction_info"], dict):
        # Production extractor format
        extraction_info = metadata["extraction_info"]
        total_icons = extraction_info.get("total_icons", extraction_info.get("successful_icons", extraction_info.get("icons_extracted", 0)))
        
        icons = []
        for icon in metadata.get("icons", []):
            if isinstance(icon.get("grid_position"), list) and len(icon["grid_position"]) >= 2:
                # Production extractor format
                grid_pos = icon["grid_position"]
            elif "position" in icon and isinstance(icon["position"], dict):
                # AI extractor format
                grid_pos = [icon["position"]["row"], icon["position"]["col"]]
            else:
                grid_pos = [0, 0]  # Default fallback
                
            icons.append({
                "name": icon.get("filename", icon.get("name", "unknown")),
                "success": icon.get("success", True),
                "size": icon.get("size"),
                "grid_pos": grid_pos,
                "ai_quality_score": icon.get("quality_score", icon.get("ai_quality_score", 0)),
                "ai_method": icon.get("ai_method", icon.get("ai_method_used", "unknown")),
            })
    else:
        # Legacy format
        total_icons = metadata.get("extraction_info", {}).get("total_icons", 0)
        icons = [
            {
                "name": icon["name"],
                "success": True,
                "size": icon.get("size"),
                "grid_pos": [icon["position"]["row"], icon["position"]["col"]],
                "ai_quality_score": icon.get("ai_quality_score", 0),
                "ai_method": icon.get("ai_method_used", "unknown"),
            }
            for icon in metadata.get("icons", [])
        ]
    
    # Cache grid detection result if it was auto-detected
    grid_info = metadata.get("extraction_info", {}).get("grid", metadata.get("extraction_info", {}).get("grid_size"))
    if grid_info and not job_data.get("grid_rows") and not job_data.get("grid_cols") and mode == "icon":
        if isinstance(grid_info, list) and len(grid_info) >= 2:
            cache_service.cache_grid_detection(image_hash, grid_info[0], grid_info[1])
    
    return {
        "source_size": metadata.get("source"),
        "grid_info": grid_info,
        "background_info": metadata.get("ai_background_analysis"),
        "icons_extracted": total_icons,
        "icons": icons,
    }


def upload_results_sync(
    temp_dir: str,
    extraction_results: Dict[str, Any],
    job_data: Dict[str, Any],
    storage_service,
) -> Dict[str, Any]:
    """Upload extraction results to storage"""
    job_id = job_data["id"]
    storage_results = {}
    
    # Check if watermarking is needed
    should_watermark = job_data.get("metadata", {}).get("will_watermark", False)
    watermark_service = WatermarkService() if should_watermark else None
    
    logger.info(
        "Upload results",
        job_id=job_id,
        should_watermark=should_watermark,
        metadata=job_data.get("metadata")
    )

    # Base path for this job
    base_path = f"extractions/{job_id}"

    # Upload individual icons
    icons_dir = os.path.join(temp_dir, "icons")
    if os.path.exists(icons_dir):
        icon_urls = {}
        for icon_file in os.listdir(icons_dir):
            if icon_file.endswith(".png"):
                icon_path = os.path.join(icons_dir, icon_file)
                # Normalize icon file name for storage (remove ai_ prefix for consistency)
                storage_name = icon_file.replace("ai_icon_", "icon_")
                icon_key = f"{base_path}/icons/{storage_name}"

                with open(icon_path, "rb") as f:
                    image_data = f.read()
                    
                    # Apply watermark if needed
                    if watermark_service and should_watermark:
                        logger.info(
                            "Applying watermark",
                            job_id=job_id,
                            icon_file=icon_file
                        )
                        image_data = watermark_service.add_watermark(image_data, output_format='PNG')
                    
                    _upload_file_content_sync(
                        storage_service, image_data, icon_key, content_type="image/png"
                    )

                icon_name = icon_file.replace(".png", "")
                icon_urls[icon_name] = icon_key

        storage_results["icons"] = icon_urls

    # Upload showcase if exists (AI extractor uses ai_showcase.png)
    showcase_path = os.path.join(temp_dir, "ai_showcase.png")
    if os.path.exists(showcase_path):
        showcase_key = f"{base_path}/showcase.png"
        with open(showcase_path, "rb") as f:
            showcase_data = f.read()
            
            # Apply watermark if needed
            if watermark_service and should_watermark:
                logger.info("Applying watermark to showcase", job_id=job_id)
                showcase_data = watermark_service.add_watermark(showcase_data, output_format='PNG')
            
            _upload_file_content_sync(
                storage_service, showcase_data, showcase_key, content_type="image/png"
            )
        storage_results["showcase"] = showcase_key

    # Create and upload metadata
    metadata_key = f"{base_path}/metadata.json"
    metadata = {
        "job_id": job_id,
        "extracted_at": datetime.utcnow().isoformat(),
        "extraction_results": extraction_results,
        "storage_paths": storage_results,
    }

    _upload_file_content_sync(
        storage_service,
        json.dumps(metadata, indent=2).encode(),
        metadata_key,
        content_type="application/json",
    )

    storage_results["metadata"] = metadata_key

    logger.info(
        "Uploaded results to storage",
        job_id=job_id,
        files_uploaded=len(storage_results),
    )

    return storage_results


@app.task(name="worker.tasks.extraction.update_job_progress")
def update_job_progress(job_id: str, progress: float, message: Optional[str] = None):
    """Update job progress in database"""
    _update_job_progress_sync(job_id, progress, message)


def _update_job_progress_sync(
    job_id: str, progress: float, message: Optional[str] = None
):
    """Synchronous implementation of progress update"""
    from sqlalchemy.orm import Session
    from app.models.database import ExtractionJob
    from app.core.sync_database import get_sync_db

    with next(get_sync_db()) as session:
        session.query(ExtractionJob).filter(ExtractionJob.id == job_id).update({
            "progress": progress,
            "updated_at": datetime.utcnow()
        })
        session.commit()

    logger.info(
        "Updated job progress", job_id=job_id, progress=progress, message=message
    )


def _download_file_sync(storage_service, key: str) -> bytes:
    """Download file from storage synchronously"""
    import asyncio
    
    # Create a new event loop for this sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(storage_service.download_file(key))
    finally:
        loop.close()


def _upload_file_content_sync(storage_service, content: bytes, key: str, content_type: str):
    """Upload file content to storage synchronously"""
    import asyncio
    
    # Create a new event loop for this sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(storage_service.upload_file_content(content, key, content_type))
    finally:
        loop.close()
