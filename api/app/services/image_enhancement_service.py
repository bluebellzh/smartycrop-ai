"""
Image Enhancement Service for HD generation, upscaling, and photo restoration
"""
import httpx
import base64
import uuid
from typing import Optional, Dict, Any, Literal
from dataclasses import dataclass
from app.core.config import get_settings
import logging
from PIL import Image
import io

settings = get_settings()
logger = logging.getLogger(__name__)


@dataclass
class EnhancementResult:
    success: bool
    image_data: Optional[bytes] = None
    error: Optional[str] = None
    cost: Optional[float] = None
    metadata: Optional[dict] = None
    dimensions: Optional[tuple] = None


class ImageEnhancementService:
    """Service for HD image generation, upscaling, and restoration"""
    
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
    async def generate_hd_image(
        cls,
        prompt: str,
        width: int = 2048,
        height: int = 2048,
        model: str = "bytedance:4@1",  # SeedEdit 3.0 by default
        style_params: Optional[Dict] = None
    ) -> EnhancementResult:
        """Generate HD resolution images directly"""
        
        try:
            if not settings.RUNWARE_API_KEY:
                return EnhancementResult(
                    success=False, 
                    error="Runware API key not configured"
                )
            
            # Ensure dimensions are divisible by 64 and within limits
            width = min(2048, (width // 64) * 64)
            height = min(2048, (height // 64) * 64)
            
            # Prepare payload for HD generation
            payload = [
                {
                    "taskType": "imageInference",
                    "taskUUID": str(uuid.uuid4()),
                    "model": model,
                    "positivePrompt": prompt,
                    "width": width,
                    "height": height,
                    "numberResults": 1,
                    "outputFormat": "JPEG",
                    "outputQuality": 95,
                    "outputType": ["dataURI", "URL"],
                    "includeCost": True,
                    "CFGScale": 5.5,
                    "advancedFeatures": {
                        "guidanceEndStepPercentage": 75
                    },
                    **(style_params or {})
                }
            ]
            
            logger.info(f"Generating HD image: {width}x{height} with model {model}")
            
            # Make API call
            async with httpx.AsyncClient(timeout=120) as client:
                response = await client.post(
                    f"{cls.BASE_URL}/tasks",
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {settings.RUNWARE_API_KEY}",
                        "Content-Type": "application/json",
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    result = data[0] if isinstance(data, list) else data.get("data", [])[0]
                    
                    # Extract image
                    image_url = result.get("imageURL") or result.get("outputImageURL")
                    if image_url:
                        image_response = await client.get(image_url)
                        return EnhancementResult(
                            success=True,
                            image_data=image_response.content,
                            cost=result.get("cost", 0),
                            metadata=result,
                            dimensions=(width, height)
                        )
                    
                    # Try base64 fallback
                    image_data_uri = result.get("imageDataURI")
                    if image_data_uri:
                        image_bytes = cls._decode_data_uri(image_data_uri)
                        return EnhancementResult(
                            success=True,
                            image_data=image_bytes,
                            cost=result.get("cost", 0),
                            metadata=result,
                            dimensions=(width, height)
                        )
                    
                    return EnhancementResult(
                        success=False, 
                        error="No image in response"
                    )
                else:
                    error_msg = f"API error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return EnhancementResult(success=False, error=error_msg)
                    
        except Exception as e:
            logger.error(f"HD generation error: {str(e)}")
            return EnhancementResult(success=False, error=str(e))
    
    @classmethod
    async def upscale_image(
        cls,
        image_data: bytes,
        upscale_factor: int = 4,
        output_format: Literal["PNG", "JPEG", "WEBP"] = "PNG"
    ) -> EnhancementResult:
        """Upscale an image by a factor of 2-4x"""
        
        try:
            if not settings.RUNWARE_API_KEY:
                return EnhancementResult(
                    success=False, 
                    error="Runware API key not configured"
                )
            
            # Validate upscale factor
            upscale_factor = max(2, min(4, upscale_factor))
            
            # Check input image dimensions
            img = Image.open(io.BytesIO(image_data))
            input_width, input_height = img.size
            logger.info(f"Input image dimensions: {input_width}x{input_height}, size: {len(image_data)} bytes")
            
            # Calculate output dimensions
            output_width = input_width * upscale_factor
            output_height = input_height * upscale_factor
            
            # Check if we need to resize input to stay within 4096x4096 limit
            if output_width > 4096 or output_height > 4096:
                max_input_size = 4096 // upscale_factor
                ratio = min(max_input_size / input_width, max_input_size / input_height)
                new_width = int(input_width * ratio)
                new_height = int(input_height * ratio)
                
                # Resize input image
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                img_buffer = io.BytesIO()
                img.save(img_buffer, format='PNG')
                image_data = img_buffer.getvalue()
                
                output_width = new_width * upscale_factor
                output_height = new_height * upscale_factor
                
                logger.info(f"Resized input from {input_width}x{input_height} to {new_width}x{new_height} to fit within limits")
            
            # Encode image
            image_base64 = cls._encode_image(image_data)
            logger.info(f"Encoded image for upscaling, base64 starts with: {image_base64[:80]}...")
            
            # Prepare upscaling payload
            payload = [
                {
                    "taskType": "imageUpscale",
                    "taskUUID": str(uuid.uuid4()),
                    "inputImage": image_base64,
                    "upscaleFactor": upscale_factor,
                    "outputFormat": output_format,
                    "outputType": ["dataURI"],
                    "includeCost": True
                }
            ]
            
            logger.info(f"Upscaling image {upscale_factor}x to {output_width}x{output_height}")
            logger.info(f"Sending imageUpscale task to Runware API with factor {upscale_factor}")
            
            # Make API call
            async with httpx.AsyncClient(timeout=120) as client:
                response = await client.post(
                    f"{cls.BASE_URL}/tasks",
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {settings.RUNWARE_API_KEY}",
                        "Content-Type": "application/json",
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"Runware API response keys: {data[0].keys() if isinstance(data, list) else data.keys()}")
                    result = data[0] if isinstance(data, list) else data.get("data", [])[0]
                    logger.info(f"Result contains: taskType={result.get('taskType')}, taskUUID={result.get('taskUUID')}")
                    
                    # Extract upscaled image
                    image_data_uri = result.get("imageDataURI") or result.get("outputImageDataURI")
                    if image_data_uri:
                        image_bytes = cls._decode_data_uri(image_data_uri)
                        return EnhancementResult(
                            success=True,
                            image_data=image_bytes,
                            cost=result.get("cost", 0),
                            metadata=result,
                            dimensions=(output_width, output_height)
                        )
                    
                    return EnhancementResult(
                        success=False, 
                        error="No image in response"
                    )
                else:
                    error_msg = f"API error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return EnhancementResult(success=False, error=error_msg)
                    
        except Exception as e:
            logger.error(f"Upscaling error: {str(e)}")
            return EnhancementResult(success=False, error=str(e))
    
    @classmethod
    async def restore_photo(
        cls,
        image_data: bytes,
        restoration_type: Literal["old_photo", "clarity", "damage", "color"] = "clarity",
        strength: float = 0.5,
        upscale: bool = True,
        model: str = "bytedance:4@1"
    ) -> EnhancementResult:
        """Restore and enhance old or damaged photos"""
        
        try:
            if not settings.RUNWARE_API_KEY:
                return EnhancementResult(
                    success=False, 
                    error="Runware API key not configured"
                )
            
            # Different prompts for different restoration types
            restoration_prompts = {
                "old_photo": "restore old photograph, fix damage, remove scratches, enhance faded colors, improve clarity, professional restoration, preserve original style",
                "clarity": "enhance clarity, sharpen details, improve quality, reduce blur, enhance resolution, professional enhancement",
                "damage": "repair damage, fix tears, remove scratches, restore missing parts, professional restoration",
                "color": "restore colors, fix fading, enhance vibrancy, color correction, professional color restoration"
            }
            
            # Chinese prompts for better results with Chinese photos
            chinese_prompts = {
                "old_photo": "修复老照片，修复损坏，去除划痕，增强褪色的颜色，提高清晰度，专业修复，保持原始风格",
                "clarity": "提高清晰度，锐化细节，提高质量，减少模糊，增强分辨率，专业增强",
                "damage": "修复损坏，修复撕裂，去除划痕，恢复缺失部分，专业修复",
                "color": "恢复颜色，修复褪色，增强鲜艳度，色彩校正，专业色彩修复"
            }
            
            # Combine English and Chinese prompts for better results
            prompt = f"{restoration_prompts[restoration_type]}, {chinese_prompts[restoration_type]}"
            
            # Encode input image
            image_base64 = cls._encode_image(image_data)
            
            # Get input dimensions
            img = Image.open(io.BytesIO(image_data))
            input_width, input_height = img.size
            
            # Calculate target dimensions (upscale if requested)
            if upscale:
                target_width = min(2048, input_width * 2)
                target_height = min(2048, input_height * 2)
            else:
                target_width = input_width
                target_height = input_height
            
            # Ensure dimensions are divisible by 64
            target_width = (target_width // 64) * 64
            target_height = (target_height // 64) * 64
            
            # Prepare restoration payload
            payload = [
                {
                    "taskType": "imageInference",
                    "taskUUID": str(uuid.uuid4()),
                    "model": model,
                    "positivePrompt": prompt,
                    "referenceImages": [image_base64],
                    "strength": strength,  # Lower strength preserves more original
                    "width": target_width,
                    "height": target_height,
                    "numberResults": 1,
                    "outputFormat": "PNG",
                    "outputQuality": 95,
                    "outputType": ["dataURI", "URL"],
                    "includeCost": True,
                    "CFGScale": 3.0,  # Lower CFG for closer to original
                    "advancedFeatures": {
                        "guidanceEndStepPercentage": 60  # Less guidance for preservation
                    }
                }
            ]
            
            logger.info(f"Restoring photo: {restoration_type}, {input_width}x{input_height} -> {target_width}x{target_height}")
            
            # Make API call
            async with httpx.AsyncClient(timeout=120) as client:
                response = await client.post(
                    f"{cls.BASE_URL}/tasks",
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {settings.RUNWARE_API_KEY}",
                        "Content-Type": "application/json",
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    result = data[0] if isinstance(data, list) else data.get("data", [])[0]
                    
                    # Extract restored image
                    image_url = result.get("imageURL") or result.get("outputImageURL")
                    if image_url:
                        image_response = await client.get(image_url)
                        return EnhancementResult(
                            success=True,
                            image_data=image_response.content,
                            cost=result.get("cost", 0),
                            metadata=result,
                            dimensions=(target_width, target_height)
                        )
                    
                    # Try base64 fallback
                    image_data_uri = result.get("imageDataURI")
                    if image_data_uri:
                        image_bytes = cls._decode_data_uri(image_data_uri)
                        return EnhancementResult(
                            success=True,
                            image_data=image_bytes,
                            cost=result.get("cost", 0),
                            metadata=result,
                            dimensions=(target_width, target_height)
                        )
                    
                    return EnhancementResult(
                        success=False, 
                        error="No image in response"
                    )
                else:
                    error_msg = f"API error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return EnhancementResult(success=False, error=error_msg)
                    
        except Exception as e:
            logger.error(f"Photo restoration error: {str(e)}")
            return EnhancementResult(success=False, error=str(e))
    
    @classmethod
    async def enhance_with_style(
        cls,
        image_data: bytes,
        style_code: str,
        template_code: Optional[str] = None,
        target_width: int = 2048,
        target_height: int = 2048,
        model: str = "bytedance:4@1"
    ) -> EnhancementResult:
        """Generate HD version of image with specific style"""
        
        try:
            if not settings.RUNWARE_API_KEY:
                return EnhancementResult(
                    success=False, 
                    error="Runware API key not configured"
                )
            
            # Style-specific prompts
            style_prompts = {
                "watercolor": "watercolor painting style, soft edges, flowing colors, artistic, high quality",
                "oil-painting": "oil painting style, thick brushstrokes, rich colors, artistic masterpiece",
                "one-line": "single line art, minimalist, continuous line drawing, elegant simplicity",
                "pencil-sketch": "pencil sketch, detailed shading, artistic drawing, graphite style",
                "digital-art": "digital art, modern illustration, vibrant colors, professional artwork",
                "anime": "anime style, Japanese animation, expressive, colorful, detailed",
                "photorealistic": "photorealistic, ultra detailed, high resolution, professional photography",
                "abstract": "abstract art, creative interpretation, artistic expression, unique style"
            }
            
            prompt = style_prompts.get(style_code, "high quality artistic style")
            
            # Add template modifiers if specified
            if template_code:
                template_modifiers = {
                    "soft": ", soft tones, gentle transitions",
                    "vibrant": ", vibrant colors, bold contrasts",
                    "minimal": ", minimalist approach, simple elegance",
                    "detailed": ", highly detailed, intricate work",
                    "balanced": ", balanced composition, harmonious"
                }
                prompt += template_modifiers.get(template_code, "")
            
            # Add HD quality modifiers
            prompt += ", ultra high definition, 4K quality, masterpiece, professional"
            
            # Encode input image
            image_base64 = cls._encode_image(image_data)
            
            # Ensure dimensions are divisible by 64 and within limits
            target_width = min(2048, (target_width // 64) * 64)
            target_height = min(2048, (target_height // 64) * 64)
            
            # Prepare payload
            payload = [
                {
                    "taskType": "imageInference",
                    "taskUUID": str(uuid.uuid4()),
                    "model": model,
                    "positivePrompt": prompt,
                    "referenceImages": [image_base64],
                    "strength": 0.7,  # Balance between style and original
                    "width": target_width,
                    "height": target_height,
                    "numberResults": 1,
                    "outputFormat": "JPEG",
                    "outputQuality": 95,
                    "outputType": ["dataURI", "URL"],
                    "includeCost": True,
                    "CFGScale": 7.5,
                    "advancedFeatures": {
                        "guidanceEndStepPercentage": 75
                    }
                }
            ]
            
            logger.info(f"Generating HD style image: {style_code}/{template_code} at {target_width}x{target_height}")
            
            # Make API call
            async with httpx.AsyncClient(timeout=120) as client:
                response = await client.post(
                    f"{cls.BASE_URL}/tasks",
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {settings.RUNWARE_API_KEY}",
                        "Content-Type": "application/json",
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    result = data[0] if isinstance(data, list) else data.get("data", [])[0]
                    
                    # Extract image
                    image_url = result.get("imageURL") or result.get("outputImageURL")
                    if image_url:
                        image_response = await client.get(image_url)
                        return EnhancementResult(
                            success=True,
                            image_data=image_response.content,
                            cost=result.get("cost", 0),
                            metadata=result,
                            dimensions=(target_width, target_height)
                        )
                    
                    # Try base64 fallback
                    image_data_uri = result.get("imageDataURI")
                    if image_data_uri:
                        image_bytes = cls._decode_data_uri(image_data_uri)
                        return EnhancementResult(
                            success=True,
                            image_data=image_bytes,
                            cost=result.get("cost", 0),
                            metadata=result,
                            dimensions=(target_width, target_height)
                        )
                    
                    return EnhancementResult(
                        success=False, 
                        error="No image in response"
                    )
                else:
                    error_msg = f"API error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return EnhancementResult(success=False, error=error_msg)
                    
        except Exception as e:
            logger.error(f"HD style generation error: {str(e)}")
            return EnhancementResult(success=False, error=str(e))