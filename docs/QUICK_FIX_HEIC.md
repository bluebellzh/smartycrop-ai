# Quick Fix for HEIC File Support

## Problem
The error shows the backend cannot process HEIC files (iPhone's default image format):
```
ERROR - ❌ Pure AI extraction failed: cannot identify image file 'storage/uploads/.../DA714494-AD19-4C32-A87C-F895E6306A9B.heic'
```

## Immediate Solution

### Option 1: Frontend File Conversion (Quickest)

Update the frontend to convert HEIC to JPEG before upload:

```typescript
// frontend/src/components/ImageUploader.tsx
import heic2any from 'heic2any';

const handleFileSelect = async (file: File) => {
  let processedFile = file;
  
  // Convert HEIC to JPEG
  if (file.type === 'image/heic' || file.name.toLowerCase().endsWith('.heic')) {
    try {
      const blob = await heic2any({
        blob: file,
        toType: 'image/jpeg',
        quality: 0.9
      });
      processedFile = new File([blob as Blob], 
        file.name.replace(/\.heic$/i, '.jpg'), 
        { type: 'image/jpeg' }
      );
    } catch (error) {
      console.error('HEIC conversion failed:', error);
      toast.error('Please convert your image to JPEG/PNG format');
      return;
    }
  }
  
  // Continue with upload
  onImageSelect(processedFile, previewUrl);
};
```

Install the package:
```bash
npm install heic2any
```

### Option 2: Backend Support (Better Long-term)

Add HEIC support to the Python backend:

```python
# Install pillow-heif
pip install pillow-heif

# In your image processing code
from PIL import Image
import pillow_heif

# Register HEIF opener with Pillow
pillow_heif.register_heif_opener()

def load_image(file_path):
    """Load image including HEIC format"""
    try:
        # This will now work with HEIC files
        img = Image.open(file_path)
        
        # Convert to RGB/RGBA for processing
        if img.mode not in ('RGB', 'RGBA'):
            img = img.convert('RGBA')
            
        return img
    except Exception as e:
        logger.error(f"Failed to load image: {e}")
        # Try converting with imagemagick as fallback
        return convert_with_imagemagick(file_path)
```

### Option 3: Update Accepted File Types (Temporary)

Temporarily exclude HEIC from accepted formats:

```typescript
// frontend/src/components/ImageUploader.tsx
const { getRootProps, getInputProps, isDragActive, fileRejections } = useDropzone({
  onDrop,
  accept: {
    'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp']
    // Removed .heic until backend supports it
  },
  maxSize: 50 * 1024 * 1024,
  multiple: false,
  validator: (file) => {
    if (file.name.toLowerCase().endsWith('.heic')) {
      return {
        code: 'unsupported-format',
        message: 'HEIC files are not supported. Please convert to JPEG/PNG.'
      };
    }
    return null;
  }
});
```

## Recommended Approach

1. **Immediate**: Implement Option 3 to prevent HEIC uploads
2. **Short-term**: Implement Option 1 for client-side conversion
3. **Long-term**: Implement Option 2 for proper backend support

This will prevent the error and provide a better user experience.