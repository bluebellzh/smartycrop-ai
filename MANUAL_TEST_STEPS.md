# Manual Test Steps

Follow these steps to validate the current implementation:

## Step 1: Check Server Status

Open a terminal and run:

```bash
# Check if server is running
curl http://localhost:8000/health
```

Expected output:
```json
{"status": "healthy", "version": "lite"}
```

If you get an error, start the server:
```bash
./start-lite.sh
```

## Step 2: Test ICON Mode

```bash
# Test icon extraction with animal_moods.jpeg
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F 'file=@animal_moods.jpeg' \
  -F 'mode=icon' \
  -F 'grid_rows=2' \
  -F 'grid_cols=2'
```

You should get a response like:
```json
{"jobId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "status": "processing"}
```

Copy the jobId and check status:
```bash
# Replace YOUR_JOB_ID with the actual job ID
curl http://localhost:8000/api/v1/extractions/YOUR_JOB_ID
```

When status is "completed", get results:
```bash
curl http://localhost:8000/api/v1/extractions/YOUR_JOB_ID/results
```

## Step 3: Test PORTRAIT Mode

```bash
# Test portrait mode with portrait.jpeg
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F 'file=@portrait.jpeg' \
  -F 'mode=portrait'
```

Get the jobId and wait for completion, then test background application:

```bash
# Apply red background
curl -X POST http://localhost:8000/api/v1/extractions/apply-background \
  -F 'job_id=YOUR_JOB_ID' \
  -F 'background_type=color' \
  -F 'background_value=#FF0000'
```

## Step 4: Test OBJECT Mode

```bash
# Test object mode with any test image
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F 'file=@test_image.png' \
  -F 'mode=object'
```

## Step 5: Run Python Test Script

```bash
# Make sure you're in the iconExtractor directory
cd /Users/haiyanzhang/dev/iconExtractor

# Run the test script
python3 test_modes_simple.py --url http://localhost:8000
```

## Step 6: Check Frontend (if running)

Open browser to: http://localhost:3000

Test each mode through the UI:
1. Select mode (Icon/Portrait/Object)
2. Upload image
3. Process
4. Apply background (for Portrait/Object)
5. Download results

## Expected Results

### ✅ ICON Mode
- Extracts 4 icons from 2x2 grid
- Creates metadata.json
- Generates showcase.png
- ZIP download contains all icons

### ✅ PORTRAIT Mode  
- Removes background (simulated in lite)
- Returns portrait_removed.png
- Background application works
- New job created for background

### ✅ OBJECT Mode
- Segments object (simulated in lite)
- Returns object_segmented.png
- Background application works
- New job created for background

## Troubleshooting

### Port 8000 in use
```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 PID
```

### Missing test images
```bash
# Create a simple test image
python3 -c "
from PIL import Image
img = Image.new('RGB', (100, 100), color='red')
img.save('test_image.png')
print('Created test_image.png')
"
```

### WebSocket not working
Check browser console for WebSocket errors. The lite version may have WebSocket disabled - this is normal.

## Summary

If all modes return results and downloads work, the implementation is validated! 

Common issues:
- Portrait/Object modes use simulation in lite version (not real AI)
- WebSocket may be disabled in some configurations
- Background application creates new jobs