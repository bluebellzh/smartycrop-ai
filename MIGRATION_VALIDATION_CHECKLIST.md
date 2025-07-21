# Migration Validation Checklist

**Last Updated**: 2025-07-17  
**Migration Status**: ✅ **COMPLETED**  
**Production System**: **OPERATIONAL**

This checklist ensures all existing features continue working after migrating from lite to production.

## Pre-Migration Baseline

Before starting migration, capture baseline behavior:
- [ ] Save example requests/responses for each endpoint
- [ ] Document current processing times for each mode
- [ ] Export test images and their expected results
- [ ] Note any quirks or special behaviors

## API Endpoint Testing

### Health Check
- [ ] `GET /health` returns same format: `{status: "healthy", version: "..."}`
- [ ] Version number updated appropriately

### Main Processing Endpoint
- [ ] `POST /api/v1/extractions/` accepts same form data
- [ ] Returns job ID in same format: `{jobId: "...", status: "processing"}`
- [ ] Supports all parameters:
  - [ ] file (multipart upload)
  - [ ] mode (icon/portrait/object)
  - [ ] grid_rows (optional)
  - [ ] grid_cols (optional)
  - [ ] custom_grid_lines (optional JSON string)

### Job Status
- [ ] `GET /api/v1/extractions/{job_id}` returns same schema
- [ ] Progress updates work (0-100%)
- [ ] Status transitions: processing → completed/failed
- [ ] Error messages preserved in failure cases

### Results Endpoint
- [ ] `GET /api/v1/extractions/{job_id}/results` returns formatted results
- [ ] Icon metadata includes position (row, col)
- [ ] Download URLs work and point to correct files
- [ ] Grid info preserved

### Download Endpoint
- [ ] `GET /api/v1/extractions/{job_id}/download` returns ZIP file
- [ ] ZIP contains all expected files:
  - [ ] Icons in `icons/` folder
  - [ ] metadata.json
  - [ ] ai_extraction_metadata.json (if applicable)
  - [ ] showcase.png

### Background Application
- [ ] `POST /api/v1/extractions/apply-background` works
- [ ] Accepts all background types:
  - [ ] Solid colors
  - [ ] Gradients
  - [ ] Patterns
  - [ ] Custom images
- [ ] Returns new job ID for tracking

### Static File Serving
- [ ] Individual icon downloads work
- [ ] File paths resolve correctly
- [ ] CORS headers present

## Processing Mode Validation

### ICON Mode
- [ ] Grid detection works for standard grids
- [ ] Custom grid lines respected
- [ ] Black background removal functioning
- [ ] All quality modes work (fast/balanced/high_quality/ultra)
- [ ] Icons extracted with correct naming (icon_r{row}_c{col}.png)

### PORTRAIT Mode
- [ ] Background removal works for people
- [ ] Hair and edge detection preserved
- [ ] Result quality matches current implementation
- [ ] Appropriate AI model used

### OBJECT Mode
- [ ] Object segmentation works
- [ ] Multiple objects handled correctly
- [ ] Non-human subjects processed well
- [ ] Clean edges and transparency

## WebSocket Functionality

### Connection Management
- [ ] WebSocket connects at `/ws`
- [ ] Job-specific connections at `/api/v1/ws/extractions/{job_id}`
- [ ] Reconnection logic works on disconnect
- [ ] Falls back gracefully when WebSocket unavailable

### Progress Updates
- [ ] Real-time progress messages received
- [ ] Progress percentage accurate
- [ ] Stage-specific messages preserved:
  - [ ] "Analyzing image structure..." (10%)
  - [ ] "Detecting grid layout..." (35%)
  - [ ] "Extracting individual icons..." (70%)
  - [ ] "Preparing downloads..." (90%)
- [ ] Mode-specific messages for portrait/object

## File Handling

### Format Support
- [ ] PNG files process correctly
- [ ] JPEG/JPG files work
- [ ] WebP support maintained
- [ ] SVG files handled appropriately
- [ ] HEIC converts to PNG (when supported)

### Error Cases
- [ ] Unsupported formats rejected with clear message
- [ ] HEIC without pillow-heif shows helpful error
- [ ] File size limits enforced
- [ ] Corrupt files handled gracefully

## Background Processing

### Two-Phase Process
- [ ] Remove background first
- [ ] Apply new background second
- [ ] Transparency preserved between phases

### Background Types
- [ ] Transparent (default)
- [ ] Solid colors apply correctly
- [ ] Gradients render properly
- [ ] Patterns generate as expected
- [ ] Custom image backgrounds work
- [ ] Blur effects apply correctly

## Storage Structure

### File Organization
- [ ] Uploads saved to correct location
- [ ] Results in proper directory structure
- [ ] Metadata files generated
- [ ] Showcase images created

### Cleanup (Stateless)
- [ ] Temporary files removed after processing
- [ ] No file accumulation over time
- [ ] Memory usage stable

## Frontend Integration

### API Contract
- [ ] Field names match (camelCase)
- [ ] Response formats unchanged
- [ ] Error formats consistent
- [ ] Status codes preserved

### User Experience
- [ ] Upload progress visible
- [ ] Processing feedback real-time
- [ ] Downloads work immediately
- [ ] No UI breaking changes

## Performance Benchmarks

### Processing Times
- [ ] ICON mode: < 5 seconds for typical image
- [ ] PORTRAIT mode: < 10 seconds
- [ ] OBJECT mode: < 10 seconds
- [ ] Background application: < 2 seconds

### Concurrent Processing
- [ ] Multiple jobs process simultaneously
- [ ] No job interference
- [ ] System remains responsive

## Error Handling

### User-Friendly Messages
- [ ] File format errors clear
- [ ] Processing failures explained
- [ ] Network errors handled
- [ ] Timeout messages appropriate

### Recovery
- [ ] Failed jobs can be retried
- [ ] Partial results accessible
- [ ] System recovers from crashes

## Special Features

### Black Background Detection
- [ ] Enhanced algorithm works
- [ ] Cell-specific detection active
- [ ] Multi-color space analysis functioning
- [ ] Edge preservation maintained

### Metadata Generation
- [ ] metadata.json created
- [ ] ai_extraction_metadata.json when applicable
- [ ] All fields populated correctly
- [ ] Backward compatibility maintained

## Load Testing

### Stress Tests
- [ ] 10 concurrent uploads work
- [ ] Large files (10MB+) process
- [ ] Rapid job creation handled
- [ ] Memory usage acceptable

### Edge Cases
- [ ] 1x1 grid works
- [ ] 20x20 grid processes
- [ ] Empty/white images handled
- [ ] Transparent PNGs work

## Regression Tests

Run these specific test cases that cover known edge cases:

1. **Black Icon Test**
   - [ ] Upload icon sheet with black background
   - [ ] Verify clean extraction without artifacts

2. **HEIC Conversion Test**
   - [ ] Upload HEIC file
   - [ ] Verify conversion or appropriate error

3. **Large Grid Test**
   - [ ] Process 10x10 grid
   - [ ] Verify all 100 icons extracted

4. **Portrait with Hair Test**
   - [ ] Upload portrait with complex hair
   - [ ] Verify edge quality

5. **Multi-Object Test**
   - [ ] Upload image with multiple objects
   - [ ] Verify segmentation quality

6. **WebSocket Reconnect Test**
   - [ ] Start job, disconnect network
   - [ ] Reconnect and verify updates resume

7. **Concurrent Background Apply**
   - [ ] Apply different backgrounds to same job
   - [ ] Verify no interference

## Final Validation

- [ ] All tests pass
- [ ] No performance degradation
- [ ] Error logs clean
- [ ] Documentation updated
- [ ] Rollback plan tested

## Sign-off

- [ ] Development team approval
- [ ] QA validation complete
- [ ] Performance benchmarks met
- [ ] Security review passed
- [ ] Ready for production deployment

---

**Note**: This checklist should be executed in a staging environment that mirrors production before any production deployment.