#!/usr/bin/env python3
from PIL import Image, ImageDraw

# Create a test portrait
img = Image.new('RGB', (400, 600), color='lightblue')
draw = ImageDraw.Draw(img)

# Draw face
draw.ellipse([150, 100, 250, 250], fill='peachpuff', outline='black')
draw.ellipse([170, 140, 190, 160], fill='black')  # left eye
draw.ellipse([210, 140, 230, 160], fill='black')  # right eye
draw.arc([180, 190, 220, 210], 0, 180, fill='red', width=2)  # mouth

# Draw body
draw.rectangle([100, 250, 300, 600], fill='darkgreen', outline='black')

img.save('test_portrait.jpg', quality=95)
print("Created test_portrait.jpg")