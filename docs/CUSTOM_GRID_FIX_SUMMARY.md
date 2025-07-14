# Grid Configuration Fix Summary

## Issue
Manual grid settings weren't being correctly passed from the frontend to backend scripts for icon extraction.

## Root Cause
The frontend was posting to `/extractions/` endpoint which expected a JSON request body, but the frontend was sending FormData with file upload. The correct endpoint `/extractions/upload` was available but not being used.

## Changes Made

### 1. Frontend Fix (`frontend/src/hooks/useExtractionJob.ts`)
- Changed API endpoint from `/extractions/` to `/extractions/upload`
- This endpoint properly handles FormData with file uploads and custom grid parameters

### 2. Backend Enhancement (`perfect-icon-extractor.py`)
- Added support for custom grid lines in the constructor
- Added command-line argument `-c/--custom-grid-lines` to accept JSON string
- Updated grid calculation logic to use custom line positions when provided
- Added logging to show when custom grid lines are being used
- Updated metadata to include `custom_lines_used` flag in grid info

### 3. Lite API Updates (`lite_api.py`)
- Added `/api/v1/extractions/upload` endpoint to match the main API
- Added support for `custom_grid_lines` parameter
- Updated command construction to pass custom grid lines to the extractor
- Properly parses and forwards custom grid line data

## How It Works Now

1. **Frontend**: When users adjust grid lines in the UI:
   - Grid positions are stored as percentages (0-100)
   - Data is sent as JSON in the `custom_grid_lines` form field
   - Format: `{"horizontal": [{"id": "h-1", "position": 33.33}], "vertical": [...]}`

2. **Backend API**: 
   - Receives and parses the custom grid lines JSON
   - Stores it in the database job record
   - Passes it to the worker task

3. **Worker/Extractor**:
   - Receives custom grid lines from job data
   - Converts percentage positions to pixel coordinates
   - Uses these positions instead of uniform grid division
   - Saves the custom grid info in the metadata

## Testing
Created test scripts to verify:
- Custom grid lines are properly transmitted from frontend to backend
- Grid positions are correctly applied during extraction
- Metadata correctly reflects use of custom grid lines

## Example Custom Grid Lines Format
```json
{
  "horizontal": [
    {"id": "h-1", "position": 33.33},
    {"id": "h-2", "position": 66.66}
  ],
  "vertical": [
    {"id": "v-1", "position": 33.33},
    {"id": "v-2", "position": 66.66}
  ]
}
```

The positions are percentages (0-100) from the top/left edges of the image.