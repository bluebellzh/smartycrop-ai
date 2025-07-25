#!/bin/bash

echo "Testing Grid Configuration UI..."

# Start the dev server in the background
cd smartcrop-web
npm run dev &
SERVER_PID=$!

# Wait for server to start
echo "Waiting for server to start..."
sleep 5

# Test grid configuration page
echo "Testing grid configuration page..."
curl -s http://localhost:3000/extract/icon/grid | grep -q "Configure Grid" && echo "✅ Grid configuration page loads" || echo "❌ Failed to load grid configuration page"

# Check for preset grids
curl -s http://localhost:3000/extract/icon/grid | grep -q "2x2" && echo "✅ Preset grids present" || echo "❌ Preset grids missing"

# Check for manual grid controls
curl -s http://localhost:3000/extract/icon/grid | grep -q "Manual Grid Size" && echo "✅ Manual grid controls present" || echo "❌ Manual grid controls missing"

# Check for tips section
curl -s http://localhost:3000/extract/icon/grid | grep -q "Tips" && echo "✅ Tips section present" || echo "❌ Tips section missing"

# Kill the server
kill $SERVER_PID

echo "Grid configuration test complete!"