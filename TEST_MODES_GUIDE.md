# Testing Portrait and Object Modes

## Prerequisites

1. Make sure the application is running:
```bash
docker-compose up
```

2. Access the web UI at: http://localhost:3000

## Test Images Setup

Run the script to download test images:
```bash
python download_test_images.py
```

This will download:
- `test_portrait.jpg` - A portrait photo for testing portrait mode
- `test_object.png` - An object (shoe) for testing object mode
- `test_icons.png` - A placeholder for icon grid (replace with actual icon grid)

## API Testing (Automated)

Run the test script:
```bash
python test_modes.py
```

This will test all three modes via the API and verify:
- Mode parameter is correctly passed
- Portrait mode processes as single image
- Object mode processes as single image
- Icon mode processes as grid

## UI Testing (Manual)

### Test 1: Portrait Mode
1. Open http://localhost:3000
2. Select **Portrait Removal** mode
3. Click "Upload Image"
4. Select `test_portrait.jpg`
5. **Expected**: 
   - Should go directly to processing (no grid configuration)
   - After processing, should show background selection
   - Should show color/gradient/pattern/image options
   - Apply background and download result

### Test 2: Object Mode
1. Open http://localhost:3000
2. Select **Object Segmentation** mode
3. Click "Upload Image"
4. Select `test_object.png`
5. **Expected**:
   - Should go directly to processing (no grid configuration)
   - After processing, should show background selection
   - Should show color/gradient/pattern/image options
   - Apply background and download result

### Test 3: Icon Mode (for comparison)
1. Open http://localhost:3000
2. Select **Icon Extraction** mode
3. Click "Upload Image"
4. Select an actual icon grid image
5. **Expected**:
   - Should show grid configuration screen
   - After setting grid, process icons
   - Should show individual icons for download
   - No background selection step

## Verification Checklist

### Portrait Mode ✓
- [ ] No grid configuration shown
- [ ] Uses u2net_human_seg model (check logs)
- [ ] Shows background selection after processing
- [ ] Background applied correctly
- [ ] Final image downloadable

### Object Mode ✓
- [ ] No grid configuration shown
- [ ] Uses u2net model (check logs)
- [ ] Shows background selection after processing
- [ ] Background applied correctly
- [ ] Final image downloadable

### Icon Mode ✓
- [ ] Grid configuration shown
- [ ] Extracts multiple icons
- [ ] Shows icon grid results
- [ ] No background selection step
- [ ] Individual icons downloadable

## Checking Logs

To verify the correct model is being used, check the worker logs:

```bash
# View worker logs
docker-compose logs -f worker

# Look for these messages:
# Portrait mode: "Using u2net_human_seg for portrait mode"
# Object mode: "Using u2net for object mode"
# Icon mode: "Using u2net for icon mode"
```

## Common Issues

1. **If modes show grid configuration**:
   - Check that frontend is sending mode parameter
   - Verify worker is extracting mode from metadata

2. **If wrong model is used**:
   - Check worker logs for model selection
   - Verify Docker image has both models cached

3. **If background selection missing**:
   - Check App.tsx flow for portrait/object modes
   - Verify step progression in UI

## Success Criteria

✅ Portrait and object modes process as single images (no grid)
✅ Correct AI models used for each mode
✅ Background selection works for portrait/object modes
✅ No grid-related UI elements shown for portrait/object modes
✅ Results can be downloaded with applied backgrounds