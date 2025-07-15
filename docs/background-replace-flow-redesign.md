# Background Replace Flow Redesign

## Overview
This document outlines the redesign of the background replacement feature to provide a better user experience by showing the background removal result before selecting a new background.

## Current Flow
1. Select Background Replace mode
2. Upload image
3. Configure background color
4. Process image (removes background and applies new color in one step)
5. Show final result

## New Flow
1. Select Background Replace mode
2. Upload image
3. **Process to remove background first**
4. **Show intermediate result (image with transparent background)**
5. **User selects new background (color/pattern/image)**
6. **Apply selected background**
7. Show final result

## Implementation Details

### Backend Modifications

#### New Endpoints
1. **Background Removal Only**
   - Endpoint: `POST /api/v1/extractions/remove-background`
   - Purpose: Remove background without replacement
   - Returns: Image with transparent background (PNG format)
   - Input: Image file upload
   - Output: Processed image URL with transparency

2. **Apply Background to Processed Image**
   - Endpoint: `POST /api/v1/extractions/apply-background`
   - Purpose: Apply selected background to an already processed image
   - Accepts: Processed image URL/ID + background configuration (color/pattern/image)
   - Background types:
     - Color: hex color value
     - Pattern: predefined pattern ID
     - Image: custom background image upload

### Frontend State Management

#### New States
- `intermediateResult`: Stores the background-removed image
- `backgroundSelectionStep`: Tracks current step in the new flow
- `selectedBackground`: Stores user's background choice (color/pattern/image)

#### Modified States
- Update `currentStep` logic to include intermediate preview step
- Modify `processingStatus` to handle two-phase processing

### Component Updates

#### App.tsx
- Add new step "Background Removal Preview" between Upload and Configure
- Handle intermediate result storage and display
- Implement two-phase processing logic

#### BackgroundSelector.tsx Enhancements
- Add tabs for Colors/Patterns/Images
- Implement pattern library (stripes, dots, gradients)
- Add image upload functionality for custom backgrounds
- Show real-time preview with selected background

#### New Component: BackgroundPreview.tsx
- Display image with removed background
- Show transparent checkerboard pattern for transparency
- Provide "Continue" button to proceed to background selection
- Option to re-upload if removal quality is unsatisfactory

### UI/UX Enhancements

#### Background Selection Options
1. **Colors**
   - Preset color palette
   - Custom color picker
   - Gradient options

2. **Patterns**
   - Geometric patterns (stripes, dots, grids)
   - Abstract patterns
   - Textured backgrounds

3. **Images**
   - Upload custom background image
   - Stock background library
   - Blur/focus adjustments

#### Visual Feedback
- Progress indicators for each processing step
- Loading states with descriptive messages
- Preview updates in real-time as user selects backgrounds
- Comparison view (before/after)

## Benefits of New Flow
1. **Better User Control**: Users can see the quality of background removal before committing to a new background
2. **Flexibility**: Change backgrounds multiple times without reprocessing the original image
3. **Improved UX**: Clear visual feedback at each step
4. **Efficiency**: Background removal happens once, applying new backgrounds is instant
5. **More Options**: Support for patterns and custom images beyond solid colors

## Technical Considerations
- Ensure PNG format support for transparent images
- Handle large image files efficiently
- Implement caching for processed images
- Consider WebSocket for real-time preview updates
- Fallback options if AI processing fails

## Migration Strategy
- Maintain backward compatibility with existing API
- Feature flag to toggle between old and new flows
- Gradual rollout to users
- Analytics to track usage and performance