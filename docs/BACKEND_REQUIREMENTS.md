# Backend Requirements for New Features

## Overview

The frontend has been updated to support multiple image processing modes. The backend needs to be updated to handle these new modes.

## Required API Changes

### 1. Update POST endpoint to accept mode parameter

The endpoint `/api/v1/extractions/` should accept a new `mode` parameter:

```python
class ProcessingMode(str, Enum):
    ICON_EXTRACTION = "icon"
    PORTRAIT_REMOVAL = "portrait"
    OBJECT_SEGMENTATION = "object"
    BACKGROUND_REPLACE = "background"
```

### 2. Request Parameters

#### For all modes:
- `file`: The uploaded image file
- `mode`: Processing mode (one of the above enum values)
- `export_formats`: Export formats (e.g., "png,svg")

#### Mode-specific parameters:

**Icon Extraction Mode (`icon`)**:
- `grid_rows`: Number of grid rows
- `grid_cols`: Number of grid columns
- `custom_grid_lines`: (optional) Custom grid line positions

**Portrait Removal Mode (`portrait`)**:
- No additional parameters
- Should use AI model to detect and remove background from portraits

**Object Segmentation Mode (`object`)**:
- No additional parameters
- Should detect and segment objects from the background

**Background Replace Mode (`background`)**:
- `background_color`: Hex color code for new background (e.g., "#FFFFFF")

### 3. Processing Logic

Based on the `mode` parameter, the backend should:

1. **Icon Extraction** - Use existing grid-based extraction logic
2. **Portrait Removal** - Use ML model (e.g., U²-Net, ModNet) to remove background from portraits
3. **Object Segmentation** - Use ML model to detect and segment objects
4. **Background Replace** - Remove background and replace with specified color

### 4. Response Format

The response should remain the same for all modes:

```json
{
  "jobId": "uuid",
  "status": "processing",
  "createdAt": "2024-01-01T00:00:00Z",
  "updatedAt": "2024-01-01T00:00:00Z",
  "progress": 0,
  "estimatedCompletion": "2024-01-01T00:01:00Z"
}
```

### 5. Results Format

For modes other than icon extraction, the results might be simpler:

```json
{
  "jobId": "uuid",
  "processedImage": {
    "downloadUrl": "/api/v1/download/processed.png",
    "format": "png"
  },
  "originalImage": {
    "downloadUrl": "/api/v1/download/original.png"
  }
}
```

## Recommended ML Libraries

For Python backend:
- **rembg** - Easy to use background removal
- **U²-Net** - High quality background removal
- **ModNet** - Optimized for portrait matting
- **Detectron2** - For object detection and segmentation

Example with rembg:
```python
from rembg import remove
from PIL import Image

def remove_background(input_path, output_path):
    input_image = Image.open(input_path)
    output_image = remove(input_image)
    output_image.save(output_path)
```

## Testing the Frontend

Until the backend is updated, the frontend will work but:
- Only Icon Extraction mode will actually process correctly
- Other modes will submit but use icon extraction logic
- The `mode` parameter is currently commented out in the frontend

To test the UI flow:
1. Run the frontend: `npm run dev`
2. Select any processing mode
3. Upload an image
4. The UI will show the correct flow for each mode

## Migration Path

1. First, add support for the `mode` parameter but keep existing logic
2. Implement portrait removal as the first new mode
3. Add object segmentation
4. Add background replacement
5. Update the frontend to uncomment the mode parameter