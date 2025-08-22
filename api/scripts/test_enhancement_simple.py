#!/usr/bin/env python3
"""
Simple test script for enhancement features without authentication
Creates test images and shows example API calls
"""
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json
from datetime import datetime

# Create results directory
RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(exist_ok=True)

# Test session directory
SESSION_DIR = RESULTS_DIR / f"test_images_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
SESSION_DIR.mkdir(exist_ok=True)

print(f"📁 Test images will be saved to: {SESSION_DIR}")


def create_test_images():
    """Create various test images for enhancement testing"""
    
    test_images = []
    
    # 1. Low resolution image for upscaling
    print("\n🎨 Creating test images...")
    
    img = Image.new('RGB', (256, 256), 'white')
    draw = ImageDraw.Draw(img)
    
    # Draw a simple pattern
    colors = ['red', 'green', 'blue', 'yellow']
    for i, color in enumerate(colors):
        x = (i % 2) * 128
        y = (i // 2) * 128
        draw.rectangle([x, y, x + 128, y + 128], fill=color)
    
    draw.text((60, 120), "LOW RES", fill='white')
    
    path = SESSION_DIR / "test_lowres_256x256.png"
    img.save(path)
    test_images.append(path)
    print(f"  ✅ Created: {path.name} (256x256)")
    
    # 2. Simulated old photo for restoration
    img = Image.new('RGB', (640, 480), (220, 200, 180))  # Sepia base
    draw = ImageDraw.Draw(img)
    
    # Add noise and damage
    import random
    pixels = img.load()
    for _ in range(5000):  # Add random noise
        x = random.randint(0, 639)
        y = random.randint(0, 479)
        noise = random.randint(-30, 30)
        r, g, b = pixels[x, y]
        pixels[x, y] = (
            max(0, min(255, r + noise)),
            max(0, min(255, g + noise)),
            max(0, min(255, b + noise))
        )
    
    # Add scratches
    for _ in range(10):
        x1 = random.randint(0, 640)
        y1 = random.randint(0, 480)
        x2 = x1 + random.randint(-50, 50)
        y2 = y1 + random.randint(-50, 50)
        draw.line([(x1, y1), (x2, y2)], fill=(255, 255, 255), width=2)
    
    # Add some text
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30)
    except:
        font = ImageFont.load_default()
    
    draw.text((200, 200), "OLD PHOTO", fill=(100, 80, 60), font=font)
    draw.text((220, 250), "1950", fill=(120, 100, 80), font=font)
    
    path = SESSION_DIR / "test_old_photo_640x480.png"
    img.save(path)
    test_images.append(path)
    print(f"  ✅ Created: {path.name} (640x480) - Simulated old photo")
    
    # 3. Standard image for style transfer
    img = Image.new('RGB', (800, 600), 'white')
    draw = ImageDraw.Draw(img)
    
    # Draw a landscape
    # Sky
    draw.rectangle([0, 0, 800, 300], fill='#87CEEB')
    # Mountains
    draw.polygon([(0, 300), (200, 150), (400, 300)], fill='#8B7355')
    draw.polygon([(300, 300), (500, 100), (700, 300)], fill='#A0826D')
    # Ground
    draw.rectangle([0, 300, 800, 600], fill='#90EE90')
    # Sun
    draw.ellipse([650, 50, 750, 150], fill='#FFD700')
    # Trees
    for x in range(50, 750, 100):
        # Trunk
        draw.rectangle([x-10, 250, x+10, 350], fill='#8B4513')
        # Leaves
        draw.ellipse([x-30, 200, x+30, 280], fill='#228B22')
    
    draw.text((300, 400), "LANDSCAPE", fill='white', font=font)
    
    path = SESSION_DIR / "test_landscape_800x600.png"
    img.save(path)
    test_images.append(path)
    print(f"  ✅ Created: {path.name} (800x600) - Landscape for style transfer")
    
    # 4. Portrait-style image
    img = Image.new('RGB', (512, 768), '#F0E68C')
    draw = ImageDraw.Draw(img)
    
    # Simple portrait placeholder
    # Head
    draw.ellipse([156, 100, 356, 300], fill='#FDBCB4')
    # Eyes
    draw.ellipse([200, 150, 230, 180], fill='white')
    draw.ellipse([282, 150, 312, 180], fill='white')
    draw.ellipse([210, 160, 220, 170], fill='black')
    draw.ellipse([292, 160, 302, 170], fill='black')
    # Mouth
    draw.arc([220, 220, 292, 250], 0, 180, fill='#8B0000', width=3)
    # Body
    draw.rectangle([156, 300, 356, 600], fill='#4169E1')
    
    draw.text((200, 650), "PORTRAIT", fill='black', font=font)
    
    path = SESSION_DIR / "test_portrait_512x768.png"
    img.save(path)
    test_images.append(path)
    print(f"  ✅ Created: {path.name} (512x768) - Portrait for style enhancement")
    
    return test_images


def generate_example_requests(test_images):
    """Generate example API requests for each endpoint"""
    
    examples = {
        "HD Generation": {
            "endpoint": "POST /api/v1/enhancement/generate-hd",
            "description": "Generate HD images from text prompts",
            "request_body": {
                "prompt": "Beautiful mountain landscape with lake at sunset, ultra detailed",
                "width": 2048,
                "height": 2048,
                "model": "bytedance:4@1",
                "style_code": "photorealistic"
            },
            "curl_command": """curl -X POST http://localhost:8000/api/v1/enhancement/generate-hd \\
  -H "Authorization: Bearer YOUR_TOKEN" \\
  -H "Content-Type: application/json" \\
  -d '{"prompt": "Beautiful mountain landscape", "width": 2048, "height": 2048}'"""
        },
        
        "Image Upscaling": {
            "endpoint": "POST /api/v1/enhancement/upscale",
            "description": "Upscale images 2-4x (max 4096x4096)",
            "test_image": str(test_images[0]),
            "form_data": {
                "upscale_factor": 4,
                "output_format": "PNG"
            },
            "curl_command": f"""curl -X POST http://localhost:8000/api/v1/enhancement/upscale \\
  -H "Authorization: Bearer YOUR_TOKEN" \\
  -F "file=@{test_images[0]}" \\
  -F "upscale_factor=4" \\
  -F "output_format=PNG" """
        },
        
        "Photo Restoration": {
            "endpoint": "POST /api/v1/enhancement/restore",
            "description": "Restore old or damaged photos",
            "test_image": str(test_images[1]),
            "form_data": {
                "restoration_type": "old_photo",
                "strength": 0.5,
                "upscale": True,
                "model": "bytedance:4@1"
            },
            "curl_command": f"""curl -X POST http://localhost:8000/api/v1/enhancement/restore \\
  -H "Authorization: Bearer YOUR_TOKEN" \\
  -F "file=@{test_images[1]}" \\
  -F "restoration_type=old_photo" \\
  -F "strength=0.5" \\
  -F "upscale=true" """
        },
        
        "HD Style Enhancement": {
            "endpoint": "POST /api/v1/enhancement/enhance-style-hd",
            "description": "Apply artistic styles at HD resolution",
            "test_image": str(test_images[2]),
            "form_data": {
                "style_code": "watercolor",
                "template_code": "soft",
                "target_width": 2048,
                "target_height": 2048,
                "model": "bytedance:4@1"
            },
            "curl_command": f"""curl -X POST http://localhost:8000/api/v1/enhancement/enhance-style-hd \\
  -H "Authorization: Bearer YOUR_TOKEN" \\
  -F "file=@{test_images[2]}" \\
  -F "style_code=watercolor" \\
  -F "template_code=soft" \\
  -F "target_width=2048" \\
  -F "target_height=2048" """
        },
        
        "Get Capabilities": {
            "endpoint": "GET /api/v1/enhancement/capabilities",
            "description": "Get available enhancement features and user balance",
            "curl_command": """curl -X GET http://localhost:8000/api/v1/enhancement/capabilities \\
  -H "Authorization: Bearer YOUR_TOKEN" """
        }
    }
    
    # Save examples to JSON file
    examples_file = SESSION_DIR / "api_examples.json"
    with open(examples_file, 'w') as f:
        json.dump(examples, f, indent=2, default=str)
    
    print(f"\n📝 API examples saved to: {examples_file}")
    
    return examples


def print_usage_instructions(test_images, examples):
    """Print instructions for using the test images"""
    
    print("\n" + "=" * 60)
    print("📚 USAGE INSTRUCTIONS")
    print("=" * 60)
    
    print("\n1️⃣  First, get an access token:")
    print("   curl -X POST http://localhost:8000/api/v1/auth/login \\")
    print('     -H "Content-Type: application/json" \\')
    print('     -d \'{"email": "test@example.com", "password": "testpass123"}\'')
    
    print("\n2️⃣  Test each endpoint with the provided images:")
    
    for name, example in examples.items():
        if name != "Get Capabilities":
            print(f"\n   📌 {name}:")
            print(f"      Endpoint: {example['endpoint']}")
            if 'test_image' in example:
                print(f"      Test image: {Path(example['test_image']).name}")
            print(f"      Example command:")
            print(f"      {example['curl_command']}")
    
    print("\n3️⃣  Run the full test suite:")
    print(f"   python test_enhancement_endpoints.py --image {test_images[2]}")
    
    print("\n4️⃣  Test specific features:")
    print("   python test_enhancement_endpoints.py --test upscale --image test_lowres_256x256.png")
    print("   python test_enhancement_endpoints.py --test restore --image test_old_photo_640x480.png")
    print("   python test_enhancement_endpoints.py --test style --image test_landscape_800x600.png")
    
    print("\n" + "=" * 60)
    print("💡 TIPS")
    print("=" * 60)
    print("• The RUNWARE_API_KEY must be set in the .env file for endpoints to work")
    print("• Each operation costs points (2-5 points depending on the feature)")
    print("• HD generation and enhancement use the SeedEdit 3.0 model by default")
    print("• Maximum output resolution: 2048x2048 for generation, 4096x4096 for upscaling")
    print(f"• All test images are saved in: {SESSION_DIR}")
    
    print("\n" + "=" * 60)
    print("🎯 RESTORATION TYPES")
    print("=" * 60)
    print("• old_photo: Complete restoration for old/vintage photos (老照片修复)")
    print("• clarity: Enhance sharpness and details (清晰度修复)")
    print("• damage: Repair tears, scratches, and damage (损坏修复)")
    print("• color: Restore faded colors (颜色修复)")
    
    print("\n" + "=" * 60)
    print("🎨 AVAILABLE STYLES")
    print("=" * 60)
    print("• watercolor (soft, vibrant templates)")
    print("• oil-painting (impressionist template)")
    print("• one-line (minimal, outline templates)")
    print("• pencil-sketch")
    print("• digital-art")
    print("• anime")
    print("• photorealistic")
    print("• abstract")


def main():
    """Main test setup"""
    print("\n" + "=" * 60)
    print("🚀 HD ENHANCEMENT TEST SETUP")
    print("=" * 60)
    
    # Create test images
    test_images = create_test_images()
    
    # Generate API examples
    examples = generate_example_requests(test_images)
    
    # Print usage instructions
    print_usage_instructions(test_images, examples)
    
    print("\n✅ Test setup complete!")
    print(f"📁 All files saved to: {SESSION_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()