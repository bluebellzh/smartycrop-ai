#!/usr/bin/env python3
"""
Test script for HD Enhancement API endpoints
Tests HD generation, upscaling, and photo restoration features
"""
import asyncio
import httpx
import sys
import os
import json
from pathlib import Path
from datetime import datetime
from PIL import Image
import io
import base64
from typing import Optional

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
API_ENDPOINT = f"{API_BASE_URL}/api/v1"

# Create results directory
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(exist_ok=True)

# Test session directory with timestamp
SESSION_DIR = RESULTS_DIR / f"enhancement_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
SESSION_DIR.mkdir(exist_ok=True)


class EnhancementTester:
    def __init__(self, access_token: Optional[str] = None):
        self.access_token = access_token
        self.headers = {}
        if access_token:
            self.headers["Authorization"] = f"Bearer {access_token}"
        print(f"📁 Results will be saved to: {SESSION_DIR}")
    
    async def login(self, email: str = "test@example.com", password: str = "testpass123"):
        """Login and get access token"""
        print("\n🔐 Logging in...")
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{API_ENDPOINT}/auth/login",
                json={"email": email, "password": password}
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data["access_token"]
                self.headers["Authorization"] = f"Bearer {self.access_token}"
                print(f"✅ Logged in as {email}")
                return True
            else:
                print(f"❌ Login failed: {response.text}")
                return False
    
    def create_test_image(self, width: int = 512, height: int = 512, 
                         style: str = "modern") -> bytes:
        """Create a test image with different styles"""
        
        img = Image.new('RGB', (width, height), 'white')
        
        from PIL import ImageDraw, ImageFont
        draw = ImageDraw.Draw(img)
        
        # Try to use system font
        try:
            font_size = min(width, height) // 10
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        except:
            font = ImageFont.load_default()
        
        if style == "modern":
            # Modern test pattern
            colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57']
            for i, color in enumerate(colors):
                y = i * height // len(colors)
                draw.rectangle([0, y, width, y + height // len(colors)], fill=color)
            draw.text((width//4, height//2), f"TEST {width}x{height}", fill='white', font=font)
            
        elif style == "old_photo":
            # Simulate old photo
            import random
            # Sepia tone base
            for x in range(0, width, 20):
                for y in range(0, height, 20):
                    gray = random.randint(180, 220)
                    sepia_r = min(255, gray + 40)
                    sepia_g = min(255, gray + 20)
                    sepia_b = max(0, gray - 20)
                    draw.rectangle([x, y, x+20, y+20], fill=(sepia_r, sepia_g, sepia_b))
            
            # Add some "damage"
            for _ in range(10):
                x1, y1 = random.randint(0, width), random.randint(0, height)
                x2, y2 = x1 + random.randint(5, 30), y1 + random.randint(5, 30)
                draw.rectangle([x1, y1, x2, y2], fill=(255, 255, 255))
            
            draw.text((width//4, height//2), "OLD PHOTO", fill='black', font=font)
            
        elif style == "landscape":
            # Simple landscape
            # Sky
            draw.rectangle([0, 0, width, height//2], fill='#87CEEB')
            # Ground
            draw.rectangle([0, height//2, width, height], fill='#90EE90')
            # Sun
            draw.ellipse([width-100, 20, width-20, 100], fill='#FFD700')
            # Mountains
            points = [(0, height//2), (width//3, height//3), (width//2, height//2)]
            draw.polygon(points, fill='#8B7355')
            draw.text((20, 20), "LANDSCAPE TEST", fill='white', font=font)
        
        # Convert to bytes
        img_buffer = io.BytesIO()
        img.save(img_buffer, format='PNG')
        return img_buffer.getvalue()
    
    def save_image(self, image_data: bytes, filename: str):
        """Save image data to file"""
        file_path = SESSION_DIR / filename
        with open(file_path, 'wb') as f:
            f.write(image_data)
        print(f"  💾 Saved: {file_path}")
        
        # Also save image info
        img = Image.open(io.BytesIO(image_data))
        print(f"  📏 Dimensions: {img.size}")
        print(f"  📊 Size: {len(image_data) / 1024:.2f} KB")
        return file_path
    
    async def test_hd_generation(self):
        """Test HD image generation"""
        print("\n🧪 Test 1: HD Image Generation")
        print("=" * 50)
        
        test_cases = [
            {
                "name": "HD Landscape",
                "prompt": "Beautiful mountain landscape with lake, sunrise, ultra detailed, professional photography",
                "width": 2048,
                "height": 2048,
                "style_code": "photorealistic"
            },
            {
                "name": "HD Watercolor",
                "prompt": "Watercolor painting of flowers in garden, soft colors, artistic",
                "width": 1920,
                "height": 1080,
                "style_code": "watercolor",
                "template_code": "soft"
            },
            {
                "name": "HD Portrait",
                "prompt": "Oil painting portrait in classical style, masterpiece",
                "width": 1024,
                "height": 1536,
                "style_code": "oil-painting"
            }
        ]
        
        async with httpx.AsyncClient(timeout=120) as client:
            for i, test in enumerate(test_cases, 1):
                print(f"\n📝 Test Case {i}: {test['name']}")
                
                try:
                    response = await client.post(
                        f"{API_ENDPOINT}/enhancement/generate-hd",
                        json=test,
                        headers=self.headers
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        print(f"✅ Success!")
                        print(f"  Image key: {result.get('image_key')}")
                        print(f"  Dimensions: {result.get('dimensions')}")
                        print(f"  Points used: {result.get('points_used')}")
                        
                        # Download the image if key is provided
                        if result.get('image_key'):
                            await self.download_result(
                                result['image_key'], 
                                f"hd_generation_{i}_{test['name'].replace(' ', '_')}.jpg"
                            )
                    else:
                        print(f"❌ Failed: {response.status_code}")
                        print(f"  Error: {response.text}")
                        
                except Exception as e:
                    print(f"❌ Error: {str(e)}")
    
    async def test_upscaling(self, test_image_path: Optional[str] = None):
        """Test image upscaling"""
        print("\n🧪 Test 2: Image Upscaling")
        print("=" * 50)
        
        # Use provided image or create test image
        if test_image_path and os.path.exists(test_image_path):
            print(f"📷 Using provided image: {test_image_path}")
            with open(test_image_path, 'rb') as f:
                test_image = f.read()
            original_img = Image.open(test_image_path)
        else:
            print("🎨 Creating test image (512x512)")
            test_image = self.create_test_image(512, 512, "modern")
            original_img = Image.open(io.BytesIO(test_image))
        
        print(f"  Original size: {original_img.size}")
        self.save_image(test_image, "upscale_original.png")
        
        test_cases = [
            {"upscale_factor": 2, "output_format": "PNG"},
            {"upscale_factor": 4, "output_format": "JPEG"},
        ]
        
        async with httpx.AsyncClient(timeout=120) as client:
            for i, test in enumerate(test_cases, 1):
                print(f"\n📝 Test Case {i}: {test['upscale_factor']}x upscaling to {test['output_format']}")
                
                try:
                    files = {
                        'file': ('test_image.png', test_image, 'image/png')
                    }
                    data = {
                        'upscale_factor': test['upscale_factor'],
                        'output_format': test['output_format']
                    }
                    
                    response = await client.post(
                        f"{API_ENDPOINT}/enhancement/upscale",
                        files=files,
                        data=data,
                        headers=self.headers
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        print(f"✅ Success!")
                        print(f"  New dimensions: {result.get('dimensions')}")
                        print(f"  Points used: {result.get('points_used')}")
                        
                        # Download the upscaled image
                        if result.get('image_key'):
                            ext = test['output_format'].lower()
                            await self.download_result(
                                result['image_key'],
                                f"upscaled_{test['upscale_factor']}x.{ext}"
                            )
                    else:
                        print(f"❌ Failed: {response.status_code}")
                        print(f"  Error: {response.text}")
                        
                except Exception as e:
                    print(f"❌ Error: {str(e)}")
    
    async def test_restoration(self, test_image_path: Optional[str] = None):
        """Test photo restoration"""
        print("\n🧪 Test 3: Photo Restoration")
        print("=" * 50)
        
        # Use provided image or create old photo simulation
        if test_image_path and os.path.exists(test_image_path):
            print(f"📷 Using provided image: {test_image_path}")
            with open(test_image_path, 'rb') as f:
                test_image = f.read()
        else:
            print("🎨 Creating simulated old photo (640x480)")
            test_image = self.create_test_image(640, 480, "old_photo")
        
        self.save_image(test_image, "restoration_original.png")
        
        test_cases = [
            {
                "name": "Old Photo Restoration",
                "restoration_type": "old_photo",
                "strength": 0.5,
                "upscale": True
            },
            {
                "name": "Clarity Enhancement",
                "restoration_type": "clarity",
                "strength": 0.7,
                "upscale": False
            },
            {
                "name": "Damage Repair",
                "restoration_type": "damage",
                "strength": 0.6,
                "upscale": True
            },
            {
                "name": "Color Restoration",
                "restoration_type": "color",
                "strength": 0.5,
                "upscale": False
            }
        ]
        
        async with httpx.AsyncClient(timeout=120) as client:
            for i, test in enumerate(test_cases, 1):
                print(f"\n📝 Test Case {i}: {test['name']}")
                
                try:
                    files = {
                        'file': ('old_photo.png', test_image, 'image/png')
                    }
                    data = {
                        'restoration_type': test['restoration_type'],
                        'strength': test['strength'],
                        'upscale': test['upscale'],
                        'model': 'bytedance:4@1'
                    }
                    
                    response = await client.post(
                        f"{API_ENDPOINT}/enhancement/restore",
                        files=files,
                        data=data,
                        headers=self.headers
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        print(f"✅ Success!")
                        print(f"  Restoration type: {result.get('restoration_type')}")
                        print(f"  New dimensions: {result.get('dimensions')}")
                        print(f"  Points used: {result.get('points_used')}")
                        
                        # Download restored image
                        if result.get('image_key'):
                            await self.download_result(
                                result['image_key'],
                                f"restored_{test['restoration_type']}_{'upscaled' if test['upscale'] else 'original'}.png"
                            )
                    else:
                        print(f"❌ Failed: {response.status_code}")
                        print(f"  Error: {response.text}")
                        
                except Exception as e:
                    print(f"❌ Error: {str(e)}")
    
    async def test_style_enhancement(self, test_image_path: Optional[str] = None):
        """Test HD style enhancement"""
        print("\n🧪 Test 4: HD Style Enhancement")
        print("=" * 50)
        
        # Use provided image or create test image
        if test_image_path and os.path.exists(test_image_path):
            print(f"📷 Using provided image: {test_image_path}")
            with open(test_image_path, 'rb') as f:
                test_image = f.read()
        else:
            print("🎨 Creating test landscape (800x600)")
            test_image = self.create_test_image(800, 600, "landscape")
        
        self.save_image(test_image, "style_original.png")
        
        test_cases = [
            {
                "name": "HD Watercolor Soft",
                "style_code": "watercolor",
                "template_code": "soft",
                "target_width": 2048,
                "target_height": 2048
            },
            {
                "name": "HD Oil Painting",
                "style_code": "oil-painting",
                "template_code": None,
                "target_width": 1920,
                "target_height": 1080
            },
            {
                "name": "HD One-Line Art",
                "style_code": "one-line",
                "template_code": "minimal",
                "target_width": 1536,
                "target_height": 1536
            }
        ]
        
        async with httpx.AsyncClient(timeout=120) as client:
            for i, test in enumerate(test_cases, 1):
                print(f"\n📝 Test Case {i}: {test['name']}")
                
                try:
                    files = {
                        'file': ('test_image.png', test_image, 'image/png')
                    }
                    data = {
                        'style_code': test['style_code'],
                        'target_width': test['target_width'],
                        'target_height': test['target_height'],
                        'model': 'bytedance:4@1'
                    }
                    if test['template_code']:
                        data['template_code'] = test['template_code']
                    
                    response = await client.post(
                        f"{API_ENDPOINT}/enhancement/enhance-style-hd",
                        files=files,
                        data=data,
                        headers=self.headers
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        print(f"✅ Success!")
                        print(f"  Style: {result.get('style')}")
                        print(f"  Template: {result.get('template')}")
                        print(f"  Dimensions: {result.get('dimensions')}")
                        print(f"  Points used: {result.get('points_used')}")
                        
                        # Download enhanced image
                        if result.get('image_key'):
                            style_name = f"{test['style_code']}_{test['template_code'] or 'default'}"
                            await self.download_result(
                                result['image_key'],
                                f"style_enhanced_{style_name}_{test['target_width']}x{test['target_height']}.jpg"
                            )
                    else:
                        print(f"❌ Failed: {response.status_code}")
                        print(f"  Error: {response.text}")
                        
                except Exception as e:
                    print(f"❌ Error: {str(e)}")
    
    async def test_capabilities(self):
        """Test capabilities endpoint"""
        print("\n🧪 Test 5: Get Enhancement Capabilities")
        print("=" * 50)
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{API_ENDPOINT}/enhancement/capabilities",
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    capabilities = response.json()
                    print("✅ Capabilities retrieved successfully!")
                    print(json.dumps(capabilities, indent=2))
                    
                    # Save capabilities to file
                    with open(SESSION_DIR / "capabilities.json", 'w') as f:
                        json.dump(capabilities, f, indent=2)
                    print(f"\n💾 Saved to: {SESSION_DIR}/capabilities.json")
                else:
                    print(f"❌ Failed: {response.status_code}")
                    print(f"  Error: {response.text}")
                    
            except Exception as e:
                print(f"❌ Error: {str(e)}")
    
    async def download_result(self, image_key: str, filename: str):
        """Download result image from storage"""
        # This would normally download from S3/storage
        # For now, we'll just note the key
        print(f"  🔗 Image key: {image_key}")
        print(f"  📝 Would save as: {filename}")
        
        # If you have a download endpoint, uncomment:
        # async with httpx.AsyncClient() as client:
        #     response = await client.get(
        #         f"{API_ENDPOINT}/storage/download/{image_key}",
        #         headers=self.headers
        #     )
        #     if response.status_code == 200:
        #         self.save_image(response.content, filename)
    
    async def run_all_tests(self, test_image_path: Optional[str] = None):
        """Run all enhancement tests"""
        print("\n" + "=" * 60)
        print("🚀 HD ENHANCEMENT API TEST SUITE")
        print("=" * 60)
        
        # Login first
        if not self.access_token:
            success = await self.login()
            if not success:
                print("⚠️  Running tests without authentication")
        
        # Run tests
        await self.test_capabilities()
        await self.test_hd_generation()
        await self.test_upscaling(test_image_path)
        await self.test_restoration(test_image_path)
        await self.test_style_enhancement(test_image_path)
        
        print("\n" + "=" * 60)
        print("✅ TEST SUITE COMPLETED")
        print(f"📁 Results saved to: {SESSION_DIR}")
        print("=" * 60)


async def main():
    """Main test runner"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Test HD Enhancement API endpoints')
    parser.add_argument('--image', '-i', type=str, help='Path to test image file')
    parser.add_argument('--token', '-t', type=str, help='Access token for authentication')
    parser.add_argument('--email', '-e', type=str, default='test@example.com', help='Email for login')
    parser.add_argument('--password', '-p', type=str, default='testpass123', help='Password for login')
    parser.add_argument('--test', type=str, choices=['all', 'hd', 'upscale', 'restore', 'style', 'capabilities'],
                       default='all', help='Specific test to run')
    
    args = parser.parse_args()
    
    # Create tester
    tester = EnhancementTester(access_token=args.token)
    
    # If no token provided, try to login
    if not args.token:
        await tester.login(args.email, args.password)
    
    # Run specific test or all tests
    if args.test == 'all':
        await tester.run_all_tests(args.image)
    elif args.test == 'hd':
        await tester.test_hd_generation()
    elif args.test == 'upscale':
        await tester.test_upscaling(args.image)
    elif args.test == 'restore':
        await tester.test_restoration(args.image)
    elif args.test == 'style':
        await tester.test_style_enhancement(args.image)
    elif args.test == 'capabilities':
        await tester.test_capabilities()


if __name__ == "__main__":
    asyncio.run(main())