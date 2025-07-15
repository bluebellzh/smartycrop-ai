#!/usr/bin/env python3
"""
Real Virtual Try-On Processing Module using Hugging Face API
"""
import os
import logging
import requests
from pathlib import Path
from typing import Optional, Dict, Any
import json
import base64
import io
from PIL import Image

logger = logging.getLogger(__name__)

class RealVirtualTryOnProcessor:
    """Real virtual try-on processor using Hugging Face API"""
    
    def __init__(self):
        self.api_token = os.environ.get('HUGGINGFACE_API_TOKEN')
        self.model_id = "yisol/IDM-VTON"
        self.api_url = f"https://api-inference.huggingface.co/models/{self.model_id}"
        self.gradio_url = "https://yisol-idm-vton.hf.space/api/predict"
        
    def process_tryon_api(self, person_image_path: str, clothing_image_path: str, output_path: str) -> bool:
        """
        Process virtual try-on using Hugging Face Inference API
        """
        try:
            if not self.api_token:
                logger.warning("HUGGINGFACE_API_TOKEN not found. Using gradio endpoint instead.")
                return self._process_with_gradio(person_image_path, clothing_image_path, output_path)
            
            headers = {"Authorization": f"Bearer {self.api_token}"}
            
            # Prepare the images
            with open(person_image_path, "rb") as f:
                person_img = f.read()
            with open(clothing_image_path, "rb") as f:
                clothing_img = f.read()
            
            # Prepare the payload
            files = {
                "person": person_img,
                "garment": clothing_img
            }
            
            # Make the API request
            response = requests.post(self.api_url, headers=headers, files=files)
            
            if response.status_code == 200:
                # Save the result
                with open(output_path, "wb") as f:
                    f.write(response.content)
                logger.info(f"Virtual try-on result saved to: {output_path}")
                return True
            else:
                logger.error(f"API request failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Virtual try-on API processing failed: {e}")
            return False
    
    def _process_with_gradio(self, person_image_path: str, clothing_image_path: str, output_path: str) -> bool:
        """
        Process virtual try-on using Gradio API endpoint
        """
        try:
            # Convert images to base64
            person_b64 = self._image_to_base64(person_image_path)
            clothing_b64 = self._image_to_base64(clothing_image_path)
            
            # Prepare the payload for Gradio
            payload = {
                "data": [
                    person_b64,  # person image
                    clothing_b64,  # garment image
                    "Virtual Try-On",  # description
                    True,  # is_checked
                    True,  # is_checked_crop
                    0,  # denoising_steps
                    42  # seed
                ]
            }
            
            # Make the request to Gradio API
            response = requests.post(self.gradio_url, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if "data" in result and len(result["data"]) > 0:
                    # Extract the result image
                    result_image_b64 = result["data"][0]
                    
                    # Convert back to image and save
                    result_image = self._base64_to_image(result_image_b64)
                    result_image.save(output_path)
                    
                    logger.info(f"Virtual try-on result saved to: {output_path}")
                    return True
                else:
                    logger.error("No result data received from Gradio API")
                    return False
            else:
                logger.error(f"Gradio API request failed: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Virtual try-on Gradio processing failed: {e}")
            return False
    
    def _image_to_base64(self, image_path: str) -> str:
        """Convert image to base64 string"""
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    
    def _base64_to_image(self, base64_string: str) -> Image.Image:
        """Convert base64 string to PIL Image"""
        image_data = base64.b64decode(base64_string)
        return Image.open(io.BytesIO(image_data))
    
    def process_tryon_simple(self, person_image_path: str, clothing_image_path: str, output_path: str) -> bool:
        """
        Simple virtual try-on processing using available methods
        """
        # Try API first, then fallback to gradio
        success = self.process_tryon_api(person_image_path, clothing_image_path, output_path)
        
        if not success:
            logger.info("API method failed, trying gradio endpoint...")
            success = self._process_with_gradio(person_image_path, clothing_image_path, output_path)
        
        if not success:
            logger.info("All methods failed, using fallback simple overlay...")
            success = self._simple_overlay_fallback(person_image_path, clothing_image_path, output_path)
        
        return success
    
    def _simple_overlay_fallback(self, person_image_path: str, clothing_image_path: str, output_path: str) -> bool:
        """
        Simple fallback overlay method
        """
        try:
            # Load images
            person_img = Image.open(person_image_path).convert('RGBA')
            clothing_img = Image.open(clothing_image_path).convert('RGBA')
            
            # Resize clothing to fit person (simple scaling)
            clothing_width = int(person_img.width * 0.6)
            clothing_height = int(clothing_img.height * (clothing_width / clothing_img.width))
            clothing_img = clothing_img.resize((clothing_width, clothing_height), Image.Resampling.LANCZOS)
            
            # Position clothing on person (center-top)
            x = int(person_img.width * 0.5 - clothing_width / 2)
            y = int(person_img.height * 0.25)
            
            # Create composite
            result = person_img.copy()
            result.paste(clothing_img, (x, y), clothing_img)
            
            # Save result
            result.save(output_path, 'PNG')
            logger.info(f"Fallback overlay result saved to: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Fallback overlay failed: {e}")
            return False

# Alternative implementation using requests for different endpoints
class HuggingFaceVirtualTryOn:
    """Alternative implementation using various Hugging Face endpoints"""
    
    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token or os.environ.get('HUGGINGFACE_API_TOKEN')
        self.headers = {"Authorization": f"Bearer {self.api_token}"} if self.api_token else {}
    
    def try_on_with_space(self, person_image: str, garment_image: str) -> Optional[bytes]:
        """
        Use Hugging Face Spaces API for virtual try-on
        """
        try:
            # This would use the gradio_client library
            # pip install gradio_client
            from gradio_client import Client
            
            client = Client("https://huggingface.co/spaces/yisol/IDM-VTON")
            result = client.predict(
                person_image,
                garment_image,
                api_name="/predict"
            )
            
            return result
            
        except ImportError:
            logger.warning("gradio_client not installed. Install with: pip install gradio_client")
            return None
        except Exception as e:
            logger.error(f"Space API failed: {e}")
            return None
    
    def query_inference_api(self, person_image: str, garment_image: str) -> Optional[bytes]:
        """
        Query Hugging Face Inference API
        """
        try:
            API_URL = "https://api-inference.huggingface.co/models/yisol/IDM-VTON"
            
            # Prepare files
            files = {
                "person": open(person_image, "rb"),
                "garment": open(garment_image, "rb")
            }
            
            response = requests.post(API_URL, headers=self.headers, files=files)
            
            if response.status_code == 200:
                return response.content
            else:
                logger.error(f"Inference API failed: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Inference API query failed: {e}")
            return None