#!/usr/bin/env python3
"""
Create a 4x4 UI icons grid demo image for the icon extraction feature.
This will create modern, flat-style UI icons with a similar aesthetic to the emoji grid.
"""

from PIL import Image, ImageDraw, ImageFont
import os

# Create output directory if it doesn't exist
output_dir = "smartcrop-web/public/images/demo-grids"
os.makedirs(output_dir, exist_ok=True)

# Grid settings
GRID_SIZE = 4
ICON_SIZE = 250
PADDING = 0
TOTAL_SIZE = GRID_SIZE * ICON_SIZE

# Create the main image
img = Image.new('RGB', (TOTAL_SIZE, TOTAL_SIZE), 'white')
draw = ImageDraw.Draw(img)

# Define background colors for each icon (modern, vibrant palette)
backgrounds = [
    '#FF6B6B',  # Red
    '#4ECDC4',  # Teal
    '#45B7D1',  # Blue
    '#F7DC6F',  # Yellow
    '#BB8FCE',  # Purple
    '#85C1F2',  # Light Blue
    '#F8B500',  # Orange
    '#52C41A',  # Green
    '#FA8072',  # Salmon
    '#40E0D0',  # Turquoise
    '#FF69B4',  # Hot Pink
    '#98D8C8',  # Mint
    '#FFB6C1',  # Light Pink
    '#87CEEB',  # Sky Blue
    '#DDA0DD',  # Plum
    '#F0E68C',  # Khaki
]

# Simple UI icon shapes (using basic geometric shapes)
def draw_home_icon(draw, x, y, size, color):
    """Draw a simple home icon"""
    # House shape
    points = [
        (x + size//2, y + size//4),  # Top
        (x + size//4, y + size//2),  # Left
        (x + 3*size//4, y + size//2),  # Right
    ]
    draw.polygon(points, fill=color)
    # House base
    draw.rectangle([x + size//3, y + size//2, x + 2*size//3, y + 3*size//4], fill=color)

def draw_search_icon(draw, x, y, size, color):
    """Draw a simple search icon"""
    # Circle
    draw.ellipse([x + size//3, y + size//4, x + 2*size//3, y + size//2 + size//8], 
                 outline=color, width=size//15)
    # Handle
    draw.line([x + 2*size//3 - size//20, y + size//2, x + 2*size//3 + size//8, y + 2*size//3], 
              fill=color, width=size//15)

def draw_settings_icon(draw, x, y, size, color):
    """Draw a simple settings/gear icon"""
    # Center circle
    draw.ellipse([x + 2*size//5, y + 2*size//5, x + 3*size//5, y + 3*size//5], fill=color)
    # Teeth
    for angle in range(0, 360, 45):
        import math
        rad = math.radians(angle)
        cx, cy = x + size//2, y + size//2
        x1 = cx + size//4 * math.cos(rad)
        y1 = cy + size//4 * math.sin(rad)
        draw.rectangle([x1-size//20, y1-size//20, x1+size//20, y1+size//20], fill=color)

def draw_heart_icon(draw, x, y, size, color):
    """Draw a simple heart icon"""
    # Simplified heart using circles and polygon
    draw.ellipse([x + size//3, y + size//3, x + size//2, y + size//2], fill=color)
    draw.ellipse([x + size//2, y + size//3, x + 2*size//3, y + size//2], fill=color)
    points = [
        (x + size//3, y + 2*size//5),
        (x + size//2, y + 2*size//3),
        (x + 2*size//3, y + 2*size//5)
    ]
    draw.polygon(points, fill=color)

def draw_star_icon(draw, x, y, size, color):
    """Draw a simple star icon"""
    import math
    cx, cy = x + size//2, y + size//2
    points = []
    for i in range(10):
        angle = math.radians(i * 36 - 90)
        if i % 2 == 0:
            r = size//3
        else:
            r = size//6
        px = cx + r * math.cos(angle)
        py = cy + r * math.sin(angle)
        points.append((px, py))
    draw.polygon(points, fill=color)

def draw_mail_icon(draw, x, y, size, color):
    """Draw a simple mail icon"""
    # Envelope
    draw.rectangle([x + size//4, y + size//3, x + 3*size//4, y + 2*size//3], outline=color, width=size//20)
    # Flap
    points = [
        (x + size//4, y + size//3),
        (x + size//2, y + size//2),
        (x + 3*size//4, y + size//3)
    ]
    draw.polygon(points, outline=color, width=size//20)

def draw_camera_icon(draw, x, y, size, color):
    """Draw a simple camera icon"""
    # Body
    draw.rectangle([x + size//4, y + 2*size//5, x + 3*size//4, y + 2*size//3], fill=color)
    # Lens
    draw.ellipse([x + 2*size//5, y + 9*size//20, x + 3*size//5, y + 13*size//20], 
                 outline='white', width=size//20)
    # Flash
    draw.rectangle([x + size//3, y + size//3, x + 2*size//5, y + 2*size//5], fill=color)

def draw_download_icon(draw, x, y, size, color):
    """Draw a simple download icon"""
    # Arrow down
    draw.rectangle([x + 9*size//20, y + size//4, x + 11*size//20, y + size//2], fill=color)
    # Arrow head
    points = [
        (x + size//3, y + size//2),
        (x + size//2, y + 2*size//3),
        (x + 2*size//3, y + size//2)
    ]
    draw.polygon(points, fill=color)
    # Base line
    draw.rectangle([x + size//3, y + 2*size//3, x + 2*size//3, y + 3*size//4], fill=color)

def draw_user_icon(draw, x, y, size, color):
    """Draw a simple user icon"""
    # Head
    draw.ellipse([x + 2*size//5, y + size//4, x + 3*size//5, y + 2*size//5], fill=color)
    # Body
    draw.ellipse([x + size//3, y + size//2, x + 2*size//3, y + 3*size//4], fill=color)

def draw_chat_icon(draw, x, y, size, color):
    """Draw a simple chat bubble icon"""
    # Bubble
    draw.ellipse([x + size//4, y + size//3, x + 3*size//4, y + 2*size//3], fill=color)
    # Tail
    points = [
        (x + size//3, y + 3*size//5),
        (x + size//4, y + 3*size//4),
        (x + 2*size//5, y + 3*size//5)
    ]
    draw.polygon(points, fill=color)

def draw_bell_icon(draw, x, y, size, color):
    """Draw a simple bell icon"""
    # Bell body
    draw.ellipse([x + size//3, y + 2*size//5, x + 2*size//3, y + 2*size//3], fill=color)
    draw.rectangle([x + size//3, y + size//2, x + 2*size//3, y + 3*size//5], fill=color)
    # Top
    draw.ellipse([x + 9*size//20, y + size//3, x + 11*size//20, y + 2*size//5], fill=color)

def draw_lock_icon(draw, x, y, size, color):
    """Draw a simple lock icon"""
    # Body
    draw.rectangle([x + size//3, y + size//2, x + 2*size//3, y + 3*size//4], fill=color)
    # Shackle
    draw.arc([x + 2*size//5, y + size//3, x + 3*size//5, y + size//2], 
             start=180, end=0, fill=color, width=size//20)

def draw_cloud_icon(draw, x, y, size, color):
    """Draw a simple cloud icon"""
    # Cloud shape using circles
    draw.ellipse([x + size//4, y + size//2, x + size//2, y + 2*size//3], fill=color)
    draw.ellipse([x + 2*size//5, y + 2*size//5, x + 3*size//5, y + 3*size//5], fill=color)
    draw.ellipse([x + size//2, y + 9*size//20, x + 3*size//4, y + 2*size//3], fill=color)

def draw_trash_icon(draw, x, y, size, color):
    """Draw a simple trash icon"""
    # Lid
    draw.rectangle([x + size//3, y + size//3, x + 2*size//3, y + 2*size//5], fill=color)
    # Body
    draw.rectangle([x + 2*size//5, y + 2*size//5, x + 3*size//5, y + 3*size//4], fill=color)
    # Lines
    for i in range(3):
        x_pos = x + 2*size//5 + i*size//15 + size//30
        draw.line([x_pos, y + size//2, x_pos, y + 2*size//3], fill='white', width=size//30)

def draw_play_icon(draw, x, y, size, color):
    """Draw a simple play icon"""
    points = [
        (x + size//3, y + size//3),
        (x + size//3, y + 2*size//3),
        (x + 2*size//3, y + size//2)
    ]
    draw.polygon(points, fill=color)

def draw_bookmark_icon(draw, x, y, size, color):
    """Draw a simple bookmark icon"""
    points = [
        (x + size//3, y + size//4),
        (x + size//3, y + 3*size//4),
        (x + size//2, y + 2*size//3),
        (x + 2*size//3, y + 3*size//4),
        (x + 2*size//3, y + size//4)
    ]
    draw.polygon(points, fill=color)

# Icon drawing functions
icon_functions = [
    draw_home_icon, draw_search_icon, draw_settings_icon, draw_heart_icon,
    draw_star_icon, draw_mail_icon, draw_camera_icon, draw_download_icon,
    draw_user_icon, draw_chat_icon, draw_bell_icon, draw_lock_icon,
    draw_cloud_icon, draw_trash_icon, draw_play_icon, draw_bookmark_icon
]

# Draw the grid
for i in range(GRID_SIZE):
    for j in range(GRID_SIZE):
        x = j * ICON_SIZE
        y = i * ICON_SIZE
        
        # Draw background square
        bg_color = backgrounds[i * GRID_SIZE + j]
        draw.rectangle([x, y, x + ICON_SIZE, y + ICON_SIZE], fill=bg_color)
        
        # Draw rounded corners effect
        corner_size = 30
        # Create a rounded rectangle effect
        overlay = Image.new('RGBA', (ICON_SIZE, ICON_SIZE), (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        
        # Draw icon background with rounded corners
        icon_bg_size = ICON_SIZE - 40
        icon_x = 20
        icon_y = 20
        
        # Simple rounded rectangle using rectangles and ellipses
        overlay_draw.rectangle([icon_x + corner_size, icon_y, 
                               icon_x + icon_bg_size - corner_size, icon_y + icon_bg_size], 
                               fill=(255, 255, 255, 230))
        overlay_draw.rectangle([icon_x, icon_y + corner_size, 
                               icon_x + icon_bg_size, icon_y + icon_bg_size - corner_size], 
                               fill=(255, 255, 255, 230))
        
        # Corners
        overlay_draw.ellipse([icon_x, icon_y, 
                             icon_x + corner_size*2, icon_y + corner_size*2], 
                             fill=(255, 255, 255, 230))
        overlay_draw.ellipse([icon_x + icon_bg_size - corner_size*2, icon_y, 
                             icon_x + icon_bg_size, icon_y + corner_size*2], 
                             fill=(255, 255, 255, 230))
        overlay_draw.ellipse([icon_x, icon_y + icon_bg_size - corner_size*2, 
                             icon_x + corner_size*2, icon_y + icon_bg_size], 
                             fill=(255, 255, 255, 230))
        overlay_draw.ellipse([icon_x + icon_bg_size - corner_size*2, icon_y + icon_bg_size - corner_size*2, 
                             icon_x + icon_bg_size, icon_y + icon_bg_size], 
                             fill=(255, 255, 255, 230))
        
        # Paste overlay
        img.paste(overlay, (x, y), overlay)
        
        # Draw the icon
        icon_index = i * GRID_SIZE + j
        if icon_index < len(icon_functions):
            # Use a darker shade of the background color for the icon
            icon_color = '#' + ''.join([hex(int(c * 0.6))[2:].zfill(2) 
                                       for c in tuple(int(bg_color[i:i+2], 16) for i in (1, 3, 5))])
            icon_functions[icon_index](draw, x + 40, y + 40, icon_bg_size, icon_color)

# Save the image
output_path = os.path.join(output_dir, "ui-icons-grid.png")
img.save(output_path, "PNG", quality=95)
print(f"Created UI icons grid at: {output_path}")

# Also create individual extracted icons for demo purposes
extracted_dir = "smartcrop-web/public/images/extracted/ui-icons-grid"
os.makedirs(extracted_dir, exist_ok=True)

# Extract each icon
for i in range(GRID_SIZE):
    for j in range(GRID_SIZE):
        x = j * ICON_SIZE
        y = i * ICON_SIZE
        
        # Crop the icon
        icon = img.crop((x, y, x + ICON_SIZE, y + ICON_SIZE))
        
        # Save with naming convention matching the component
        filename = f"icon_{i+1}_{j+1}.png"
        icon.save(os.path.join(extracted_dir, filename), "PNG", quality=95)

print(f"Extracted {GRID_SIZE * GRID_SIZE} individual icons to: {extracted_dir}")