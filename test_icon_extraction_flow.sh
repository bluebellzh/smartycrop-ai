#!/bin/bash

echo "Testing Icon Extraction Flow with Grid Configuration..."

# Start the Next.js dev server
cd smartcrop-web
npm run dev &
NEXT_PID=$!

# Start the API server
cd ../api
python app/main.py &
API_PID=$!

echo "Waiting for servers to start..."
sleep 10

# Test the flow
echo "1. Testing extract page loads..."
curl -s http://localhost:3001/extract | grep -q "SmartCrop AI" && echo "✅ Extract page loads" || echo "❌ Extract page failed"

echo "2. Testing grid configuration page..."
curl -s http://localhost:3001/extract/icon/grid | grep -q "Configure Grid" && echo "✅ Grid config page loads" || echo "❌ Grid config page failed"

echo "3. Testing processing page..."
curl -s http://localhost:3001/extract/icon/processing | grep -q "Processing" && echo "✅ Processing page loads" || echo "❌ Processing page failed"

# Kill servers
kill $NEXT_PID $API_PID

echo "Test complete!"
echo ""
echo "Manual test steps:"
echo "1. Go to http://localhost:3001/extract"
echo "2. Select 'Icon Extraction' mode"
echo "3. Upload an image with a grid of icons"
echo "4. Click 'Start Icon Extraction'"
echo "5. Configure the grid (e.g., 4x4)"
echo "6. Click 'Continue'"
echo "7. Wait for processing"
echo "8. Verify individual icons are extracted"