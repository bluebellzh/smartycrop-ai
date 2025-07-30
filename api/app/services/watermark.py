"""
Watermark service for adding diagonal watermarks to images
"""
from PIL import Image, ImageDraw, ImageFont
import io
import math
import structlog
from typing import Optional
from app.core.config import get_settings

logger = structlog.get_logger()


class WatermarkService:
    """Service for adding watermarks to images"""
    
    def __init__(self):
        settings = get_settings()
        self.text = settings.watermark_text
        self.opacity = int(255 * settings.watermark_opacity)
        self.position = settings.watermark_position
        self.enabled = settings.watermark_enabled
    
    def add_watermark(self, image_bytes: bytes, output_format: str = 'PNG') -> bytes:
        """
        Add diagonal watermark pattern to image
        
        Args:
            image_bytes: Image data as bytes
            output_format: Output format (PNG, JPEG, etc.)
            
        Returns:
            Watermarked image as bytes
        """
        if not self.enabled:
            return image_bytes
            
        try:
            # Open image
            img = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGBA if needed
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            
            # Create watermark overlay
            watermark = Image.new('RGBA', img.size, (0, 0, 0, 0))
            draw = ImageDraw.Draw(watermark)
            
            # Calculate font size for single large watermark (15% of image diagonal)
            diagonal = math.sqrt(img.width**2 + img.height**2)
            font_size = max(30, int(diagonal * 0.15))  # Much larger font size
            
            # Try to use a nice font, fallback to default
            font = None
            try:
                # Try common system fonts
                font_paths = [
                    "/System/Library/Fonts/Helvetica.ttc",  # macOS
                    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",  # Linux bold
                    "C:/Windows/Fonts/Arial.ttf",  # Windows
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  # Linux alternative bold
                ]
                
                for font_path in font_paths:
                    try:
                        font = ImageFont.truetype(font_path, font_size)
                        break
                    except:
                        continue
            except Exception as e:
                logger.warning("Failed to load custom font, using default", error=str(e))
            
            if not font:
                font = ImageFont.load_default()
            
            # Get text dimensions
            bbox = draw.textbbox((0, 0), self.text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            if self.position == "diagonal":
                # Single centered diagonal watermark
                angle = -45  # degrees
                
                # Calculate the actual diagonal space available
                # Account for text rotation to ensure it fits
                available_diagonal = min(img.width, img.height) * 0.8  # Use 80% to ensure padding
                
                # Adjust font size if text would be too large
                max_font_size = int(available_diagonal / len(self.text) * 1.5)
                if font_size > max_font_size:
                    font_size = max_font_size
                    # Reload font with new size
                    try:
                        for font_path in [
                            "/System/Library/Fonts/Helvetica.ttc",
                            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                            "C:/Windows/Fonts/Arial.ttf",
                            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                        ]:
                            try:
                                font = ImageFont.truetype(font_path, font_size)
                                break
                            except:
                                continue
                    except:
                        font = ImageFont.load_default()
                    
                    # Recalculate text dimensions with new font
                    bbox = draw.textbbox((0, 0), self.text, font=font)
                    text_width = bbox[2] - bbox[0]
                    text_height = bbox[3] - bbox[1]
                
                # Draw directly on the watermark layer with rotation
                # Calculate center position
                center_x = img.width // 2
                center_y = img.height // 2
                
                # Create a larger temporary image to ensure text isn't cut off
                # Use 2x the diagonal to have plenty of space
                temp_size = int(diagonal * 2)
                temp_img = Image.new('RGBA', (temp_size, temp_size), (0, 0, 0, 0))
                temp_draw = ImageDraw.Draw(temp_img)
                
                # Center the text in the temporary image
                temp_center = temp_size // 2
                temp_x = temp_center - text_width // 2
                temp_y = temp_center - text_height // 2
                
                # Draw shadow for better visibility
                shadow_offset = max(3, int(font_size * 0.02))
                temp_draw.text(
                    (temp_x + shadow_offset, temp_y + shadow_offset), 
                    self.text, 
                    fill=(0, 0, 0, self.opacity // 2),  # Darker shadow
                    font=font
                )
                
                # Draw main text
                temp_draw.text(
                    (temp_x, temp_y), 
                    self.text, 
                    fill=(255, 255, 255, self.opacity), 
                    font=font
                )
                
                # Rotate the temporary image
                rotated = temp_img.rotate(angle, expand=0)  # Don't expand to keep size consistent
                
                # Calculate position to center the rotated watermark on the main image
                paste_x = center_x - temp_center
                paste_y = center_y - temp_center
                
                # Ensure we don't paste outside image boundaries
                # Crop the rotated image if necessary
                if paste_x < -temp_size//2 or paste_y < -temp_size//2:
                    # Text is too large, scale it down
                    scale_factor = 0.7
                    new_size = (int(rotated.width * scale_factor), int(rotated.height * scale_factor))
                    rotated = rotated.resize(new_size, Image.Resampling.LANCZOS)
                    paste_x = center_x - new_size[0] // 2
                    paste_y = center_y - new_size[1] // 2
                
                # Paste the rotated watermark onto the main watermark layer
                watermark.paste(rotated, (paste_x, paste_y), rotated)
            else:
                # Other positions (bottom-right, center) for future use
                margin = 20
                if self.position == "bottom-right":
                    x = img.width - text_width - margin
                    y = img.height - text_height - margin
                elif self.position == "center":
                    x = (img.width - text_width) // 2
                    y = (img.height - text_height) // 2
                else:
                    x, y = margin, margin
                
                # Add semi-transparent background
                padding = 10
                draw.rectangle(
                    [x-padding, y-padding, x+text_width+padding, y+text_height+padding],
                    fill=(0, 0, 0, self.opacity//2)
                )
                # Add text
                draw.text((x, y), self.text, fill=(255, 255, 255, self.opacity), font=font)
            
            # Composite watermark onto original
            watermarked = Image.alpha_composite(img, watermark)
            
            # Convert back to original mode if needed
            if output_format.upper() == 'JPEG':
                watermarked = watermarked.convert('RGB')
            
            # Save to bytes
            output = io.BytesIO()
            watermarked.save(output, format=output_format.upper())
            return output.getvalue()
            
        except Exception as e:
            logger.error("Failed to add watermark", error=str(e))
            # Return original image on error
            return image_bytes