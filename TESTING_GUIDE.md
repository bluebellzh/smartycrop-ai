# Testing Guide for Icon Extractor

This guide explains how to test all processing modes to ensure the migration from lite to production works correctly.

## Test Scripts Overview

### 1. `quick_test.sh` - Quick validation
**Usage**: `./quick_test.sh [lite|production] [port]`
- Fast health checks and basic functionality test
- Uses existing test images
- Good for quick verification

### 2. `test_modes_simple.py` - Detailed testing
**Usage**: `python3 test_modes_simple.py --url http://localhost:8000 --mode all`
- Creates test images automatically
- Comprehensive validation of results
- Tests background application
- Detailed output and error reporting

### 3. `test_e2e_all_modes.py` - Full end-to-end testing
**Usage**: `python3 test_e2e_all_modes.py --server lite`
- Automatically starts and stops servers
- Full WebSocket testing
- Comprehensive health checks
- Complete workflow validation

## Testing Workflow

### Step 1: Start the Server
```bash
# Option A: Lite version (recommended for initial testing)
./start-lite.sh

# Option B: Production version
./start-production.sh
```

### Step 2: Run Quick Tests
```bash
# Quick validation
./quick_test.sh lite 8000

# Check specific endpoints
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/health/ai-models
```

### Step 3: Detailed Testing
```bash
# Test all modes
python3 test_modes_simple.py --url http://localhost:8000

# Test specific mode
python3 test_modes_simple.py --url http://localhost:8000 --mode icon
python3 test_modes_simple.py --url http://localhost:8000 --mode portrait
python3 test_modes_simple.py --url http://localhost:8000 --mode object
```

### Step 4: Full E2E Testing
```bash
# Complete test suite (starts its own server)
python3 test_e2e_all_modes.py --server lite

# Test production version
python3 test_e2e_all_modes.py --server production
```

## Test Coverage

### Health Endpoints
- [x] Basic health check (`/health`)
- [x] AI models health (`/api/v1/health/ai-models`)

### Processing Modes
- [x] **ICON Mode**: Grid-based icon extraction
  - Grid detection (2x2, 3x3, etc.)
  - Custom grid lines support
  - Icon naming convention (icon_r{row}_c{col}.png)
  - Metadata generation
  - ZIP download

- [x] **PORTRAIT Mode**: Portrait background removal
  - AI-based background removal
  - Transparency preservation
  - Background application (color, gradient, blur)
  - Portrait-specific optimization

- [x] **OBJECT Mode**: Object segmentation
  - General object detection
  - Background removal
  - Object isolation
  - Background application

### Background Application
- [x] Transparent background
- [x] Solid color backgrounds
- [x] Gradient backgrounds
- [x] Pattern backgrounds
- [x] Custom image backgrounds
- [x] Blur effects

### API Compatibility
- [x] Request/response format matching lite API
- [x] Field naming conventions (camelCase)
- [x] Error handling and status codes
- [x] WebSocket message formats
- [x] Download endpoints

### Real-time Features
- [x] WebSocket progress updates
- [x] Job status polling
- [x] Progress stages and messages

## Expected Test Results

### Successful Test Output
```
🧪 Testing Icon Extractor Processing Modes
==================================================
🏥 Testing health endpoints...
  ✅ Basic health: healthy
  ✅ AI models health: healthy

📸 Creating test images...
✅ Created test images: ['icon', 'portrait', 'object']

🔧 Testing ICON mode...
  📤 Creating job...
  ✅ Job created: 12345678-1234-1234-1234-123456789012
  ⏳ Waiting for completion...
    Attempt 1: processing (35%)
    Attempt 2: processing (70%)
    Attempt 3: completed (100%)
  ✅ Job completed!
  ✅ Results retrieved
  ✅ Download successful (15432 bytes)
  🔍 Validating icon results...
    ✅ Grid info correct (2x2)
    ✅ Correct number of icons (4)
    ✅ Icon 1 has position and download URL
    ✅ Icon 2 has position and download URL
    ✅ Icon 3 has position and download URL
    ✅ Icon 4 has position and download URL

🔧 Testing PORTRAIT mode...
  📤 Creating job...
  ✅ Job created: 87654321-4321-4321-4321-210987654321
  ⏳ Waiting for completion...
    Attempt 1: processing (50%)
    Attempt 2: completed (100%)
  ✅ Job completed!
  ✅ Results retrieved
  ✅ Download successful (8765 bytes)
  🔍 Validating portrait results...
    ✅ Result present
    ✅ Metadata present
  🎨 Testing background application...
    ✅ Background applied, new job: 11111111-1111-1111-1111-111111111111

🔧 Testing OBJECT mode...
  📤 Creating job...
  ✅ Job created: 22222222-2222-2222-2222-222222222222
  ⏳ Waiting for completion...
    Attempt 1: processing (40%)
    Attempt 2: completed (100%)
  ✅ Job completed!
  ✅ Results retrieved
  ✅ Download successful (5432 bytes)
  🔍 Validating object results...
    ✅ Result present
    ✅ Metadata present
  🎨 Testing background application...
    ✅ Background applied, new job: 33333333-3333-3333-3333-333333333333

==================================================
📊 TEST SUMMARY
==================================================
✅ ICON mode: SUCCESS
   Job ID: 12345678-1234-1234-1234-123456789012
   Download size: 15432 bytes
✅ PORTRAIT mode: SUCCESS
   Job ID: 87654321-4321-4321-4321-210987654321
   Download size: 8765 bytes
   Background job: 11111111-1111-1111-1111-111111111111
✅ OBJECT mode: SUCCESS
   Job ID: 22222222-2222-2222-2222-222222222222
   Download size: 5432 bytes
   Background job: 33333333-3333-3333-3333-333333333333

🎉 ALL TESTS PASSED (3/3)
```

## Troubleshooting

### Common Issues

1. **Server not starting**
   - Check if ports 8000/3000 are available
   - Verify dependencies are installed
   - Check logs for error messages

2. **AI models not working**
   - Run `python test_ai_models.py` to diagnose
   - Check if rembg is installed: `pip install rembg[new]`
   - Verify model downloads in `/tmp/iconextractor/models`

3. **WebSocket connection failed**
   - Check if WebSocket endpoint is accessible
   - Verify firewall settings
   - Test with curl: `curl -i -N -H "Connection: Upgrade" -H "Upgrade: websocket" http://localhost:8000/ws`

4. **Processing timeout**
   - Increase timeout in test scripts
   - Check server logs for processing errors
   - Verify image format is supported

5. **SQLAlchemy Greenlet/Async Errors (FIXED in v2.0.0)**
   - **Symptoms**: "Cannot use AsyncSession with sync code", background removal tasks failing
   - **Status**: ✅ **RESOLVED** - Fixed with sync database implementation
   - **Testing**: Run `python test_sync_database_fix.py` to verify the fix
   - **Validation**: Run `python test_sync_fix_simple.py` to check structure

### Sync Database Fix Testing

**Test the sync database fix specifically:**

```bash
# 1. Test sync database structure
python test_sync_fix_simple.py

# 2. Test background removal with sync database
python test_sync_database_fix.py

# 3. Test direct background removal
python ai_background_remover_lite.py portrait.jpeg -o test_output.png

# 4. Test background removal API
curl -X POST http://localhost:8000/api/v1/extractions/remove-background \
  -F "file=@portrait.jpeg" \
  -F "export_formats=png"
```

**Expected output for sync database tests:**
```
🎉 SUCCESS: Sync Database Fix Structure is Correct!
✅ sync_database.py properly configured for sync operations
✅ Background tasks use sync database sessions
✅ All async patterns have been removed
✅ Database URL conversion logic is correct
✅ All task files have been updated
🚀 The fix should resolve the greenlet/async issue!
```

### Debug Commands

```bash
# Check server health
curl http://localhost:8000/health

# Check AI models status
curl http://localhost:8000/api/v1/health/ai-models

# Check WebSocket
wscat -c ws://localhost:8000/ws

# Monitor logs
tail -f logs/api.log

# Test specific image
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F "file=@your_image.png" \
  -F "mode=icon" \
  -v
```

## Migration Validation

To validate the migration from lite to production:

1. **Run tests on lite version**:
   ```bash
   ./start-lite.sh
   python3 test_modes_simple.py --url http://localhost:8000
   ```

2. **Run tests on production version**:
   ```bash
   ./start-production.sh
   python3 test_modes_simple.py --url http://localhost:8000
   ```

3. **Compare results**:
   - Same API responses
   - Same file outputs
   - Same processing times
   - Same error handling

Both versions should produce identical results, confirming successful migration.