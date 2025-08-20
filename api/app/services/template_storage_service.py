"""
Template Storage Service for managing style template images in local storage
"""
import os
from pathlib import Path
from PIL import Image
import io
from typing import Optional, Tuple
from app.core.config import get_settings

settings = get_settings()


class TemplateStorageService:
    """Service for managing template preview images in local storage"""

    # Base path for template images (local filesystem)
    TEMPLATE_BASE_DIR = (
        Path(settings.STATIC_DIR if hasattr(settings, "STATIC_DIR") else "/app/static")
        / "styles"
        / "templates"
    )

    # Ensure directory exists
    TEMPLATE_BASE_DIR.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_template_dir(cls, style_code: str, template_code: str) -> Path:
        """Get directory path for a template"""
        template_dir = cls.TEMPLATE_BASE_DIR / style_code / template_code
        template_dir.mkdir(parents=True, exist_ok=True)
        return template_dir

    @classmethod
    async def save_template_preview(
        cls,
        style_code: str,
        template_code: str,
        image_data: bytes,
        generate_thumbnail: bool = True,
    ) -> Tuple[str, Optional[str]]:
        """
        Save template preview image locally

        Returns:
            Tuple of (preview_path, thumbnail_path)
        """
        template_dir = cls.get_template_dir(style_code, template_code)

        # Save preview image
        preview_path = template_dir / "preview.jpg"
        preview_image = cls._process_image(image_data, (800, 600))
        preview_image.save(preview_path, "JPEG", quality=90, optimize=True)

        # Generate and save thumbnail if requested
        thumbnail_path = None
        if generate_thumbnail:
            thumbnail_path = template_dir / "thumbnail.jpg"
            thumbnail_image = cls._process_image(image_data, (200, 150))
            thumbnail_image.save(thumbnail_path, "JPEG", quality=85, optimize=True)

        # Return relative paths for database storage
        preview_rel_path = (
            f"/static/styles/templates/{style_code}/{template_code}/preview.jpg"
        )
        thumbnail_rel_path = (
            f"/static/styles/templates/{style_code}/{template_code}/thumbnail.jpg"
            if generate_thumbnail
            else None
        )

        return preview_rel_path, thumbnail_rel_path

    @classmethod
    def _process_image(cls, image_data: bytes, size: Tuple[int, int]) -> Image.Image:
        """Process and resize image"""
        img = Image.open(io.BytesIO(image_data))

        # Convert to RGB if necessary
        if img.mode != "RGB":
            img = img.convert("RGB")

        # Resize maintaining aspect ratio
        img.thumbnail(size, Image.Resampling.LANCZOS)

        # Create new image with exact size and paste resized image centered
        new_img = Image.new("RGB", size, (255, 255, 255))
        x = (size[0] - img.width) // 2
        y = (size[1] - img.height) // 2
        new_img.paste(img, (x, y))

        return new_img

    @classmethod
    def get_template_url(
        cls, style_code: str, template_code: str, image_type: str = "preview"
    ) -> str:
        """Get URL for template image"""
        return f"/api/v1/styles/templates/{style_code}/{template_code}/{image_type}.jpg"

    @classmethod
    def delete_template_images(cls, style_code: str, template_code: str):
        """Delete template images from local storage"""
        template_dir = cls.TEMPLATE_BASE_DIR / style_code / template_code
        if template_dir.exists():
            import shutil

            shutil.rmtree(template_dir)
