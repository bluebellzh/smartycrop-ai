"""
Runware API Integration Service for style generation
"""
import httpx
import base64
import uuid
from typing import Optional, Dict, Any
from dataclasses import dataclass
from app.core.config import get_settings
import logging

settings = get_settings()

logger = logging.getLogger(__name__)


@dataclass
class RunwareResult:
    success: bool
    image_data: Optional[bytes] = None
    error: Optional[str] = None
    cost: Optional[float] = None
    metadata: Optional[dict] = None


class RunwareIntegration:
    """Integration with Runware API for style generation"""

    BASE_URL = settings.runware_http_url or "https://api.runware.ai/v1"

    @classmethod
    def _encode_image(cls, image_data: bytes) -> str:
        """Convert image bytes to data URI format"""
        base64_data = base64.b64encode(image_data).decode("utf-8")

        # Detect image format from bytes
        if image_data.startswith(b"\x89PNG"):
            mime_type = "image/png"
        elif image_data.startswith(b"\xFF\xD8\xFF"):
            mime_type = "image/jpeg"
        elif image_data.startswith(b"RIFF") and b"WEBP" in image_data[:12]:
            mime_type = "image/webp"
        else:
            mime_type = "image/png"

        return f"data:{mime_type};base64,{base64_data}"

    @classmethod
    def _decode_data_uri(cls, data_uri: str) -> bytes:
        """Decode data URI to bytes"""
        try:
            header, encoded = data_uri.split(",", 1)
            return base64.b64decode(encoded)
        except Exception as e:
            logger.error(f"Failed to decode data URI: {str(e)}")
            raise

    @classmethod
    async def generate_style(
        cls, image_data: bytes, model: str, prompt: str, **params
    ) -> RunwareResult:
        """Generate style using Runware API (async)"""

        try:
            if not settings.RUNWARE_API_KEY:
                return RunwareResult(
                    success=False, error="Runware API key not configured"
                )

            # Convert image to base64
            image_base64 = cls._encode_image(image_data)

            # Prepare payload
            payload = [
                {
                    "taskType": "imageInference",
                    "taskUUID": str(uuid.uuid4()),
                    "model": model,
                    "positivePrompt": prompt,
                    "referenceImages": [image_base64],
                    "includeCost": True,
                    "numberResults": 1,
                    "outputType": ["dataURI", "URL"],
                    **params,
                }
            ]

            # Make API call
            async with httpx.AsyncClient(timeout=60) as client:
                response = await client.post(
                    cls.BASE_URL,
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {settings.RUNWARE_API_KEY}",
                        "Content-Type": "application/json",
                    },
                )

                if response.status_code == 200:
                    data = response.json()
                    result = (
                        data[0] if isinstance(data, list) else data.get("data", [])[0]
                    )

                    # Extract image URL
                    image_url = result.get("imageURL") or result.get("outputImageURL")
                    if image_url:
                        # Download the image
                        image_response = await client.get(image_url)
                        return RunwareResult(
                            success=True,
                            image_data=image_response.content,
                            cost=result.get("cost", 0),
                            metadata=result,
                        )

                    # Try base64 fallback
                    image_data_uri = result.get("imageDataURI")
                    if image_data_uri:
                        image_bytes = cls._decode_data_uri(image_data_uri)
                        return RunwareResult(
                            success=True,
                            image_data=image_bytes,
                            cost=result.get("cost", 0),
                            metadata=result,
                        )

                    return RunwareResult(success=False, error="No image in response")
                else:
                    error_msg = f"API error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return RunwareResult(success=False, error=error_msg)

        except Exception as e:
            logger.error(f"Runware API error: {str(e)}")
            return RunwareResult(success=False, error=str(e))

    @classmethod
    def generate_style_sync(
        cls, image_data: bytes, model: str, prompt: str, **params
    ) -> RunwareResult:
        """Generate style using Runware API (sync version for workers) with connection pooling"""
        from app.core.http_pool import http_pool

        logger.debug(
            f"Starting generate_style_sync - Model: {model}, Image size: {len(image_data)} bytes"
        )

        try:
            if not settings.RUNWARE_API_KEY:
                logger.error("Runware API key not configured")
                return RunwareResult(
                    success=False, error="Runware API key not configured"
                )

            # Convert image to base64
            # Special handling for SeedEdit model - convert RGBA to RGB with white background
            if model == "bytedance:4@1":
                from PIL import Image
                import io
                
                # Check if image has transparency
                img = Image.open(io.BytesIO(image_data))
                if img.mode == "RGBA":
                    logger.info("Converting RGBA to RGB with white background for SeedEdit model")
                    # Create white background
                    background = Image.new("RGB", img.size, (255, 255, 255))
                    # Paste image with alpha channel as mask
                    background.paste(img, mask=img.split()[3])
                    # Convert back to bytes
                    output = io.BytesIO()
                    background.save(output, format="JPEG", quality=95)
                    output.seek(0)
                    image_data = output.getvalue()
            
            image_base64 = cls._encode_image(image_data)
            logger.debug(f"Encoded image to base64, length: {len(image_base64)} chars")

            # Filter out unsupported parameters for SeedEdit model
            # SeedEdit v3.0 (bytedance:4@1) doesn't support 'steps', 'strength', 'width', or 'height' parameters
            if model == "bytedance:4@1":
                unsupported_params = ["steps", "strength", "width", "height"]
                filtered_params = {}
                for k, v in params.items():
                    if k in unsupported_params:
                        logger.info(f"Removing unsupported '{k}' parameter for SeedEdit model")
                    else:
                        filtered_params[k] = v
            else:
                filtered_params = params

            # Prepare payload
            task_uuid = str(uuid.uuid4())
            payload = [
                {
                    "taskType": "imageInference",
                    "taskUUID": task_uuid,
                    "model": model,
                    "positivePrompt": prompt,
                    "referenceImages": [image_base64],
                    "includeCost": True,
                    "numberResults": 1,
                    "outputType": ["dataURI", "URL"],
                    **filtered_params,
                }
            ]

            logger.debug(f"Prepared payload for task {task_uuid}")

            # Make synchronous API call with connection pooling
            api_url = f"{cls.BASE_URL}/tasks"
            logger.info(f"Making API call to {api_url} with connection pooling")

            client = http_pool.get_sync_client()
            response = client.post(
                api_url,
                json=payload,
                headers={
                    "Authorization": f"Bearer {settings.RUNWARE_API_KEY}",
                    "Content-Type": "application/json",
                },
            )

            logger.info(f"API response status: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                logger.info(f"API response data structure: {type(data)}")
                if isinstance(data, dict):
                    logger.info(f"Response keys: {list(data.keys())}")

                result = data[0] if isinstance(data, list) else data.get("data", [])[0]
                logger.info(
                    f"Result keys: {list(result.keys()) if result else 'No result'}"
                )

                # Extract image URL
                image_url = result.get("imageURL") or result.get("outputImageURL")
                logger.info(
                    f"Found image URL: {image_url[:100] if image_url else 'None'}"
                )
                if image_url:
                    # Download the image
                    logger.info(f"Downloading image from URL")
                    image_response = client.get(image_url)
                    return RunwareResult(
                        success=True,
                        image_data=image_response.content,
                        cost=result.get("cost", 0),
                        metadata=result,
                    )

                # Try base64 fallback
                image_data_uri = result.get("imageDataURI")
                if image_data_uri:
                    image_bytes = cls._decode_data_uri(image_data_uri)
                    return RunwareResult(
                        success=True,
                        image_data=image_bytes,
                        cost=result.get("cost", 0),
                        metadata=result,
                    )

                return RunwareResult(success=False, error="No image in response")
            else:
                error_msg = f"API error: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return RunwareResult(success=False, error=error_msg)

        except Exception as e:
            logger.error(f"Runware API error: {str(e)}")
            return RunwareResult(success=False, error=str(e))

    @classmethod
    async def test_connection(cls) -> tuple[bool, str]:
        """Test connection to Runware API"""
        try:
            if not settings.RUNWARE_API_KEY:
                return False, "Runware API key not configured"

            # Simple ping test
            payload = [{"taskType": "ping", "taskUUID": str(uuid.uuid4())}]

            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.post(
                    cls.BASE_URL,
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {settings.RUNWARE_API_KEY}",
                        "Content-Type": "application/json",
                    },
                )

                if response.status_code == 200:
                    return True, "Connection successful"
                else:
                    return False, f"Connection failed: {response.status_code}"

        except Exception as e:
            return False, f"Connection test failed: {str(e)}"
