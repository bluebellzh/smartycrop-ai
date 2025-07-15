#!/bin/bash
# Install AI dependencies for Icon Extractor Pro

echo "🤖 Installing AI Processing Dependencies"
echo "========================================"

# Check if we're in a virtual environment
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  No virtual environment detected"
    echo "Creating and activating virtual environment..."
    
    if [ ! -d "venv" ]; then
        python3 -m venv venv
    fi
    
    source venv/bin/activate || { echo "❌ Failed to activate virtual environment"; exit 1; }
fi

echo "📦 Installing AI libraries..."
echo "This may take a few minutes as it downloads AI models..."

# Upgrade pip first
pip install --upgrade pip

# Install rembg and dependencies
echo ""
echo "1️⃣ Installing rembg for background removal..."
pip install rembg

# Install ONNX runtime (CPU version for compatibility)
echo ""
echo "2️⃣ Installing ONNX runtime..."
pip install onnxruntime

# Install pillow-heif for HEIC support
echo ""
echo "3️⃣ Installing HEIC support..."
pip install pillow-heif

# Download models proactively
echo ""
echo "4️⃣ Pre-downloading AI models..."
python -c "
from rembg import new_session
import sys

models = ['u2net', 'u2netp', 'u2net_human_seg']
for model in models:
    try:
        print(f'Downloading {model} model...')
        session = new_session(model)
        print(f'✅ {model} model ready')
    except Exception as e:
        print(f'⚠️  Failed to download {model}: {e}')
        print('Model will be downloaded on first use')
"

# Test installation
echo ""
echo "5️⃣ Testing AI installation..."
python -c "
import sys
try:
    from rembg import remove
    print('✅ rembg is installed and working')
except ImportError:
    print('❌ rembg installation failed')
    sys.exit(1)

try:
    import onnxruntime
    print('✅ ONNX runtime is installed')
except ImportError:
    print('❌ ONNX runtime installation failed')
    sys.exit(1)

try:
    import pillow_heif
    print('✅ HEIC support is installed')
except ImportError:
    print('⚠️  HEIC support not available')
"

echo ""
echo "✨ AI dependencies installed successfully!"
echo ""
echo "📝 Quick test:"
echo "python ai_processor.py test_image.jpg -o output -m portrait"
echo ""
echo "🚀 Start the application with: ./start-lite.sh"