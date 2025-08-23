#!/usr/bin/env python3
"""
Test upscaling feature with one-line template preview image
"""
import asyncio
import sys
import os
from pathlib import Path
from PIL import Image
import io
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from app.services.image_enhancement_service import ImageEnhancementService

# Setup paths
INPUT_IMAGE = Path("/Users/haiyanzhang/dev/iconExtractor/api/static/styles/templates/one-line/detailed/preview.jpg")
RESULTS_DIR = Path("results/upscale_test")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Test session directory
SESSION_DIR = RESULTS_DIR / f"oneline_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
SESSION_DIR.mkdir(exist_ok=True)


async def test_upscale_oneline():
    """Test upscaling the one-line detailed preview image"""
    
    print("\n" + "=" * 60)
    print("🔬 UPSCALE TEST: One-Line Detailed Template")
    print("=" * 60)
    
    # Check if input image exists
    if not INPUT_IMAGE.exists():
        print(f"❌ Image not found: {INPUT_IMAGE}")
        return
    
    # Load the image
    print(f"\n📷 Loading image: {INPUT_IMAGE}")
    with open(INPUT_IMAGE, 'rb') as f:
        image_data = f.read()
    
    # Analyze original image
    original_img = Image.open(io.BytesIO(image_data))
    print(f"📏 Original dimensions: {original_img.size}")
    print(f"📊 Original size: {len(image_data) / 1024:.2f} KB")
    
    # Save original for comparison
    original_path = SESSION_DIR / "original.jpg"
    with open(original_path, 'wb') as f:
        f.write(image_data)
    print(f"💾 Original saved to: {original_path}")
    
    # Test different upscale factors
    test_cases = [
        {"factor": 2, "format": "PNG", "description": "2x upscale to PNG"},
        {"factor": 3, "format": "JPEG", "description": "3x upscale to JPEG"},
        {"factor": 4, "format": "PNG", "description": "4x upscale to PNG (maximum)"},
    ]
    
    for test in test_cases:
        print(f"\n{'=' * 50}")
        print(f"🧪 Test: {test['description']}")
        print(f"{'=' * 50}")
        
        print(f"⚙️  Upscale factor: {test['factor']}x")
        print(f"📄 Output format: {test['format']}")
        
        # Calculate expected dimensions
        expected_width = original_img.size[0] * test['factor']
        expected_height = original_img.size[1] * test['factor']
        
        # Check if it exceeds 4096x4096 limit
        if expected_width > 4096 or expected_height > 4096:
            max_factor = min(4096 / original_img.size[0], 4096 / original_img.size[1])
            print(f"⚠️  Expected size {expected_width}x{expected_height} exceeds limit")
            print(f"   Will be auto-resized to fit within 4096x4096")
            print(f"   Maximum factor for this image: {max_factor:.2f}x")
        else:
            print(f"📐 Expected dimensions: {expected_width}x{expected_height}")
        
        print(f"\n🚀 Starting upscaling...")
        
        try:
            # Perform upscaling
            result = await ImageEnhancementService.upscale_image(
                image_data=image_data,
                upscale_factor=test['factor'],
                output_format=test['format']
            )
            
            if result.success:
                print(f"✅ Upscaling successful!")
                
                # Analyze result
                result_img = Image.open(io.BytesIO(result.image_data))
                print(f"📏 Result dimensions: {result_img.size}")
                print(f"📊 Result size: {len(result.image_data) / 1024:.2f} KB")
                
                # Calculate actual upscale achieved
                actual_factor_w = result_img.size[0] / original_img.size[0]
                actual_factor_h = result_img.size[1] / original_img.size[1]
                print(f"🔍 Actual upscale: {actual_factor_w:.2f}x width, {actual_factor_h:.2f}x height")
                
                # Save result
                ext = test['format'].lower()
                filename = f"upscaled_{test['factor']}x.{ext}"
                result_path = SESSION_DIR / filename
                with open(result_path, 'wb') as f:
                    f.write(result.image_data)
                print(f"💾 Saved to: {result_path}")
                
                # Additional metadata
                if result.metadata:
                    print(f"📋 Metadata: {result.metadata}")
                if result.cost:
                    print(f"💰 API Cost: ${result.cost}")
                
            else:
                print(f"❌ Upscaling failed: {result.error}")
                
        except Exception as e:
            print(f"❌ Error during upscaling: {str(e)}")
    
    # Create comparison summary
    print(f"\n{'=' * 60}")
    print("📊 UPSCALING SUMMARY")
    print(f"{'=' * 60}")
    
    print(f"\n📁 All results saved to: {SESSION_DIR}")
    
    # List all files created
    files = list(SESSION_DIR.glob("*"))
    print(f"\n📂 Files created:")
    for file in sorted(files):
        size_kb = file.stat().st_size / 1024
        # Get image dimensions if it's an image
        try:
            img = Image.open(file)
            print(f"  • {file.name}: {img.size[0]}x{img.size[1]} ({size_kb:.2f} KB)")
        except:
            print(f"  • {file.name}: ({size_kb:.2f} KB)")
    
    print("\n✨ Test complete!")
    
    # Create a side-by-side comparison image (optional)
    try:
        print("\n🎨 Creating comparison image...")
        create_comparison(SESSION_DIR)
    except Exception as e:
        print(f"⚠️  Could not create comparison: {str(e)}")


def create_comparison(session_dir: Path):
    """Create a side-by-side comparison of all upscaled versions"""
    
    # Load all images
    images = []
    labels = []
    
    # Original
    original = Image.open(session_dir / "original.jpg")
    images.append(original)
    labels.append(f"Original\n{original.size[0]}x{original.size[1]}")
    
    # Upscaled versions
    for factor in [2, 3, 4]:
        for ext in ["png", "jpeg", "jpg"]:
            path = session_dir / f"upscaled_{factor}x.{ext}"
            if path.exists():
                img = Image.open(path)
                images.append(img)
                labels.append(f"{factor}x Upscale\n{img.size[0]}x{img.size[1]}")
                break
    
    if len(images) > 1:
        # Create comparison grid
        from PIL import ImageDraw, ImageFont
        
        # Calculate grid layout
        grid_cols = min(len(images), 2)
        grid_rows = (len(images) + grid_cols - 1) // grid_cols
        
        # Resize all images to same height for comparison
        target_height = 400
        resized_images = []
        for img in images:
            ratio = target_height / img.size[1]
            new_width = int(img.size[0] * ratio)
            resized = img.resize((new_width, target_height), Image.Resampling.LANCZOS)
            resized_images.append(resized)
        
        # Calculate canvas size
        max_width = max(img.size[0] for img in resized_images)
        canvas_width = max_width * grid_cols + 20 * (grid_cols + 1)
        canvas_height = target_height * grid_rows + 60 * grid_rows + 20
        
        # Create canvas
        canvas = Image.new('RGB', (canvas_width, canvas_height), 'white')
        draw = ImageDraw.Draw(canvas)
        
        # Try to load font
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
        except:
            font = ImageFont.load_default()
        
        # Place images
        for i, (img, label) in enumerate(zip(resized_images, labels)):
            col = i % grid_cols
            row = i // grid_cols
            
            x = 20 + col * (max_width + 20)
            y = 20 + row * (target_height + 60)
            
            # Paste image
            canvas.paste(img, (x, y))
            
            # Add label
            text_x = x + img.size[0] // 2
            text_y = y + target_height + 10
            
            # Draw text with background
            lines = label.split('\n')
            for j, line in enumerate(lines):
                draw.text((text_x, text_y + j * 20), line, fill='black', font=font, anchor='mt')
        
        # Save comparison
        comparison_path = session_dir / "comparison.jpg"
        canvas.save(comparison_path, quality=90)
        print(f"✅ Comparison saved to: {comparison_path}")


async def main():
    """Main function"""
    print("\n🚀 Starting One-Line Template Upscale Test")
    print(f"📍 Input: {INPUT_IMAGE}")
    
    # Check if RUNWARE_API_KEY is set
    if not os.getenv("RUNWARE_API_KEY"):
        print("\n⚠️  WARNING: RUNWARE_API_KEY not set in environment")
        print("   The API calls will fail without a valid key.")
        print("   Add RUNWARE_API_KEY to your .env file to enable upscaling.")
        
        # Still run to show what would happen
        response = input("\n❓ Continue anyway? (y/n): ")
        if response.lower() != 'y':
            print("❌ Test cancelled")
            return
    
    await test_upscale_oneline()


if __name__ == "__main__":
    asyncio.run(main())