# Manual Test Guide: Portrait Mode with Instant Background

## What's New
- Portrait and object modes now use instant background application
- Background is applied immediately without creating a job
- Results appear instantly without polling

## Test Steps

### 1. Test Portrait Mode with Background

1. Open http://localhost:3000 in your browser
2. Select **Portrait Extraction** mode
3. Upload a portrait image (person photo)
4. Wait for extraction to complete
5. When background selector appears:
   - Select a color background (e.g., red, blue)
   - Click "Apply Background"
6. **Expected Result**: 
   - Background should be applied instantly
   - Final image with background should appear immediately
   - Download link should be available right away

### 2. Test Object Mode with Background

1. Select **Object Extraction** mode
2. Upload an object image (product photo)
3. Wait for extraction to complete
4. Apply a gradient background
5. **Expected Result**: Same instant application as portrait mode

### 3. Compare with Icon Mode

1. Select **Icon Extraction** mode
2. Upload an icon sheet
3. Configure grid
4. Apply background (this still uses the job-based system)
5. **Expected Result**: Background application creates a job and requires polling

## Performance Comparison

- **Portrait/Object modes**: < 1 second (instant)
- **Icon mode**: 5-10 seconds (job-based with polling)

## Technical Details

- Portrait/object modes call `/api/v1/background/apply-instant`
- The endpoint returns the image directly in the response
- No job creation, no database updates, no Celery tasks
- Frontend creates a blob URL for immediate display

## Debugging

Check browser console for:
- Network requests to `/background/apply-instant`
- Response should be an image (not JSON)
- No polling requests after background application