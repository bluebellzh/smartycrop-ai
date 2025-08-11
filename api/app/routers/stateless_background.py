"""
Stateless background application endpoint for quick background changes
"""
from fastapi import APIRouter, HTTPException, Depends, Response
from typing import Optional
import structlog
import io
from PIL import Image
import requests

from typing import Optional, Dict
from pydantic import BaseModel
from app.core.auth_optional import get_optional_api_key
from app.services.storage import StorageService, get_storage_service

logger = structlog.get_logger()
router = APIRouter(prefix="/background")


from pydantic import BaseModel


class InstantBackgroundRequest(BaseModel):
    background_type: str
    color: Optional[str] = None
    gradient: Optional[dict] = None


@router.post("/apply-instant")
async def apply_background_instant(
    image_url: str,
    request: InstantBackgroundRequest,
    api_key=Depends(get_optional_api_key),
    storage_service: StorageService = Depends(get_storage_service),
):
    """
    Apply background to an image instantly without creating a job.
    This is ideal for portrait/object modes where we already have the processed image.
    """
    try:
        # Download the processed image
        if image_url.startswith("/"):
            # It's a local storage path
            key = image_url.strip("/").replace("storage/local/", "")
            image_data = await storage_service.download_file(key)
        else:
            # It's a full URL
            response = requests.get(image_url)
            response.raise_for_status()
            image_data = response.content

        # Open the image
        img = Image.open(io.BytesIO(image_data))

        # Ensure it has alpha channel
        if img.mode != "RGBA":
            img = img.convert("RGBA")

        # Create background image
        background_img = Image.new("RGBA", img.size)

        if request.background_type == "color":
            # Fill with solid color
            from PIL import ImageDraw

            draw = ImageDraw.Draw(background_img)
            draw.rectangle([0, 0, img.size[0], img.size[1]], fill=request.color)
        elif request.background_type == "gradient" and request.gradient:
            # Create gradient
            import numpy as np

            width, height = img.size
            gradient = np.zeros((height, width, 4), dtype=np.uint8)

            # Parse colors
            start_color = tuple(
                int(request.gradient["start_color"][i : i + 2], 16) for i in (1, 3, 5)
            ) + (255,)
            end_color = tuple(
                int(request.gradient["end_color"][i : i + 2], 16) for i in (1, 3, 5)
            ) + (255,)

            if request.gradient.get("direction", "horizontal") == "horizontal":
                for x in range(width):
                    ratio = x / width
                    color = tuple(
                        int(start_color[i] + (end_color[i] - start_color[i]) * ratio)
                        for i in range(4)
                    )
                    gradient[:, x] = color
            elif request.gradient.get("direction") == "vertical":
                for y in range(height):
                    ratio = y / height
                    color = tuple(
                        int(start_color[i] + (end_color[i] - start_color[i]) * ratio)
                        for i in range(4)
                    )
                    gradient[y, :] = color
            else:  # diagonal
                for y in range(height):
                    for x in range(width):
                        ratio = (x + y) / (width + height)
                        gradient[y, x] = tuple(
                            int(
                                start_color[i] + (end_color[i] - start_color[i]) * ratio
                            )
                            for i in range(4)
                        )

            background_img = Image.fromarray(gradient, "RGBA")

        # Composite the images
        final_img = Image.alpha_composite(background_img, img)

        # Convert to RGB for output
        final_img = final_img.convert("RGB")

        # Save to bytes
        output = io.BytesIO()
        final_img.save(output, format="PNG", quality=95)
        output.seek(0)

        return Response(
            content=output.getvalue(),
            media_type="image/png",
            headers={
                "Content-Disposition": "attachment; filename=result_with_background.png"
            },
        )

    except Exception as e:
        logger.error("Failed to apply background", error=str(e))
        raise HTTPException(
            status_code=500, detail=f"Failed to apply background: {str(e)}"
        )
