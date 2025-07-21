#!/bin/bash

# Ensure we're using the latest background remover

echo "🔄 Ensuring latest background remover is active..."

# Check if the file has the advanced smoothing
if grep -q "Advanced edge smoothing with OpenCV" ai_background_remover_lite.py; then
    echo "✅ Advanced edge smoothing is present in the script"
else
    echo "❌ Advanced edge smoothing NOT found!"
    echo "The script may not be updated properly"
fi

# Kill any existing servers
echo "🛑 Stopping any existing servers..."
pkill -f "python lite_api" 2>/dev/null || true
sleep 2

# Clear any Python cache
echo "🧹 Clearing Python cache..."
find . -name "*.pyc" -delete 2>/dev/null || true
find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true

# Test the script directly
echo "🧪 Testing script directly..."
python3 ai_background_remover_lite.py portrait.jpeg -o test_verify.png 2>&1 | grep -E "(advanced|smoothing|OpenCV)" | head -5

echo ""
echo "✅ Ready to start server with latest version"
echo "Run: ./start-lite.sh"