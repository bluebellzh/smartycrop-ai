#!/bin/bash

# Test file upload to API

# Create a test image if it doesn't exist
if [ ! -f test-image.png ]; then
    echo "Creating test image..."
    # Create a simple test image using ImageMagick (fallback to curl if not available)
    if command -v convert &> /dev/null; then
        convert -size 100x100 xc:blue test-image.png
    else
        # Download a small test image
        curl -s -o test-image.png "https://via.placeholder.com/100"
    fi
fi

echo "Testing file upload to API..."
echo "================================"

# Test direct API
echo "1. Testing direct API (port 8000)..."
curl -X POST http://localhost:8000/api/v1/extractions/ \
  -H "Authorization: Bearer ik_wkrrt6Cd4hB0licfmYdwF2RFSlM8dec3CGkbKzod7IY" \
  -F "file=@test-image.png" \
  -F "mode=auto" \
  -F "grid_rows=2" \
  -F "grid_cols=2" \
  -F "export_formats=png,svg" 2>&1

echo -e "\n\n2. Testing through nginx proxy (port 80)..."
curl -X POST http://localhost/api/v1/extractions/ \
  -H "Authorization: Bearer ik_wkrrt6Cd4hB0licfmYdwF2RFSlM8dec3CGkbKzod7IY" \
  -F "file=@test-image.png" \
  -F "mode=auto" \
  -F "grid_rows=2" \
  -F "grid_cols=2" \
  -F "export_formats=png,svg" 2>&1

echo -e "\n\nDone!"