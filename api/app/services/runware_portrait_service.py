"""
Runware AI Portrait Service for background removal using Bria RMBG 2.0
"""
import asyncio
import json
import uuid
import base64
from typing import Optional, Dict, Any, Tuple
from io import BytesIO
from datetime import datetime
import structlog
from PIL import Image
import httpx

from app.core.config import get_settings
from app.core.metrics import (
    runware_api_calls,
    runware_api_cost,
    runware_processing_time,
)

logger = structlog.get_logger(__name__)
settings = get_settings()


class RunwarePortraitService:
    """Service for portrait background removal using Runware AI Bria RMBG 2.0"""

    def __init__(self):
        self.api_key = settings.runware_api_key
        self.http_url = settings.runware_http_url
        self.ws_url = settings.runware_ws_url
        self.model = settings.runware_model
        self.daily_cost = 0.0
        self.last_reset = datetime.utcnow().date()

    async def _check_daily_limit(self) -> bool:
        """Check if daily cost limit has been exceeded"""
        current_date = datetime.utcnow().date()
        if current_date > self.last_reset:
            self.daily_cost = 0.0
            self.last_reset = current_date

        return self.daily_cost < settings.runware_cost_limit_per_day

    async def _track_cost(self, cost: float):
        """Track API cost"""
        self.daily_cost += cost
        # Convert to cents for metrics
        runware_api_cost.labels(model=self.model).inc(int(cost * 100))

    async def remove_background_http(
        self, image_data: bytes
    ) -> Tuple[bytes, Dict[str, Any]]:
        """
        Remove background using HTTP API endpoint
        Returns tuple of (image_bytes, metadata)
        """
        if not self.api_key:
            raise ValueError("Runware API key not configured")

        # Check daily limit
        if not await self._check_daily_limit():
            raise Exception(
                f"Daily cost limit exceeded: ${settings.runware_cost_limit_per_day}"
            )

        start_time = datetime.utcnow()

        try:
            # Convert bytes to base64
            image_base64 = base64.b64encode(image_data).decode("utf-8")

            # Create request payload
            task_uuid = str(uuid.uuid4())
            payload = [
                {
                    "taskType": "imageBackgroundRemoval",
                    "taskUUID": task_uuid,
                    "inputImage": f"data:image/png;base64,{image_base64}",
                    "outputFormat": "PNG",
                    "outputType": "base64Data",
                    "model": self.model,  # Bria RMBG 2.0
                    "includeCost": True,
                }
            ]

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }

            # Make API request
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.http_url}/tasks", json=payload, headers=headers
                )
                response.raise_for_status()

            result = response.json()

            # Process response
            if "data" in result and len(result["data"]) > 0:
                task_result = result["data"][0]

                # Track metrics
                processing_time = (datetime.utcnow() - start_time).total_seconds()
                runware_processing_time.labels(model=self.model).observe(
                    processing_time
                )
                runware_api_calls.labels(status="success", model=self.model).inc()

                # Track cost if available
                cost = task_result.get("cost", 0.0)
                if cost > 0:
                    await self._track_cost(cost)
                    logger.info(f"Runware API cost: ${cost:.4f}")

                # Extract image data - check different possible field names
                image_data_field = None
                for field in [
                    "imageBase64Data",
                    "imageBase64",
                    "base64Data",
                    "imageDataURI",
                    "imageURL",
                ]:
                    if field in task_result:
                        image_data_field = task_result[field]
                        logger.info(f"Found image data in field: {field}")
                        break

                if not image_data_field:
                    logger.error(
                        f"No image data found in response. Available fields: {list(task_result.keys())}"
                    )
                    raise Exception("No image data in response")

                # Handle different formats
                if image_data_field.startswith("data:"):
                    # Data URI format
                    image_base64_result = image_data_field.split(",")[1]
                else:
                    # Raw base64
                    image_base64_result = image_data_field

                output_bytes = base64.b64decode(image_base64_result)

                # Ensure output is RGBA PNG
                img = Image.open(BytesIO(output_bytes))
                if img.mode != "RGBA":
                    img = img.convert("RGBA")

                # Save as PNG to preserve transparency
                output_buffer = BytesIO()
                img.save(output_buffer, format="PNG", optimize=True)
                output_buffer.seek(0)

                metadata = {
                    "model": self.model,
                    "cost": cost,
                    "processing_time": processing_time,
                    "task_uuid": task_uuid,
                    "original_size": img.size,
                    "mode": img.mode,
                }

                return output_buffer.read(), metadata
            else:
                raise Exception("No result from Runware API")

        except httpx.HTTPStatusError as e:
            logger.error(
                f"Runware HTTP error: {e.response.status_code} - {e.response.text}"
            )
            runware_api_calls.labels(status="http_error", model=self.model).inc()
            raise
        except Exception as e:
            logger.error(f"Runware background removal failed: {e}")
            runware_api_calls.labels(status="error", model=self.model).inc()
            raise

    async def remove_background(self, image_data: bytes) -> bytes:
        """
        Remove background from portrait image using Bria RMBG 2.0
        Returns RGBA PNG with transparent background for further processing
        """
        # Use HTTP API for now, WebSocket can be added later for lower latency
        image_bytes, metadata = await self.remove_background_http(image_data)

        # Log metadata for debugging
        logger.info(
            "Runware portrait processing completed",
            model=metadata.get("model"),
            cost=metadata.get("cost"),
            processing_time=metadata.get("processing_time"),
            image_size=metadata.get("original_size"),
        )

        return image_bytes
    
    def remove_background_sync(self, image_data: bytes) -> Tuple[bytes, Dict[str, Any]]:
        """
        Synchronous version of background removal for use in Celery workers with connection pooling
        Returns tuple of (image_bytes, metadata)
        """
        from app.core.http_pool import http_pool
        
        logger.info(f"Starting background removal sync, input image size: {len(image_data)} bytes")
        
        if not self.api_key:
            raise ValueError("Runware API key not configured")
        
        try:
            # Convert bytes to base64
            image_base64 = base64.b64encode(image_data).decode("utf-8")
            logger.info(f"Encoded input image to base64, length: {len(image_base64)} chars")
            
            # Create request payload
            task_uuid = str(uuid.uuid4())
            payload = [
                {
                    "taskType": "imageBackgroundRemoval",
                    "taskUUID": task_uuid,
                    "inputImage": f"data:image/png;base64,{image_base64}",
                    "outputFormat": "PNG",
                    "outputType": "base64Data",
                    "model": self.model,
                    "includeCost": True,
                }
            ]
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            
            # Make synchronous API request with connection pooling
            api_url = f"{self.http_url}/tasks"
            logger.info(f"Making BG removal API call to {api_url} with connection pooling")
            logger.info(f"Payload task type: {payload[0]['taskType']}, model: {payload[0]['model']}")
            
            client = http_pool.get_sync_client()
            response = client.post(
                api_url, 
                json=payload, 
                headers=headers
            )
            
            logger.info(f"BG removal API response status: {response.status_code}")
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"BG removal response structure: {type(result)}")
            
            if result and "data" in result:
                task_result = result["data"][0]
                logger.info(f"BG removal result keys: {list(task_result.keys())}")
                
                # Extract cost
                cost = task_result.get("cost", 0.0)
                logger.info(f"BG removal cost: ${cost}")
                
                # Find image data field
                image_data_field = None
                for field in ["imageBase64Data", "imageBase64", "base64Data", "imageDataURI"]:
                    if field in task_result:
                        image_data_field = task_result[field]
                        logger.info(f"Found BG removed image in field: {field}")
                        break
                
                if not image_data_field:
                    logger.error(f"No image data found. Available fields: {list(task_result.keys())}")
                    raise Exception("No image data in response")
                
                # Handle different formats
                if image_data_field.startswith("data:"):
                    image_base64_result = image_data_field.split(",")[1]
                else:
                    image_base64_result = image_data_field
                
                output_bytes = base64.b64decode(image_base64_result)
                
                # Ensure output is RGBA PNG
                img = Image.open(BytesIO(output_bytes))
                logger.info(f"BG removed image mode: {img.mode}, size: {img.size}")
                if img.mode != "RGBA":
                    logger.info(f"Converting image from {img.mode} to RGBA")
                    img = img.convert("RGBA")
                
                # Save as PNG to preserve transparency
                output_buffer = BytesIO()
                img.save(output_buffer, format="PNG", optimize=True)
                output_buffer.seek(0)
                
                metadata = {
                    "model": self.model,
                    "cost": cost,
                    "task_uuid": task_uuid,
                    "original_size": img.size,
                    "mode": img.mode,
                }
                
                final_bytes = output_buffer.read()
                logger.info(f"BG removal complete. Output size: {len(final_bytes)} bytes")
                
                return final_bytes, metadata
            else:
                raise Exception("No result from Runware API")
                
        except Exception as e:
            logger.error(f"Sync background removal failed: {e}")
            raise

    def _create_gradient_background(
        self,
        size: Tuple[int, int],
        start_color: str,
        end_color: str,
        direction: str = "vertical",
    ) -> Image.Image:
        """Create a gradient background"""
        width, height = size
        img = Image.new("RGBA", size)

        # Parse colors
        if start_color.startswith("#"):
            start = tuple(int(start_color[i : i + 2], 16) for i in (1, 3, 5))
        else:
            start = (255, 255, 255)

        if end_color.startswith("#"):
            end = tuple(int(end_color[i : i + 2], 16) for i in (1, 3, 5))
        else:
            end = (0, 0, 0)

        # Create gradient
        for y in range(height):
            if direction == "vertical":
                ratio = y / height
            else:  # horizontal
                ratio = 0

            for x in range(width):
                if direction == "horizontal":
                    ratio = x / width
                elif direction == "diagonal":
                    ratio = (x + y) / (width + height)

                r = int(start[0] * (1 - ratio) + end[0] * ratio)
                g = int(start[1] * (1 - ratio) + end[1] * ratio)
                b = int(start[2] * (1 - ratio) + end[2] * ratio)

                img.putpixel((x, y), (r, g, b, 255))

        return img

    def _create_blurred_background(
        self, foreground: Image.Image, blur_radius: int = 20
    ) -> Image.Image:
        """Create a blurred version of the original image as background"""
        from PIL import ImageFilter

        # Create a copy and apply blur
        background = foreground.copy()
        if background.mode != "RGBA":
            background = background.convert("RGBA")

        # Apply gaussian blur
        background = background.filter(ImageFilter.GaussianBlur(radius=blur_radius))

        return background


# Singleton instance
_runware_service: Optional[RunwarePortraitService] = None


def get_runware_service() -> RunwarePortraitService:
    """Get or create Runware service instance"""
    global _runware_service
    if _runware_service is None:
        _runware_service = RunwarePortraitService()
    return _runware_service
