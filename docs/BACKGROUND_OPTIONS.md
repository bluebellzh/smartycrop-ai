# Background Options Guide

This guide covers all available background options in the Icon Extractor application, including the new custom gradient feature.

## Overview

The background replacement feature allows users to apply different background styles to their extracted images. This is particularly useful for:
- Creating consistent visual styles across multiple images
- Preparing images for different contexts (presentations, websites, print)
- Enhancing visual appeal with custom backgrounds

## Background Types

### 1. Transparent Background
- Creates a transparent background (PNG format)
- Ideal for logos, icons, and images that need to overlay on different backgrounds
- No configuration required

### 2. Solid Color
- Apply a single color background
- **Preset Colors**: White, Blue (#438EDB), Red (#C41E3A), Gray (#A8A8A8)
- **Custom Color**: Use the color picker or enter hex values

### 3. Gradient Background (Enhanced)
- Create smooth color transitions
- **Preset Gradients**:
  - Vertical: Top to bottom gradient
  - Horizontal: Left to right gradient
  - Diagonal: Corner to corner gradient

- **Custom Gradient Options**:
  - **Direction Control**: Choose from vertical (↓), horizontal (→), or diagonal (↘)
  - **Start Color**: Pick any color for the gradient start
  - **End Color**: Pick any color for the gradient end
  - **Live Preview**: See your gradient in real-time as you adjust colors

### 4. Pattern Background
- Apply repeating patterns
- **Pattern Types**:
  - Stripes: Diagonal striped pattern
  - Dots: Polka dot pattern
  - Grid: Grid line pattern
- **Customization**:
  - Pattern color selection
  - Pattern size adjustment

### 5. Image Background
- Upload a custom background image
- Supported formats: PNG, JPG, WEBP (up to 10MB)
- The image will be used as the background with proper scaling

## Using Custom Gradients

The custom gradient feature provides full control over gradient backgrounds:

1. **Select Gradient Tab**: Click on the "Gradient" option in background types
2. **Choose Direction**: 
   - Click ↓ for vertical gradient (top to bottom)
   - Click → for horizontal gradient (left to right)
   - Click ↘ for diagonal gradient (top-left to bottom-right)
3. **Pick Colors**:
   - Use the color picker for visual selection
   - Or enter exact hex color values (e.g., #FF6B6B)
4. **Preview**: The gradient preview updates automatically as you make changes
5. **Apply**: Click "Apply Background" to apply your custom gradient

## API Usage

### Apply Custom Gradient via API

```http
POST /api/v1/extractions/{job_id}/apply-background
Content-Type: application/json
Authorization: Bearer <your_token>

{
  "background": {
    "type": "gradient",
    "gradientStart": "#FF6B6B",
    "gradientEnd": "#4ECDC4",
    "gradientDirection": "diagonal"
  },
  "output_format": "png",
  "quality": 95
}
```

### Gradient Direction Values
- `"vertical"`: 180° gradient (top to bottom)
- `"horizontal"`: 90° gradient (left to right)
- `"diagonal"`: 45° gradient (top-left to bottom-right)

## Best Practices

### For Gradients
- **Contrast**: Ensure sufficient contrast between gradient colors and your subject
- **Subtlety**: Subtle gradients often work better than high-contrast ones
- **Brand Colors**: Use your brand colors for consistent visual identity

### For Patterns
- **Size**: Adjust pattern size based on your image resolution
- **Opacity**: Light patterns work best as backgrounds
- **Distraction**: Avoid patterns that compete with the main subject

### For Solid Colors
- **Simplicity**: Sometimes a simple white or light gray background is most effective
- **Context**: Consider where the image will be used (dark mode vs light mode)

## Performance Notes

- **Transparent**: Fastest option, no processing required
- **Solid Color**: Very fast, minimal processing
- **Gradient**: Fast, calculated on the fly
- **Pattern**: Fast, generated procedurally
- **Image**: Slower, requires image upload and processing

## Examples

### Professional Headshot
- Background Type: Gradient
- Direction: Vertical
- Start Color: #F0F0F0 (Light Gray)
- End Color: #FFFFFF (White)
- Creates a subtle professional backdrop

### Product Photography
- Background Type: Solid Color
- Color: #FFFFFF (Pure White)
- Perfect for e-commerce and catalogs

### Social Media Graphics
- Background Type: Gradient
- Direction: Diagonal
- Start Color: #667EEA (Purple)
- End Color: #764BA2 (Deep Purple)
- Creates eye-catching social media posts

## Troubleshooting

### Gradient Not Showing
- Ensure you've selected valid hex colors
- Check that both start and end colors are different
- Verify the gradient direction is selected

### Image Background Issues
- Check file size (max 10MB)
- Ensure format is supported (PNG, JPG, WEBP)
- Try re-uploading if the preview doesn't appear

### Pattern Visibility
- Adjust pattern size if it's too small/large
- Try different pattern colors for better contrast
- Consider the pattern type that works best with your image