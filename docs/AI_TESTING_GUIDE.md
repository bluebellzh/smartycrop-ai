# AI Testing Guide - Icon Extractor Pro

## 🚀 Quick Start

### 1. Install AI Dependencies
```bash
# Run the install script
./install_ai.sh

# Or manually install
pip install rembg onnxruntime pillow-heif
```

### 2. Start the Application
```bash
./start-lite.sh
```

This will:
- Start the backend with AI processing enabled
- Launch the frontend at http://localhost:3000
- Use the enhanced API with real AI models

### 3. Run End-to-End Tests
```bash
# In a new terminal
python e2e_test.py
```

## 🧪 Manual Testing Guide

### Test 1: Icon Extraction (Grid Mode)
1. Visit http://localhost:3000
2. Select **Icon Extract** mode
3. Upload an image with a grid of icons
4. Configure grid (e.g., 3x3)
5. Process and download results

**Expected**: Individual icon files extracted from the grid

### Test 2: Portrait Background Removal
1. Select **Portrait Removal** mode
2. Upload a photo with a person
3. Click process

**Expected**: Transparent background PNG with person extracted

### Test 3: Object Segmentation
1. Select **Object Segmentation** mode
2. Upload an image with a distinct object
3. Click process

**Expected**: Object extracted with transparent background

### Test 4: Background Replacement
1. Select **Background Replace** mode
2. Upload any image
3. Choose a background color:
   - White (#FFFFFF) - for documents
   - Blue (#438EDB) - for ID photos
   - Red (#C41E3A) - for passports
   - Custom color
4. Click process

**Expected**: Image with new solid color background

### Test 5: HEIC Support
1. Upload a HEIC image (iPhone photo)
2. Select any processing mode

**Expected**: Automatic conversion and processing

## 📊 API Testing

### Direct API Tests
```bash
# Test portrait removal
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F "file=@portrait.jpg" \
  -F "mode=portrait"

# Test background replacement
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -F "file=@photo.jpg" \
  -F "mode=background" \
  -F "background_color=#438EDB"

# Check job status
curl http://localhost:8000/api/v1/extractions/{job_id}

# Get results
curl http://localhost:8000/api/v1/extractions/{job_id}/results
```

## 🔍 What to Look For

### AI Processing Indicators
1. **Progress Messages**: Mode-specific messages during processing
2. **Processing Time**: AI modes take 5-15 seconds (depending on image size)
3. **Result Quality**: Clean edges, accurate segmentation
4. **Metadata**: Check `ai_processing: true` in results

### Check Results Directory
```bash
# View processed files
ls storage/results/*/

# Check metadata
cat storage/results/*/metadata.json
```

Example metadata for AI processing:
```json
{
  "mode": "portrait",
  "model": "u2net_human_seg",
  "input_size": [800, 600],
  "output_size": [800, 600],
  "output_file": "portrait_removed.png",
  "ai_processing": true
}
```

## 🎯 Test Images

### Creating Test Images
The e2e test creates these automatically:
- **test_icons_3x3.png** - Grid of colored icons
- **test_portrait.png** - Person-like shape
- **test_object.png** - Distinct object
- **test_complex.png** - Complex scene for background

### Using Real Photos
For best results with AI:
- **Portraits**: Photos with clear person in frame
- **Objects**: Items with good contrast from background
- **Background**: Any photo where you want to change background

## 📈 Performance Expectations

| Mode | Processing Time | Model Used |
|------|----------------|------------|
| Icon Extract | 2-5 seconds | OpenCV (no AI) |
| Portrait Removal | 5-10 seconds | u2net_human_seg |
| Object Segmentation | 5-10 seconds | u2net |
| Background Replace | 7-12 seconds | u2net + color fill |

## 🐛 Troubleshooting

### AI Not Working
```bash
# Check if rembg is installed
python -c "import rembg; print('✅ rembg installed')"

# Test AI processor directly
python ai_processor.py test.jpg -o output -m portrait
```

### Slow Processing
- First run downloads models (~170MB each)
- Subsequent runs use cached models
- CPU processing is slower than GPU

### Memory Issues
- Large images may require more RAM
- Reduce image size if needed
- Models use ~500MB-1GB RAM each

## 🔄 WebSocket Testing

Monitor real-time progress:
```javascript
// In browser console
const ws = new WebSocket('ws://localhost:8000/api/v1/ws/extractions/{job_id}');
ws.onmessage = (event) => console.log('Progress:', JSON.parse(event.data));
```

## 📝 Test Results

After running `e2e_test.py`:
- Check `test_results/` directory
- View `test_report.json` for details
- Processed images saved for each test

## ✅ Success Criteria

### Functional Tests
- [ ] All 4 modes process successfully
- [ ] HEIC files are handled
- [ ] Results downloadable
- [ ] WebSocket updates work

### Quality Tests
- [ ] Portrait edges are clean
- [ ] Objects properly segmented
- [ ] Background fully replaced
- [ ] No artifacts or noise

### Performance Tests
- [ ] Processing < 15 seconds
- [ ] API responsive during processing
- [ ] Multiple concurrent jobs work

## 🎉 Next Steps

Once all tests pass:
1. **Deploy**: Use production architecture
2. **Optimize**: Add GPU support for faster processing
3. **Enhance**: Train custom models for specific use cases
4. **Scale**: Add batch processing and queues

## 📚 Additional Resources

- [rembg Documentation](https://github.com/danielgatis/rembg)
- [U²-Net Paper](https://arxiv.org/abs/2005.09007)
- [ONNX Runtime Docs](https://onnxruntime.ai/docs/)

---

Happy testing! The AI-powered Icon Extractor Pro is ready for production use. 🚀