#!/bin/bash

# Install script for portrait background removal testing dependencies
echo "🚀 Installing dependencies for portrait background removal testing"
echo "================================================================"

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "📍 Python version: $python_version"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "🐍 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🐍 Activating virtual environment..."
source venv/bin/activate || { echo "❌ Failed to activate venv"; exit 1; }

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install rembg and its dependencies
echo "📦 Installing rembg for background removal..."
pip install rembg[gpu,cli]

# Install additional dependencies for our tests
echo "📦 Installing test dependencies..."
pip install \
    pillow>=10.0.0 \
    numpy>=1.24.0 \
    opencv-python>=4.8.0 \
    requests \
    httpx

# Download models if needed
echo "🤖 Downloading AI models (this may take a while on first run)..."
python -c "from rembg import new_session; new_session('u2net'); new_session('u2net_human_seg')" 2>/dev/null || true

echo ""
echo "✅ Installation complete!"
echo ""
echo "📋 Installed packages:"
pip list | grep -E "(rembg|pillow|numpy|opencv)"

echo ""
echo "🧪 To run the tests:"
echo "   1. Make sure you're in the virtual environment: source venv/bin/activate"
echo "   2. Run the portrait test: python test_portrait_improvements.py portrait.jpeg"
echo "   3. Run the API test: python test_background_removal_endpoint.py"
echo ""