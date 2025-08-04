# How to Change Demo Pictures in Icon Grid Extraction

## Overview
The Icon Grid Demo component supports multiple demo sets that users can navigate between. Each demo set consists of:
1. A grid image (the original icon grid)
2. Individual extracted icon images
3. Metadata (name, description, grid size)

## File Locations

### 1. Grid Images
- **Location**: `smartcrop-web/public/images/demo-grids/`
- **Current images**:
  - `emoji-grid-1.png` - 3x3 emoji grid
  - `ui-icons-grid.png` - 4x4 UI icons grid

### 2. Extracted Icons
- **Location**: `smartcrop-web/public/images/extracted/[grid-name]/`
- **Naming convention**: `icon_[row]_[col].png` (e.g., `icon_1_1.png`, `icon_2_3.png`)
- **Current folders**:
  - `smartcrop-web/public/images/extracted/emoji-grid-1/`
  - `smartcrop-web/public/images/extracted/ui-icons-grid/`

### 3. Component Configuration
- **File**: `smartcrop-web/src/components/marketing/IconGridDemo-enhanced.tsx`
- **Demo sets array**: Lines 20-37

## Steps to Add a New Demo

### 1. Create Your Grid Image
Create a grid image with your icons arranged in rows and columns. The image should:
- Have consistent spacing between icons
- Use a clear background (solid colors work best)
- Be saved as PNG format
- Recommended size: 250px per icon (e.g., 1000x1000px for 4x4 grid)

### 2. Save the Grid Image
Place your grid image in:
```
smartcrop-web/public/images/demo-grids/your-grid-name.png
```

### 3. Create Individual Icon Images
Extract each icon from your grid and save them individually:
```
smartcrop-web/public/images/extracted/your-grid-name/
  ├── icon_1_1.png
  ├── icon_1_2.png
  ├── icon_1_3.png
  └── ... (continue for all icons)
```

**Tip**: You can use the Python script `create_ui_icons_grid.py` as a template to automatically generate both the grid and individual icons.

### 4. Update the Component
Edit `smartcrop-web/src/components/marketing/IconGridDemo-enhanced.tsx`:

```typescript
const demoSets: DemoSet[] = [
  // ... existing demos ...
  {
    id: 'your-demo-id',
    name: 'Your Demo Name',
    gridImage: '/images/demo-grids/your-grid-name.png',
    extractedPath: '/images/extracted/your-grid-name/',
    gridSize: { rows: 3, cols: 3 }, // Update based on your grid
    description: 'Description of your icon set'
  }
]
```

### 5. Rebuild and Deploy
After making changes:
```bash
# Rebuild the frontend Docker image
docker-compose build frontend

# Restart the frontend service
docker-compose up -d frontend
```

## Example: Creating a Custom Icon Grid

Here's a Python script example for creating a 3x3 icon grid:

```python
from PIL import Image, ImageDraw

# Settings
GRID_SIZE = 3
ICON_SIZE = 250
TOTAL_SIZE = GRID_SIZE * ICON_SIZE

# Create main image
img = Image.new('RGB', (TOTAL_SIZE, TOTAL_SIZE), 'white')
draw = ImageDraw.Draw(img)

# Define your icon backgrounds
backgrounds = ['#FF6B6B', '#4ECDC4', '#45B7D1', ...]

# Draw your icons here
for i in range(GRID_SIZE):
    for j in range(GRID_SIZE):
        x = j * ICON_SIZE
        y = i * ICON_SIZE
        
        # Draw background
        draw.rectangle([x, y, x + ICON_SIZE, y + ICON_SIZE], 
                      fill=backgrounds[i * GRID_SIZE + j])
        
        # Add your icon drawing code here

# Save grid
img.save('smartcrop-web/public/images/demo-grids/my-grid.png')

# Extract individual icons
for i in range(GRID_SIZE):
    for j in range(GRID_SIZE):
        x = j * ICON_SIZE
        y = i * ICON_SIZE
        icon = img.crop((x, y, x + ICON_SIZE, y + ICON_SIZE))
        icon.save(f'smartcrop-web/public/images/extracted/my-grid/icon_{i+1}_{j+1}.png')
```

## Tips

1. **Consistency**: Keep icon sizes and spacing consistent within each grid
2. **Quality**: Use high-resolution images for better extraction results
3. **Testing**: Test your demo locally before deploying
4. **Navigation**: With multiple demos, users can navigate using arrow buttons or dot indicators
5. **Performance**: Optimize images for web (consider using tools like `pngquant` or `optipng`)

## Current Demo Sets

1. **Modern Emoji Set** (3x3)
   - Colorful 3D-style emoji expressions
   - Shows extraction of stylized icons with shadows

2. **UI Icon Pack** (4x4)
   - Flat design interface icons
   - Demonstrates extraction of simple geometric shapes

## Need Help?

If you need assistance creating custom grids or have questions about the demo system, please refer to the existing examples or create an issue in the repository.