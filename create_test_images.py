#!/usr/bin/env python3
"""
Create test images for virtual try-on demo
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_person_image():
    """Create a simple person silhouette"""
    img = Image.new('RGB', (300, 500), 'white')
    draw = ImageDraw.Draw(img)
    
    # Draw person silhouette
    # Head
    draw.ellipse([125, 50, 175, 100], fill='#FFD6CC')
    
    # Body
    draw.rectangle([140, 100, 160, 200], fill='#87CEEB')  # Light blue shirt
    
    # Arms
    draw.rectangle([120, 120, 140, 180], fill='#FFD6CC')  # Left arm
    draw.rectangle([160, 120, 180, 180], fill='#FFD6CC')  # Right arm
    
    # Legs
    draw.rectangle([145, 200, 155, 350], fill='#4169E1')  # Blue pants
    
    # Feet
    draw.rectangle([135, 350, 165, 370], fill='#8B4513')  # Brown shoes
    
    # Add text
    try:
        font = ImageFont.truetype("Arial.ttf", 16)
    except:
        font = ImageFont.load_default()
    
    draw.text((100, 400), "Test Person", fill='black', font=font)
    
    return img

def create_clothing_items():
    """Create clothing item images"""
    items = {}
    
    # Top (shirt)
    top = Image.new('RGBA', (200, 150), (255, 255, 255, 0))
    draw = ImageDraw.Draw(top)
    draw.rectangle([50, 30, 150, 120], fill='#FF6B6B')
    draw.text((80, 60), "Red Shirt", fill='white')
    items['top'] = top
    
    # Bottom (pants)
    bottom = Image.new('RGBA', (200, 200), (255, 255, 255, 0))
    draw = ImageDraw.Draw(bottom)
    draw.rectangle([70, 20, 130, 180], fill='#4ECDC4')
    draw.text((80, 90), "Cyan Pants", fill='white')
    items['bottom'] = bottom
    
    # Shoes
    shoes = Image.new('RGBA', (200, 100), (255, 255, 255, 0))
    draw = ImageDraw.Draw(shoes)
    draw.rectangle([50, 40, 150, 80], fill='#45B7D1')
    draw.text((80, 55), "Blue Shoes", fill='white')
    items['shoes'] = shoes
    
    # Hat
    hat = Image.new('RGBA', (200, 100), (255, 255, 255, 0))
    draw = ImageDraw.Draw(hat)
    draw.rectangle([60, 30, 140, 70], fill='#96CEB4')
    draw.text((85, 45), "Green Hat", fill='white')
    items['hat'] = hat
    
    return items

def main():
    """Create test images"""
    output_dir = "test_images"
    os.makedirs(output_dir, exist_ok=True)
    
    # Create person image
    person_img = create_person_image()
    person_img.save(f"{output_dir}/person.png")
    print(f"Created person image: {output_dir}/person.png")
    
    # Create clothing items
    clothing_items = create_clothing_items()
    for category, img in clothing_items.items():
        path = f"{output_dir}/{category}.png"
        img.save(path)
        print(f"Created {category} image: {path}")
    
    print(f"\nTest images created in '{output_dir}' directory")
    print("You can now use these images to test the virtual try-on feature!")

if __name__ == "__main__":
    main()